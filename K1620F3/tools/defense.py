"""Отдельная памятка по чтению трёх листов. Чертежи не изменяются.
Запуск из корня: python K1620F3/tools/defense.py ИМЯ_ПАПКИ_СНИМКОВ
Данные для фрагмента циклограммы считываются из выгрузки КОМПАСа.
"""

import json
import sys
from copy import copy
from pathlib import Path
from io import BytesIO
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.units import mm
from reportlab.lib.pagesizes import A4
from pypdf import PdfReader, PdfWriter, Transformation
from pypdf.generic import RectangleObject

if not __debug__:
    raise RuntimeError("Запустите Python без флага -O")
ROOT = Path(__file__).resolve().parents[1]
sheets = PdfReader(ROOT / "drawings/kompas/K1620F3_A3.pdf")
snap = ROOT / "build" / sys.argv[1] / "B_v3/K1620F3_B.json"
data = json.loads(snap.read_text(encoding="utf-8"))
ink = "#152D39"
dark = "#006D64"
muted = "#41606E"
edge = "#BCCDD2"
for font, name in [("UI", "segoeui"), ("SB", "seguisb"), ("Bold", "segoeuib")]:
    fm.registerFont(TTFont(font, "C:/Windows/Fonts/" + name + ".ttf"))

W, H = A4
buf = BytesIO()
c = Canvas(buf, pagesize=A4)


def text(x, y, z, sz=11, font="UI", col=ink, align="l"):
    c.setFillColor(HexColor(col))
    c.setFont(font, sz)
    f = {"l": c.drawString, "r": c.drawRightString, "c": c.drawCentredString}[align]
    f(x * mm, H - y * mm, str(z))


def wrap(x, y, z, width, sz=11.2, lh=5.25, col=ink):
    line = ""
    for token in z.split():
        new = (line + " " + token).strip()
        if fm.stringWidth(new, "UI", sz) > width * mm:
            text(x, y, line, sz, col=col)
            line = token
            y += lh
        else:
            line = new
    text(x, y, line, sz, col=col)
    return y


def rule(x, y, u, w, col=edge, thick=0.55):
    c.setLineWidth(thick)
    c.setStrokeColor(HexColor(col))
    c.line(x * mm, H - y * mm, u * mm, H - w * mm)


def heading(y, letter, label):
    rule(14, y - 7.5, 196, y - 7.5)
    text(14, y, "Лист " + letter, 11.5, "Bold", dark)
    text(34, y, label, 13, "SB")


text(14, 13, "К1620Ф3     /     К ЗАЩИТЕ КУРСОВОГО ПРОЕКТА", 9.4, "SB", muted)
text(196, 13, "ТАКТЫ   13–15", 9.4, "SB", dark, "r")
text(14, 25, "Как робот снимает деталь из патрона", 21, "Bold")
text(
    14,
    33.5,
    "Сначала робот удерживает деталь. После разжима патрона колонна отводит её в положение B3.",
    10.8,
    col=muted,
)
heading(48, "А", "Чем подтверждается захват")
assert (
    wrap(
        14,
        56,
        "Команда Y5 по каналу 32 закрывает захват D2. Чтобы разжать патрон, контроллер ждёт два подтверждения.",
        111,
    )
    <= 68
)
text(14, 73, "12     d22", 11.4, "Bold", dark)
text(36, 73, "Губки в рабочем положении зажима.", 11.1)
text(14, 80, "13     p12", 11.4, "Bold", dark)
text(36, 80, "Датчик обнаружил деталь в захвате.", 11.1)
assert (
    wrap(
        14,
        89,
        "В кружке под ZE указан номер датчика 12. Рядом стоит имя сигнала d22. Когда в такте 14 команда Y5 снимается, распределитель сохраняет положение.",
        111,
        10.7,
        5,
        muted,
    )
    <= 100
)

heading(113, "Б", "Когда поступает команда на разжим")
text(196, 113, "Время условное", 9.5, "UI", muted, "r")


