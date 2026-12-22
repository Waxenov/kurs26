"""Сборка листов для печати и контрольного PDF с приложениями.
Запуск из корня: python K1620F3/tools/assemble_review.py sheets
После build_front.py, build_pz02.py и build_pz03.py выполните тот же
скрипт с параметром review. Исходные CDW и экспорты КОМПАСа не меняются.
"""

from pathlib import Path
import argparse
import subprocess
from pypdf import PdfReader, PdfWriter
from pypdf.generic import RectangleObject

ROOT = Path(__file__).resolve().parents[1]
K = ROOT / "drawings" / "kompas"
D = ROOT / "documents"
SHEETS = [
    ("A", "A19_v5", "А. Функциональная схема"),
    ("B", "B_v3", "Б. Циклограмма"),
    ("C", "C_v5", "В. Алгоритм управления"),
]
AUTHOR = "Жамилев Эльдар Русланович"
SHEET_FILE = K / "K1620F3_A3.pdf"
MM = 72 / 25.4


def raster(f, out, res, *crop):
    args = ["pdftoppm", "-singlefile", "-q", "-cropbox", "-scale-to", str(res)]
    if crop:
        for flag, val in zip(["-x", "-y", "-W", "-H"], crop):
            args.extend([flag, str(val)])
    subprocess.run(args + ["-png", str(f), str(out)], check=True)


def save(w, title, path):
    w.add_metadata({"/Title": "К1620Ф3. " + title, "/Author": AUTHOR})
    w.write(str(path))
    print(path)


def searchable(page):
    """Идентификаторы глифов экспорта КОМПАСа равны кодам Unicode.
    Перекодируем операнды Tj в двухбайтовое представление, оставляя
    гарнитуру, таблицу CIDToGIDMap и позиции глифов без изменений.
    """
    import re
    from pypdf.generic import DecodedStreamObject, NameObject

    fonts = page["/Resources"]["/Font"]
    assert list(fonts) == ["/F1"]
    f = fonts["/F1"]
    cmap = f["/Encoding"].get_data()
    assert b"/Modern-UTF8-H" in cmap
    ranges = [
        (int(lo, 16), int(hi, 16), int(base))
        for lo, hi, base in re.findall(rb"^<([0-9A-F]+)> <([0-9A-F]+)> (\d+)\r?$", cmap, flags=re.M)
    ]
    codes = set()

    def symbol(match):
        glyph = bytes.fromhex(match[1].decode())
        code = ord(glyph.decode("utf8"))
        n = int.from_bytes(glyph, "big")
        assert code < 65536 and any(
            lo <= n <= hi and base + n - lo == code for lo, hi, base in ranges
        )
        codes.add(code)
        return b"<%04X> Tj" % code

    stream = DecodedStreamObject()
    data = page.get_contents().get_data()
    body, count = re.subn(rb"<([A-F0-9]+)> Tj", symbol, data)
    assert count == data.count(b" Tj") and count > 300 and b" TJ" not in data
    stream.set_data(body)
    page[NameObject("/Contents")] = stream.flate_encode()
    f[NameObject("/Encoding")] = NameObject("/Identity-H")
    code_map = DecodedStreamObject()
    mapping = """/CIDInit /ProcSet findresource begin
12 dict begin
begincmap
/CIDSystemInfo << /Registry (Adobe) /Ordering (UCS) /Supplement 0 >> def
/CMapName /Adobe-Identity-UCS def
/CMapType 2 def
1 begincodespacerange
<0000> <FFFF>
endcodespacerange
"""
    for start in range(0, len(codes), 100):
        batch = sorted(codes)[start : start + 100]
        mapping += f"{len(batch)} beginbfchar\n"
        mapping += "".join(f"<{c:04X}> <{c:04X}>\n" for c in batch)
        mapping += "endbfchar\n"
    mapping += "endcmap\nCMapName currentdict /CMap defineresource pop\nend\nend\n"
    code_map.set_data(mapping.encode("ascii"))
    f[NameObject("/ToUnicode")] = code_map.flate_encode()


