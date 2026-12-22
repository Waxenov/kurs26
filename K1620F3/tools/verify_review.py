"""Проверка опубликованных PDF, DOCX и XLSX без запуска CAD и офисных приложений."""

from pathlib import Path
import pypdfium2 as pdf
from pypdf import PdfReader
from docx import Document
from PIL import ImageChops
from openpyxl import load_workbook
import sys, zipfile, logging

logging.getLogger("pypdf").setLevel(logging.ERROR)
if not __debug__:
    raise RuntimeError("Запустите Python без флага -O")
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "src"))
sys.dont_write_bytecode = True
import model as m

docs = root / "documents"
ks = root / "drawings" / "kompas"
revfile = docs / "K1620F3_review.pdf"
review = pdf.PdfDocument(revfile)
sheets = pdf.PdfDocument(ks / "K1620F3_A3.pdf")
assert len(sheets) == 3 and len(review) == 29


def readpic(pg, mag):
    return pg.render(scale=mag).to_pil()


def match(pg, ref, scale):
    p = readpic(pg, scale)
    r = readpic(ref, scale)
    assert p.size == r.size
    assert ImageChops.difference(p, r).getbbox() is None


def checkpages():
    off = 0
    for n, (sub, ln) in enumerate(
        [("01_front", 6), ("02_sections", 6), ("03_sections", 10), ("04_patents", 4)], 1
    ):
        f = docs / sub / ("K1620F3_PZ_0" + str(n) + ("_v2" if n < 4 else "") + ".pdf")
        d = pdf.PdfDocument(f)
        assert len(d) == ln
        for i, p in enumerate(d):
            match(p, review[off + i], 1.2)
        off += ln
        z = zipfile.ZipFile(f.with_suffix(".docx"))
        assert z.testzip() is None
        resources = set(z.read(name) for name in z.namelist() if name.startswith("word/media/"))
        for name in {2: ["sheet", "band"], 3: ["B", "C", "graph"]}.get(n, []):
            assert (root / "build" / ("pz0" + str(n)) / (name + ".png")).read_bytes() in resources
        z.close()
        print("DOCX + PDF", sub, ln)
    for i, (letter, folder) in enumerate(zip("ABC", ["A19_v5", "B_v3", "C_v5"])):
        f = ks / folder / ("K1620F3_" + letter + "_A3.pdf")
        one = pdf.PdfDocument(f)
        match(one[0], sheets[i], 2.5)
        match(one[0], review[26 + i], 2.5)
        assert all(abs(n * 25.4 / 72 - l) < 0.002 for n, l in zip(sheets[i].get_size(), (297, 420)))
        assert not list(
            sheets[i].get_objects(filter=[pdf.raw.FPDF_PAGEOBJ_IMAGE])
        )  # отсутствие растрового изображения листа
        print(letter, "A3", tuple(round(n * 25.4 / 72, 3) for n in one[0].get_size()), "mm")
    d = PdfReader(revfile)
    assert len(d.pages) == 29

    def items(arr):
        for o in arr:
            if isinstance(o, list):
                yield from items(o)
            else:
                yield o

    dest = [d.get_destination_page_number(q) + 1 for q in items(d.outline)]
    assert dest == [
        1,
        2,
        3,
        4,
        5,
        7,
        7,
        7,
        8,
        9,
        10,
        13,
        14,
        15,
        16,
        17,
        19,
        21,
        23,
        23,
        24,
        25,
        26,
        27,
        28,
        29,
    ], dest
    for j, pg in enumerate(d.pages[:26], 1):
        assert [round(float(x) * 25.4 / 72) for x in (pg.mediabox.width, pg.mediabox.height)] == [
            210,
            297,
        ]
        if j > 1:
            assert pg.extract_text().strip().split()[0] == str(j), j
    print("29 pages, 26 bookmarks, embedded graphics OK")


def checktables():
    boards = Document(docs / "02_sections/K1620F3_PZ_02_v2.docx").tables
    assert len(boards) == 1
    for row, ax in zip(boards[0].rows[1:], m.axes):
        unit, desc, outs, ins = [c.text for c in row.cells]
        assert (
            unit == ax
            and outs == m.tags(m.indices(ax, False))
            and ins == m.tags(m.indices(ax, True))
        ), unit
    t = Document(docs / "03_sections/K1620F3_PZ_03_v2.docx").tables
    assert len(t) == 6
    for i, r in enumerate(t[0].rows[1:] + t[1].rows[1:], 1):
        text = [c.text for c in r.cells]
        tag = m.channels[i - 1][0]
        assert text[0] == str(i) and text[2 if i <= 22 else 1] == tag, (i, text)
        if i > 22:
            nums = [str(k) for k in range(1, 23) if tag in m.outputs(k)]
            assert text[3] == ("10–21" if i == 38 else ", ".join(nums))
    assert set(", ".join(r.cells[1].text for r in t[2].rows[1:]).split(", ")) == m.start
    for i, r in enumerate(t[3].rows[1:] + t[4].rows[1:], 1):
        assert (
            r.cells[0].text == str(i)
            and r.cells[1].text == m.active(i)
            and r.cells[3].text == m.cond(m.steps[i - 1][2])
        )
    print("Word tables: channels, S0, outputs and all step conditions OK")
    for fn in ("K1620F3_signals.xlsx", "K1620F3_instruments.xlsx"):
        b = load_workbook(docs / fn, read_only=True, data_only=True)
        for name in ["Сигналы", "Каналы", "38 сигналов"]:
            if name not in b.sheetnames:
                continue
            rows = list(b[name].values)[3:41]
            assert len(rows) == 38
            for n, r in enumerate(rows, 1):
                tag, unit, *_ = m.channels[n - 1]
                assert r[:3] == (n, tag, unit), r
                if name == "Сигналы":
                    assert list(r[3:26]) == [
                        int(tag in (s if n <= 22 else m.outputs(t))) for t, s in enumerate(m.states)
                    ], (n, r)
        if "Такты" in b.sheetnames:
            for i, r in enumerate(list(b["Такты"].values)[3:25], 1):
                assert (r[0], r[1], r[2], r[4]) == (
                    i,
                    m.steps[i - 1][0],
                    m.active(i),
                    m.cond(m.steps[i - 1][2]),
                ), (i, r)
        b.close()
        print(fn, "OK")


if __name__ == "__main__":
    checkpages()
    checktables()