# Ровно те же ломаные, что у соответствующих каналов на листе Б.
# Выбраны такты 12–16. Высота и ширина адаптированы к памятке.
def signal_plot():
    x0 = 14
    x1 = 59
    right = 196
    dx = (right - x1) / 5
    y0 = 126
    rh = 7.6
    order = [32, 12, 13, 34, 14, 15, 27, 38]
    bottom = y0 + len(order) * rh
    for j, caption in enumerate(["Подвод D2", "Зажим D2", "Разжим E", "Отвод B3", "Поворот C1"]):
        x = x1 + dx * j
        if 1 <= j <= 3:
            c.setFillColor(HexColor("#EDF6F4"))
            c.rect(x * mm, H - bottom * mm, dx * mm, (bottom - y0 + 9) * mm, fill=1, stroke=0)
        text(x + dx / 2, 120, 12 + j, 10.25, "Bold", dark if 1 <= j <= 3 else muted, "c")
        text(x + dx / 2, 124.4, caption, 8.7, "SB", muted, "c")
    text(x0, 123, "Канал", 9.2, "SB", muted)
    text(x0 + 17, 123, "Сигнал", 9.2, "SB", muted)
    for j in range(6):
        rule(x1 + dx * j, y0, x1 + dx * j, bottom)
    for j in range(9):
        rule(x0, y0 + rh * j, right, y0 + rh * j)
    marks = [(t, x + w / 2, y - h / 2) for t, x, y, w, h, *_ in data["letters"]]
    olddx = (274 - 57) / 22
    start = 57 + 11 * olddx
    stop = start + 5 * olddx
    for j, n in enumerate(order):
        y = next(v for t, u, v in marks if t == str(n) and abs(u - 34.75) < 0.02)
        tag = next(t for t, u, v in marks if abs(v - y) < 0.02 and abs(u - 44.25) < 0.02)
        yy = y0 + (j + 0.5) * rh
        text(x0 + 2, yy + 1.35, str(n), 10, "UI", muted)
        text(x0 + 17, yy + 1.35, tag, 10.5, "SB")
        col = dark if n > 22 else ink
        lines = [
            (a, b, d, e)
            for a, b, d, e, st, l in data["lines"]
            if l == 1 and st == 1 and abs(b - y) < 2.1 and abs(e - y) < 2.1
        ]
        total = 0
        for a, b, d, e in sorted(lines):
            x, u = max(start, a), min(stop, d)
            if u - x < 0.001:
                continue

            def p(t):
                return (
                    x1 + dx * (t - start) / olddx,
                    yy + 1.10 * (b + (t - a) * (e - b) / (d - a) - y),
                )

            rule(*p(x), *p(u), col, 1.3)
            total += u - x
        assert abs(total - (stop - start)) < 0.001
    text(
        14,
        193,
        "Верхний уровень — 1, нижний — 0. Запрос обмена YM3 остаётся включённым с такта 10 до конца такта 21.",
        9.4,
        col=muted,
    )


signal_plot()
heading(207, "В", "Как читать условие перехода")
for y, n, z in [
    (
        215,
        "13",
        "Если d22 = 1, но p12 = 0, контроллер повторяет опрос. Патрон продолжает держать деталь.",
    ),
    (
        232,
        "14",
        "Когда d22 и p12 равны 1, выдаётся YE1. Станок подтверждает разжим сигналами e1 = 1 и e2 = 0.",
    ),
    (
        249,
        "15",
        "Только теперь YB3 отводит колонну. Рука остаётся выдвинутой. Сигнал b3 разрешает разворот головки.",
    ),
]:
    text(14, y, n, 12, "Bold", dark)
    assert wrap(25, y, z, 104, 10.7, 5.0) <= y + 10.1
rule(14, 268, 196, 268)
text(14, 275, "Почему в таблице 19 граф при 38 сигналах?", 11.6, "SB", dark)
assert (
    wrap(
        14,
        282,
        "Отдельно показаны 9 входов и 6 выходов. Ещё 4 графы объединяют 23 сигнала. На привод B приходится 6 сигналов, на C — 4, на F — 3, на станок E, M — 10. Номера каналов приведены на с. 12 записки.",
        182,
        10.0,
        4.35,
    )
    <= 292
)
c.showPage()
c.save()
page = PdfReader(BytesIO(buf.getvalue())).pages[0]


def fragment(index, rect, cx, top, height):
    # Векторные фрагменты без повторного набора надписей.
    part = copy(sheets.pages[index])
    box = part.mediabox
    l, t, r, b = rect
    x = float(box.left) + l * mm
    y = float(box.top) - b * mm
    w = (r - l) * mm
    h = (b - t) * mm
    part.cropbox = RectangleObject([x, y, x + w, y + h])
    k = height * mm / h
    page.merge_transformed_page(
        part,
        Transformation()
        .translate(-x, -y)
        .scale(k)
        .translate(cx * mm - w * k / 2, H - (top + height) * mm),
    )


fragment(0, (109, 11, 192.85, 95), 164, 44, 57)
fragment(2, (152, 22, 212, 129.5), 164, 203, 60)
out = PdfWriter()
out.add_page(page)
out.add_metadata({"/Title": "К1620Ф3. Как робот снимает деталь из патрона"})
out.write(str(ROOT / "documents/K1620F3_defense.pdf"))