def clickable_contents(writer, destinations):
    from pypdf.annotations import Link
    from pypdf.generic import Fit

    # Положение ссылки задаёт номер страницы в правой колонке оглавления.
    numbers = []

    def visit(text, cm, tm, font, size):
        if tm[4] > 500 and text.strip().isdecimal():
            numbers.append((int(text), tm[5]))

    writer.pages[3].extract_text(visitor_text=visit)
    assert [page for page, _ in numbers] == destinations
    for target, y in numbers:
        writer.add_annotation(
            3, Link(rect=(82, y - 5, 555, y + 14), target_page_index=target - 1, fit=Fit.fit())
        )


def sheets():
    combined = PdfWriter()
    for i, (key, folder, title) in enumerate(SHEETS):
        base = K / folder / f"K1620F3_{key}"
        src = PdfReader(base.with_suffix(".pdf"))
        assert len(src.pages) == 1
        page = src.pages[0]
        searchable(page)
        # Поле конвертера лежит за пределами формата. Сохраняем масштаб 1:1.
        w, h = 297 * MM, 420 * MM
        x, y = (float(page.mediabox.width) - w) / 2, (float(page.mediabox.height) - h) / 2
        assert 0 <= x < MM and 0 <= y < MM
        page.mediabox = page.cropbox = RectangleObject([x, y, x + w, y + h])
        one = PdfWriter()
        one.add_page(page)
        dst = base.with_name(base.stem + "_A3.pdf")
        save(one, title, dst)
        combined.add_page(page)
        combined.add_outline_item(title, i)
        raster(dst, dst.with_suffix(""), 2460)
        if key == "A":
            path = ROOT / "build" / "pz02"
            path.mkdir(parents=True, exist_ok=True)
            raster(dst, path / "sheet", 4200)
            raster(dst, path / "band", 4200, 248, 2835, 2624, 687)
        else:
            path = ROOT / "build" / "pz03"
            path.mkdir(parents=True, exist_ok=True)
            raster(dst, path / key, 3800)
    save(combined, "Три листа А3", SHEET_FILE)


def review():
    w = PdfWriter()
    for p, n in [
        ("01_front/K1620F3_PZ_01_v2", 6),
        ("02_sections/K1620F3_PZ_02_v2", 6),
        ("03_sections/K1620F3_PZ_03_v2", 10),
        ("04_patents/K1620F3_PZ_04", 4),
    ]:
        pdf = PdfReader(D / (p + ".pdf"))
        assert len(pdf.pages) == n
        for page in pdf.pages:
            w.add_page(page)
    for page in PdfReader(SHEET_FILE).pages:
        w.add_page(page)
    assert len(w.pages) == 29
    items = [
        (1, "Титульный лист"),
        (2, "Задание"),
        (3, "Аннотация"),
        (4, "Оглавление"),
        (5, "Введение"),
        (7, "1 Назначение и устройство комплекса К1620Ф3"),
        (7, "1.1 Назначение и технологические возможности"),
        (7, "1.2 Состав и компоновка комплекса"),
        (8, "1.3 Технологический процесс"),
        (9, "1.4 Исполнительные механизмы робота"),
        (10, "1.5 Функциональная схема"),
        (13, "1.6 Датчики и входные сигналы"),
        (14, "1.7 Управляющие элементы"),
        (15, "1.8 Исходное состояние"),
        (16, "1.9 Граф функционирования"),
        (17, "1.10 Последовательность по тактам"),
        (19, "1.11 Циклограмма"),
        (21, "1.12 Алгоритм управления"),
        (23, "2 Патентный поиск"),
        (23, "2.1 Поворотная головка с двумя захватами"),
        (24, "2.2 Захват заготовки в ограниченном пространстве"),
        (25, "2.3 Цепной накопитель"),
        (26, "2.4 Сопоставление технических решений"),
    ]
    for num, name in items:
        if name.startswith(("1.", "2.")):
            w.add_outline_item(name, num - 1, parent=chapter)
        else:
            chapter = w.add_outline_item(name, num - 1)
    for i, (_, _, title) in enumerate(SHEETS):
        w.add_outline_item("Приложение " + title, 26 + i)
    clickable_contents(w, [num for num, name in items if num >= 3 and num != 4] + [27, 28, 29])
    w.page_layout = "/SinglePage"
    save(w, "Пояснительная записка и приложения А–В. Для проверки", D / "K1620F3_review.pdf")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["sheets", "review"])
    mode = parser.parse_args().action
    (sheets if mode == "sheets" else review)()
