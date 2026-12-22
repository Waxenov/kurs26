"""К1620Ф3. Перестройка трёх листов через запущенный КОМПАС-3D v24.
Запуск из корня проекта в Windows. Результат в K1620F3/build/<имя>,
исходные CDW с уже оформленными штампами открывать для записи не требуется.
Все размеры в миллиметрах, начало координат слева вверху листа.
"""

import argparse
import json
from collections import Counter

if not __debug__:
    raise RuntimeError("Запустите Python без флага -O")
import pythoncom as com
from win32com.client.dynamic import Dispatch
from pathlib import Path
import win32process, win32api


def active(clsid):
    return Dispatch(com.GetActiveObject(clsid).QueryInterface(com.IID_IDispatch))


k5 = active("{6B0B5194-4ACD-4095-9BC1-11179FBBB05A}")
app = active("{8C3719B5-0DF2-4C12-9CA8-3AF4827A3BBB}")


def item(collection, idx):
    obj = collection._oleobj_
    return Dispatch(obj.Invoke(obj.GetIDsOfNames("Item"), 0, 2, True, idx))


pid = win32process.GetWindowThreadProcessId(app.MainWindowHandle)[1]
proc = win32api.OpenProcess(0x410, False, pid)
try:
    exe = Path(win32process.GetModuleFileNameEx(proc, 0))
finally:
    proc.Close()
print(exe, pid)
if exe != Path(r"D:\EXE\K24\Bin\KOMPAS.exe") or k5.ksGetHWindow != app.MainWindowHandle:
    raise RuntimeError("Expected KOMPAS v24 on both interfaces")


def prop(obj, name, *args):
    raw = obj._oleobj_
    return Dispatch(raw.Invoke(raw.GetIDsOfNames(name), 0, 2, True, *args))


conv = prop(app, "Converter", str(exe.parent / "Pdf2d.dll"))

import shutil

root = Path("K1620F3/drawings/kompas").resolve()


def struct(n):
    v = k5.GetParamStruct(n)
    v.Init
    return v


def font(p):
    a = p.GetTextLineArr
    l = struct(29)
    assert a.ksGetArrayItem(0, l)
    b = l.GetTextItemArr
    q = struct(31)
    assert b.ksGetArrayItem(0, q)
    return a, l, b, q, q.GetItemFont


def apply(t):
    p = struct(28)
    assert pen.ksGetObjParam(t.Reference, p, -1) == 4
    a, l, b, q, f = font(p)
    f.fontName = "ГОСТ тип А"
    q.SetItemFont(f)
    assert b.ksSetArrayItem(0, q)
    l.SetTextItemArr(b)
    assert a.ksSetArrayItem(0, l)
    p.SetTextLineArr(a)
    assert pen.ksSetObjParam(t.Reference, p, -1)


import math, sys, re

sys.path.insert(0, str(root.parent.parent / "src"))
sys.dont_write_bytecode = True
import model


def line(x, y, u, w, st=2):
    if math.hypot(u - x, w - y) <= 0.001:
        return
    assert pen.ksLineSeg(x, 420 - y, u, 420 - w, st)
    expected_lines.append((x, y, u, w, st))


def poly(*pts, st=2):
    for a, b in zip(pts, pts[1:]):
        line(*a, *b, st)


def box(x, y, w, h, st=1):
    poly((x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y), st=st)


def circle(x, y, r, st=1):
    assert pen.ksCircle(x, 420 - y, r, st)


def T(x, y, z, h=3.5, limit=0, center=True):
    z = str(z)
    assert pen.ksText(x, 420 - y - h / 2, 0, h, 0.98, 0, z)
    t = item(ts, ts.Count - 1)
    apply(t)
    if limit and t.Width > limit:
        p = struct(28)
        pen.ksGetObjParam(t.Reference, p, -1)
        a, l, b, q, f = font(p)
        f.ksu = f.ksu * limit / t.Width
        q.SetItemFont(f)
        b.ksSetArrayItem(0, q)
        l.SetTextItemArr(b)
        a.ksSetArrayItem(0, l)
        p.SetTextLineArr(a)
        assert pen.ksSetObjParam(t.Reference, p, -1)
    if center:
        t.X = x - t.Width / 2
        assert t.Update
    # В КОМПАСе фон текста по умолчанию разрывает близко идущие линии.
    t.TransparentBackground = False
    return t.X, t.Width


def arrow(x, y, u, w, both=False):
    line(x, y, u, w)
    for i in range(1 + both):
        a = math.atan2(w - y, u - x)
        for d in [-0.32, 0.32]:
            line(u, w, u - 2.2 * math.cos(a + d), w - 2.2 * math.sin(a + d))
        x, y, u, w = u, w, x, y


def items(c):
    for i in range(c.Count):
        yield item(c, i)


def readview():
    global pen, v, ts
    pen = k5.ActiveDocument2D
    v = doc.ViewsAndLayersManager.Views.ActiveView
    ts = v.DrawingTexts


REVISIONS = {
    "A": ("A19_v4", "A19_v5", "Функциональная схема"),
    "B": ("B_v2", "B_v3", "Циклограмма"),
    "C": ("C_v4", "C_v5", "Алгоритм управления"),
}
READABLE_REVISIONS = {
    "A": ("A19_v5", "A19_v6", "Функциональная схема"),
    "B": ("B_v3", "B_v4", "Циклограмма"),
    "C": ("C_v5", "C_v6", "Алгоритм управления"),
}
readable = False


def tag(n):
    return model.channels[n - 1][0]


def arc(x, y, a, b, u, w, st=1):
    assert pen.ksArcBy3Points(x, 420 - y, a, 420 - b, u, 420 - w, st)


def dot(x, y, r=0.72):
    circle(x, y, r, 2)
    k = math.ceil(r / 0.23)
    for j in range(1 - k, k):
        dy = j * r / k
        dx = math.sqrt(r * r - dy * dy)
        line(x - dx, y + dy, x + dx, y + dy)


def stampvalues():
    stamp = item(doc.LayoutSheets, 0).Stamp
    return [prop(stamp, "Text", n).Str for n in (1, 2, 6, 9, 110, 111)]


def clear():
    refs = []
    for c in (v.LineSegments, ts, v.Circles, v.Arcs):
        refs.extend(o.Reference for o in items(c))
    for r in refs:
        assert pen.ksDeleteObj(r)
    assert v.ObjectCount <= 1, v.ObjectCount
    pen.ksLayer(0)


# А. Штриховые линии с номерами — адреса логических каналов.
def leader(x, y, u, w, n, d=1):
    poly((x, y), (u, w), (u + d * 7.5, w))
    dot(x, y, 0.52)
    T(u + d * 3.75, w - 2.7, n, 3.55)


def terminal(x, y, n):
    # Крайнее положение контролируется чувствительным элементом ZE.
    circle(x, y, 5)
    if n in (1, 2, 8, 9, 11, 12):
        line(x - 5, y, x + 5, y)
        T(x, y - 2.32, "ZE", 2.7, 6)
        # Позицию выбираем по номеру канала. Имя в программе размещается снаружи.
        T(x, y + 2.32, n, 2.65, 6.7)
        if readable:
            return
        if n <= 2:
            T(x - 10, y - 3.65, tag(n), 3.45, 7.5)
        else:
            T(x + 5.6, y - 9.0, tag(n), 3.35, 8.0)
    else:
        T(x, y, tag(n), 3.7, 8)


def pnew(x, unit, n):
    # Две катушки. Левое положение 1→4, 2→3. Правое 1→2, 4→5.
    y = 211
    T(x - 13.5, 202, unit, 5)
    box(x - 15, y, 24, 11)
    for a in (x - 7, x - 5.4):
        line(a, y, a, y + 11, 1)
    end = x + (17 if unit == "A" else 13)
    poly((x - 5.4, y + 4.4), (end, y + 4.4), (end, y + 6.6), (x - 5.4, y + 6.6), st=1)
    if unit == "A":
        for u in (-6.2, 6.2):
            line(x + u, 211, x + u, 207.5)
            circle(x + u, 206, 1.5)
    else:
        for s in (-1, 1):
            cy = y + 5.5
            poly(
                (end, cy + s * 1.1),
                (end + 2.3, cy + s * 3.5),
                (end + 5.9, cy + s * 3.5),
                (end + 5.9, cy + s * 1.6),
                (end + 3.1, cy + s * 1.6),
                (end, cy),
                st=1,
            )
    y = 239
    # Порты 4 и 2 выходят из одного квадрата. Выводы соседних
    # распределителей независимы, у каждого два выхлопа и подвод.
    for u, z, b in [(-9, 4, -12), (-3, 2, 5.4)]:
        poly((x + b, 222), (x + b, 228), (x + u, 228), (x + u, y))
        T(x + u + 1.9, 235.6, z, 2.55)
    box(x - 12, y, 24, 12)
    line(x, y, x, y + 12, 1)
    for s in (-1, 1):
        a = x + s * 6
        arrow(a, y + 12, a + s * 3, y)
        arrow(a - s * 3, y, a - s * 4.5, y + 12)
        line(a + s * 4.5, y + 12, a + s * 4.5, y + 9.4)
        line(a + s * 4.5 - 0.95, y + 9.4, a + s * 4.5 + 0.95, y + 9.4)
        u = x + s * 15
        box(u - 3, y + 3, 6, 6)
        line(u - 3, y + 9, u + 3, y + 3)
        k = n + (s > 0)
        T(u, y - 1.9, tag(k), 3.55, 7.3)
        line(u, y + 9, u, 269, 4)
        T(u, 273, k, 4.0)
    for j, num in enumerate((5, 1, 3)):
        u = x - 10.5 + 4.5 * j
        T(u + 1.88, y + 14.7, num, 2.5)
        line(u, y + 12, u, y + 21)
        a = y + 21
        if num == 1:
            poly((u, a), (u - 1.6, a + 2.8), (u + 1.6, a + 2.8), (u, a))
        else:
            poly((u - 1.6, a), (u + 1.6, a), (u, a + 2.8), (u - 1.6, a))


def drive(x, unit, ins, outs):
    # Блок привода с собственным двигателем, команды и подтверждения.
    offset = 8 if readable else 0
    box(x - 12.5, 228.5 + offset, 25, 17)
    T(x, 237 + offset, "Привод " + unit, 3.8, 21)
    line(x + 12.5, 237 + offset, x + 15, 237 + offset)
    circle(x + 20.5, 237 + offset, 5.5)
    T(x + 20.5, 237 + offset, "M", 4)
    for j, n in enumerate(ins):
        a = x + 9.15 * (j - (len(ins) - 1) / 2)
        T(a, 202, n, 4)
        line(a, 206, a, 213.5, 4)
        T(a, 217.2, tag(n), 3.55, 8)
        line(a, 221, a, 228.5 + offset, 4)
    for j, n in enumerate(outs):
        a = x + 9.15 * (j - (len(outs) - 1) / 2)
        line(a, 245.5 + offset, a, 253 + offset, 4)
        T(a, 257 + offset, tag(n), 3.45, 8.35)
        line(a, 261 + offset, a, 269 + offset, 4)
        T(a, 273 + offset, n, 4)


def station():
    x = 245
    box(x - 32, 144, 64, 16)
    T(x, 152, "Станок К1620Ф3    E, M", 4.05, 56)
    for j, n in enumerate([14, 15, 19, 20, 21, 22]):
        u = x + 10.5 * (j - 2.5)
        T(u, 116, n, 4)
        line(u, 120, u, 126, 4)
        T(u, 130, tag(n), 3.6, 8.5)
        line(u, 134, u, 144, 4)
    for j, n in enumerate([34, 35, 37, 38]):
        u = x + 15 * (j - 1.5)
        line(u, 160, u, 169, 4)
        T(u, 173, tag(n), 3.6, 12.5)
        line(u, 177, u, 183, 4)
        T(u, 187, n, 4)


def magazine():
    # Замкнутая цепь. Рабочее гнездо у правого торца на оси B1.
    ya = 162
    a, b = 55, 94
    for r in (23, 11):
        for s in (-1, 1):
            line(a, ya + r * s, b, ya + r * s, 1)
        arc(a, ya - r, a - r, ya, a, ya + r)
        arc(b, ya - r, b + r, ya, b, ya + r)
    for j in range(5):
        u = a + (b - a) * j / 4
        for s in (-1, 1):
            line(u, ya + s * 11, u, ya + s * 23)
            if j:
                circle(u - (b - a) / 8, ya + s * 17, 2.95, 2)
    for side, u in ((-1, a), (1, b)):
        for angle in (-67.5, -22.5, 22.5, 67.5):
            d = math.radians(angle)
            line(
                u + side * 11 * math.cos(d),
                ya + 11 * math.sin(d),
                u + side * 23 * math.cos(d),
                ya + 23 * math.sin(d),
            )
        for angle in (-45, 0, 45):
            d = math.radians(angle)
            circle(
                u + side * 17 * math.cos(d),
                ya + 17 * math.sin(d),
                3.7 if side == 1 and not angle else 2.95,
                1 if side == 1 and not angle else 2,
            )
    line(28, ya, 166, ya, 3)
    T(74.5, 156.5, "F", 4.5)
    arrow(58, 133, 82, 133)
    leader(44, 182, 37, 192, 1, -1)
    leader(113.8, 164.4, 123, 176, 2)
    # Датчик наличия у того же гнезда, в которое D2 отдаёт деталь.
    terminal(79, 122, 18)
    if readable:
        T(79, 112.5, 18, 3.6)
    poly((83.44, 124.30), (111, 138.5), (111, 158.3))
    dot(111, 158.3, 0.57)


def lathe():
    # Условный план из задания № 7. Шпиндель слева, суппорт справа.
    for x, y, end, t, st in [(111, 47, 264, 104, 1), (113, 49, 262, 102, 2)]:
        poly((179, t), (x, t), (x, y), (end, y), (end, t), (185, t), st=st)
    line(107, 76, 176, 76, 3)
    line(188, 76, 268, 76, 3)
    box(117, 62, 18, 28)
    T(126, 69, "M", 4.1)
    T(126, 83, 6, 3.8)
    box(135, 67, 5, 18)
    box(140, 64, 5, 24)
    T(138, 58, "E", 4.1)
    # Патрон и деталь.
    for s in (-1, 1):
        poly(
            (145, 76 + s * 9.5),
            (151, 76 + s * 9.5),
            (151, 76 + s * 5.25),
            (145, 76 + s * 5.25),
            st=1,
        )
    box(145, 70.75, 16, 10.5)
    for j in range(4):
        line(145 + 3.1 * j, 81.25, 145 + 3.1 * j + 6.6, 70.75)
    # Двухпозиционное захватное устройство.
    for s, unit in [(-1, "D2"), (1, "D1")]:
        a = 182 + s * 11
        line(a, 67, a, 85, 1)
        for d in (-1, 1):
            poly(
                (a, 76 + d * 9),
                (a + s * 13, 76 + d * 9),
                (a + s * 13, 76 + d * 5.25),
                (a + s * 9.5, 76 + d * 5.25),
                (a + s * 9.5, 76 + d * 6),
                (a, 76 + d * 6),
                st=1,
            )
            line(a, 76 + d * 3, 182 + s * 6, 76 + d * 3, 1)
        T(182 + s * 20.8, 90.5, unit, 4.0)
    box(176, 70, 12, 12)
    circle(182, 76, 4.4)
    T(182, 76, "C", 4, 7)
    box(203, 70.75, 16, 10.5)
    for j in range(4):
        line(203 + 3.1 * j, 81.25, 203 + 3.1 * j + 6.6, 70.75)
    # Суппорт с резцедержателем.
    box(231, 60, 24, 32)
    box(235, 65, 16, 22, 2)
    for u in (239, 247):
        for w in (69, 83):
            circle(u, w, 1.3, 2)
    poly((231, 72), (225, 72), (221, 76), (231, 76), st=1)
    leader(264, 94, 271, 102, 4)
    leader(188, 82, 192.5, 99, 5)
    # Метка разворота C.
    arc(172, 65, 182, 59, 192, 65, 2)
    poly((191.2, 62.2), (192, 65), (189.35, 64.1))
    T(182, 55, "180°", 3.65, 13)
    # Контроль захватов. Сплошные выноски заканчиваются в точках контроля.
    for x, n, u, w in [
        (131, 13, 155.5, 70.75),
        (147, 12, 160, 67),
        (163, 11, 169, 67),
        (201, 8, 195, 67),
        (217, 9, 204, 67),
        (238, 10, 212, 70.75),
    ]:
        y = 37 if readable else 33
        if not readable:
            T(x, 15.7, n, 4.1)
            line(x, 20, x, 28, 4)
        elif n in (10, 13):
            T(x, 27.5, n, 3.6)
        terminal(x, y, n)
        length = math.hypot(u - x, w - y)
        line(x + 5 * (u - x) / length, y + 5 * (w - y) / length, u, w)
        dot(u, w, 0.55)


def robot():
    x, y = 182, 162
    line(x, 85, x, 157, 3)
    line(x, 167, x, 181, 3)
    # Колонна и телескопическая рука, показана позиция B2.
    box(179, 82, 6, 31)
    box(174, 109, 16, 39)
    box(176, 111, 12, 4, 2)
    circle(x, y, 14)
    circle(x, y, 10.5, 2)
    T(x, y, "B", 5.1, 7)
    T(165, 126.5, "A", 4.7)
    arrow(195, 113, 195, 136, True)
    # Оси положений и направление отвода. Угол B3 условный.
    T(141, 157, "B1", 4)
    T(170, 97.5, "B2", 4)
    line(189.6, 150.25, 218.9, 105, 3)
    T(210, 109, "B3", 3.85)
    arc(156, 157, 160, 148, 167, 142.5, 2)
    poly((164.3, 142.7), (167, 142.5), (165.4, 144.9))
    leader(192.2, 171.6, 202, 184, 3)
    for u, n, h in [(79, 18, 117), (90, 1, 138), (101, 2, 114)]:
        if readable:
            if n != 18:
                terminal(150, h, n)
                line(155, h, 174, h)
                dot(174, h, 0.72)
            continue
        T(u, 15.7, n, 4.1)
        if n == 1:
            poly((u, 20), (u, 123), (124, 123), (124, h), (145, h), st=4)
        else:
            line(u, 20, u, h, 4)
            if n == 2:
                line(u, h, 145, h, 4)
        if n != 18:
            terminal(150, h, n)
            line(155, h, 174, h)
            dot(174, h, 0.72)


def panel():
    # 9 отдельных входов, 6 выходов и 4 группы. Связь с рабочим
    # местом показана как информационная, без дополнительных каналов.
    pen.ksLayer(1)
    left, s1, end = 28, 72, 284
    box(left, 297, end - left, 51)
    line(s1, 297, s1, 348, 1)
    for w in (314, 331):
        line(left, w, end, w, 1)
    for y, z in [
        (305.5, "Приборы по месту"),
        (322.5, "Шкаф управления"),
        (336.7, "Рабочее место"),
        (342.7, "оператора"),
    ]:
        T((left + s1) / 2, y, z, 4.25 if y < 333 else 3.8, 40.5)
    cols = [1, 2, "B", "C", 8, 9, 10, 11, 12, 13, "E,M", "F", 18, 23, 24, 30, 31, 32, 33]
    xs = [s1 + 1.25 + (end - s1 - 2.5) * (j + 0.5) / 19 for j in range(19)]
    line(xs[0], 339.5, xs[-1], 339.5)
    for x, n in zip(xs, cols):
        mix = isinstance(n, str)
        z = n if mix else tag(n)
        T(x, 290.5, n, 4.05, 9.5)
        if not mix and n <= 22:
            line(x, 297, x, 300.5)
            circle(x, 305.5, 5)
            if n != 18 and not z.startswith("p"):
                line(x - 5, 305.5, x + 5, 305.5)
                T(x, 303.4, "ZE", 2.55, 5.7)
                T(x, 307.6, n, 2.55, 6.1)
            else:
                T(x, 305.5, z, 3.45, 7.4)
            line(x, 310.5, x, 317.5)
        else:
            line(x, 297, x, 317.5, 4)
        circle(x, 322.5, 5)
        T(x, 322.5, z, 3.45, 7.5)
        line(x, 327.5, x, 339.5)
        dot(x, 339.5, 0.75)


def draw_A():
    for j, (key, label) in enumerate(
        [
            ("A", "рука"),
            ("B", "колонна"),
            ("C", "головка"),
            ("D1", "захват заготовки"),
            ("D2", "захват детали"),
            ("E", "патрон"),
            ("F", "накопитель"),
            ("M", "обработка"),
        ]
    ):
        T(34, 27 + j * 8, key, 3.65, 7)
        T(40, 27 + j * 8, "–", 3.65)
        T(44, 27 + j * 8, label, 3.65, 30, False)
    magazine()
    lathe()
    robot()
    station()
    pnew(49, "A", 23)
    pnew(88 if readable else 91, "D1", 30)
    pnew(127 if readable else 133, "D2", 32)
    drive(170, "B", [3, 4, 5], [25, 26, 27])
    drive(211, "C", [6, 7], [28, 29])
    drive(252, "F", [16, 17], [36])
    panel()


# Б. Верхнее состояние соответствует единице. Уровень в конце каждого
# такта берётся из модели, положение наклонного участка по времени условно.
def stroke(x, y, direct, length=7.6):
    a = x - length / 2
    if direct:
        line(a, y, a + length, y, 1)
    else:
        for k in (0, 1, 2):
            u = a + k * length * 0.375
            line(u, y, u + length * 0.25, y, 1)


def draw_B():
    x0, left, right = 31, 57, 274
    dx = (right - left) / 22
    y0, top, rh = 18, 27, 6.45
    bottom = top + 46 * rh
    box(x0, y0, right - x0, bottom - y0, 2)
    for x in (38.5, 50, left):
        line(x, y0, x, bottom)
    for x, z in [(34.75, "№"), (44.25, "Узел"), (53.5, "S0")]:
        T(x, 22.5, z, 3.3, 9)
    for j in range(22):
        x = left + j * dx
        if j:
            if readable:
                line(x, y0, x, top)
                line(x, top, x, bottom, 4)
            else:
                line(x, y0, x, bottom)
        T(x + dx / 2, 22.5, j + 1, 4, 8)
        if readable:
            continue
        # Прерываем линию в пределах ячейки с позиционным обозначением.
        # Читаемость сохраняется при любом режиме вывода фона текста.
        unit = model.steps[j][0][0]
        if unit == "X":
            unit = "M"
        mid = x + dx / 2
        if unit in ("B", "C", "M"):
            row = sum(
                1 + len(model.indices(z, True)) + len(model.indices(z, False))
                for z in list(model.axes)[: list(model.axes).index(unit)]
            )
            line(mid, top, mid, top + row * rh, 4)
            line(mid, top + (row + 1) * rh, mid, bottom, 4)
        else:
            line(mid, top, mid, bottom, 4)
    r = 0
    curves = {}
    for unit in model.axes:
        y = top + r * rh
        line(x0, y, right, y)
        T(44.25, y + rh / 2, unit, 3.75)
        for j, (act, *_) in enumerate(model.steps):
            if act.startswith(unit) or (unit == "M" and act in ["X", "X0"]):
                x = left + (j + 0.5) * dx
                if act[-1] in "+−" or act == "F":
                    stroke(x, y + rh / 2, act[-1] != "−")
                else:
                    T(x, y + rh / 2, act, 3.25, 8.5)
        r += 1
        for n in model.indices(unit, False) + model.indices(unit, True):
            y = top + r * rh
            line(x0, y, left if readable else right, y)
            z = tag(n)
            T(34.75, y + rh / 2, n, 2.85)
            T(44.25, y + rh / 2, z, 3.45, 9.7)
            vals = [
                int(z in (s if n <= 22 else model.outputs(k))) for k, s in enumerate(model.states)
            ]
            T(53.5, y + rh / 2, vals[0], 3)

            def lev(value):
                return y + rh - 1.22 - (rh - 2.44) * value

            pts = [(left, lev(vals[0]))]
            for k in range(1, 23):
                x = left + (k - 1) * dx
                u, w = vals[k - 1 : k + 1]
                if k == 2 and z in ("f1", "p21"):
                    pts.extend(
                        [
                            (x + dx * d, lev(e))
                            for d, e in [(0.10, 1), (0.26, 0), (0.54, 0), (0.70, 1)]
                        ]
                    )
                elif u != w:
                    d = 0 if n > 22 else (0.76 if w else 0.12)
                    if z == "m5" and k == 10:
                        d = 0.16
                    if z in ("m1", "m2") and k == 10:
                        d = 0.40
                    if z == "m3" and k == 22:
                        d = 0.49
                    if z == "f3" and k == 2:
                        d = 0.78
                    pts.extend([(x + d * dx, lev(u)), (x + (d + 0.17) * dx, lev(w))])
            pts.append((right, lev(vals[-1])))
            curves[n] = pts
            r += 1
    assert r == 46 and len(curves) == 38
    pen.ksLayer(1)
    for pts in curves.values():
        poly(*pts, st=1)
    for x, label, fwd in [(38, "Прямой ход", True), (96, "Обратный ход", False)]:
        stroke(x, 337, fwd, 14)
        T(x + 11, 337, label, 3.75, 47, False)
    T(185, 337, "S0  –  исходное состояние", 3.65, 60)
    T(250, 337, "Время условное", 3.75, 48)


# В. Уравнения в ромбах дают тот же предикат, что model.steps.
# Квитанция f3 в такте 2 проверяется по фронту, а не по уровню.
def equations(logic):
    words = logic.split()
    edge = [z[1:] for z in words if z.startswith("^")]
    high = [z for z in words if not z.startswith(("^", "!"))]
    low = [z[1:] for z in words if z.startswith("!")]
    eq = edge + ["=".join(group + [str(v)]) for group, v in ((high, 1), (low, 0)) if group]
    if len(words) <= 2:
        return [", ".join(eq)]
    return eq


def draw_C():
    def pill(x, y, z, w=42, h=9):
        r = h / 2
        for d in (-1, 1):
            a = x + d * (w / 2 - r)
            arc(a, y - r, a + d * r, y, a, y + r)
            line(x - w / 2 + r, y + d * r, x + w / 2 - r, y + d * r, 1)
        T(x, y, z, 3.8, w - 5)

    def con(x, y, n):
        circle(x, y, 4.0)
        T(x, y, n, 3.5)

    hw = 23.5
    ih = 11
    dh = 8.6
    stride = 53.6
    gap1, gap2 = 5, 4

    def io(x, y, z):
        poly(
            (x - hw + 3.6, y),
            (x + hw, y),
            (x + hw - 3.6, y + ih),
            (x - hw, y + ih),
            (x - hw + 3.6, y),
            st=1,
        )
        T(x, y + ih / 2, z, 3.85, 2 * hw - 10)

    def test(x, y, texts, front=False):
        poly((x - hw, y), (x, y - dh), (x + hw, y), (x, y + dh), (x - hw, y), st=1)
        for k, z in enumerate(texts):
            edge = front and k == 0
            yy = y + (k - (len(texts) - 1) / 2) * 4.0
            a, _ = T(
                x + 1.25 * edge,
                yy,
                z,
                3.5 if len(texts) == 1 else 3.05,
                (1.25 if len(texts) == 1 else 0.94) * hw,
            )
            if edge:
                arrow(a - 1.6, yy + 1.55, a - 1.6, yy - 1.55)

    def yes(x, y):
        T(x + 6, y + dh + (stride - 2 * ih - gap1 - gap2 - 2 * dh) / 2, "да", 2.85)

    def step(x, y, t):
        _, _, logic, *_ = model.steps[t - 1]
        outputs = model.outputs(t)
        if readable and 11 <= t <= 21:
            outputs = outputs - {"YM3"}
        command = ", ".join(s + "=1" for s in sorted(outputs)) if t != 22 else "YM3=0"
        z = ", ".join(s.lstrip("!^") for s in logic.split())
        T(x - hw - 3, y + ih / 2, t, 3.15, 6.8)
        io(x, y, command)
        if readable:
            b = y + 31.6
            poll = y + 17
            line(x, y + ih, x, b - dh)
            test(x, b, equations(logic), t == 2)
            poly((x - hw, b), (x - hw - 7.5, b), (x - hw - 7.5, poll))
            arrow(x - hw - 7.5, poll, x, poll)
            T(x - hw - 3.8, b - 4.3, "нет", 2.85, 6.4)
            T(x + 6, b + dh + 4.5, "да", 2.85)
            return b + dh
        line(x, y + ih, x, y + ih + gap1)
        a = y + ih + gap1
        io(x, a, z)
        line(x, a + ih, x, a + ih + gap2)
        b = a + ih + gap2 + dh
        test(x, b, equations(logic), t == 2)
        poly((x - hw, b), (x - hw - 7.5, b), (x - hw - 7.5, a + ih / 2))
        arrow(x - hw - 7.5, a + ih / 2, x - hw + 1.8, a + ih / 2)
        T(x - hw - 3.8, b - 4.3, "нет", 2.85, 6.4)
        yes(x, b)
        return b + dh

    x0 = 61.5
    pitch = 62.5
    pill(x0, 14, "НАЧАЛО")
    line(x0, 18.5, x0, 24)
    box(x0 - hw, 24, 2 * hw, 10)
    T(x0, 29, "Все выходы равны 0", 3.45, 2 * hw - 5)
    line(x0, 34, x0, 39.4)
    con(x0 + hw + 6, 36.7, 4)
    arrow(x0 + hw + 2, 36.7, x0, 36.7)
    test(x0, 48, ["S0=1"])
    poly((x0 - hw, 48), (x0 - hw - 6, 48), (x0 - hw - 6, 52.5))
    pill(x0 - hw - 6, 57, "СТОП", 18)
    T(x0 - hw - 4, 44, "нет", 2.7, 7)
    T(x0 + 6, 59.7, "да", 2.85)
    line(x0, 56.6, x0, 63)
    for j, (first, last) in enumerate([(1, 6), (7, 12), (13, 18), (19, 22)]):
        x = x0 + pitch * j
        start = 63 if not j else 24
        if j:
            con(x, 14, j)
            line(x, 18, x, start)
        for t in range(first, last + 1):
            y = start + stride * (t - first)
            end = step(x, y, t)
            if t < last:
                line(x, end, x, y + stride)
        if j < 3:
            line(x, end, x, end + 7)
            con(x, end + 11, j + 1)
    b = end + (25 if readable else 17)
    line(x, end, x, b - dh)
    test(x, b, ["R=1"])
    line(x + hw, b, x + hw + 6, b)
    con(x + hw + 10, b, 4)
    T(x + hw + 2, b - 3.8, "да", 2.85)
    T(x + 6, b + dh + 5, "нет", 2.85)
    line(x, b + dh, x, b + dh + 10)
    pill(x, b + dh + 14.5, "КОНЕЦ")
    for i, z in enumerate(["S0  –  исходное состояние", "R   –  разрешение повтора"]):
        T(x - 27, 295 + 8 * i, z, 3.45, 56, False)
    arrow(x - 25.5, 313, x - 25.5, 309)
    T(x - 21, 311, "–  положительный фронт", 3.45, 50, False)
    T(x - 27, 325, "Слева  –  номер такта.", 3.1, 57, False)
    if readable:
        T(x - 27, 332, "В ромбе опрашиваются входы.", 3.1, 57, False)
        T(x - 27, 339, "YM3=1 в тактах 10–21.", 3.1, 57, False)
        T(x - 27, 346, "Прочие неуказанные выходы равны 0.", 3.1, 57, False)
    else:
        T(x - 27, 332, "Неуказанные выходы равны 0.", 3.1, 57, False)


def capture(path, key):
    textdata = []
    for o in items(ts):
        p = struct(28)
        assert pen.ksGetObjParam(o.Reference, p, -1) == 4
        f = font(p)[-1]
        assert f.fontName == "ГОСТ тип А", o.Str
        textdata.append([o.Str, o.X, 420 - o.Y, o.Width, f.height, f.ksu, o.LayerNumber])
    lines = [
        [o.X1, 420 - o.Y1, o.X2, 420 - o.Y2, o.Style, o.LayerNumber] for o in items(v.LineSegments)
    ]
    circles = [
        [o.X - o.Radius, 420 - o.Yc, o.Radius, o.Style, o.LayerNumber] for o in items(v.Circles)
    ]
    data = dict(
        stamp=stampvalues(), letters=textdata, lines=lines, circles=circles, arcs=v.Arcs.Count
    )
    path.with_suffix(".json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    labels = [t[0] for t in textdata]
    assert not any(
        "ЧПУ" in z or z in ("ЭП", "BE", "YA", "I/HS", "I/O", "DI", "DO", "HS", "I", "АРМ")
        for z in labels
    )

    def norm(seg):
        return tuple(round(x, 4) for x in seg[:5])

    if expected_lines:
        a = Counter(map(norm, lines))
        b = Counter(map(norm, expected_lines))
        assert a == b, (a - b, b - a)
    if key in "AB":
        assert all(str(n) in labels and tag(n) in labels for n in range(1, 39)), [
            (n, tag(n)) for n in range(1, 39) if tag(n) not in labels or str(n) not in labels
        ]
    if key == "C":
        assert labels.count("да") == labels.count("нет") == 24
        assert len(circles) == 8 and all(labels.count(str(t)) >= 1 for t in range(1, 23))
    print(
        key,
        len(lines),
        "segments,",
        len(circles),
        "circles,",
        v.Arcs.Count,
        "arcs,",
        len(textdata),
        "texts",
    )
    print("stamp", data["stamp"])


# В поставляемой библиотеке код и постоянные графы набираются GOST type A.
# Для компьютера с кириллическим именем шрифта создаём временную копию
# оформления № 1. Системная библиотека и бинарные потоки CDW не редактируются.
# Временная запись сохраняет длину поля. КОМПАС сам записывает в CDW
# встроенный блок с 10-символьным именем и без нулевого дополнения.
from io import BytesIO
from zipfile import ZipFile


def project_layout(src, dst):
    entry = "3/1.000000"
    src_name = (11).to_bytes(4, "little") + "GOST type A".encode("utf-16-le")
    font = (11).to_bytes(4, "little") + "ГОСТ тип А\0".encode("utf-16-le")
    with ZipFile(src) as orig, ZipFile(dst, "x") as out:
        for i in orig.infolist():
            data = orig.read(i)
            if i.filename == entry:
                tmp = BytesIO()
                with ZipFile(BytesIO(data)) as block, ZipFile(tmp, "w") as new:
                    assert block.namelist() == ["Contents"]
                    record = block.read("Contents")
                    assert record.count(src_name) == 62
                    new.writestr(block.getinfo("Contents"), record.replace(src_name, font))
                data = tmp.getvalue()
            out.writestr(i, data)
    with ZipFile(dst) as test:
        assert test.testzip() is None
        with ZipFile(BytesIO(test.read(entry))) as block:
            assert block.testzip() is None
            assert block.read("Contents").count(font) == 62


def stamp_font(directory):
    sheet = item(doc.LayoutSheets, 0)
    source = Path(sheet.LayoutLibraryFileName)
    assert source.name.upper() == "GRAPHIC.LYT" and sheet.LayoutStyleNumber == 1
    dest = directory / "K1620F3.LYT"
    project_layout(source, dest)
    try:
        sheet.LayoutLibraryFileName = str(dest)
        sheet.LayoutStyleNumber = 1
        assert sheet.Update
    finally:
        dest.unlink()


def verify_layout(path):
    with ZipFile(path) as file:
        assert file.testzip() is None
        (name,) = [n for n in file.namelist() if n.startswith("images/") and n.endswith(".tb")]
        with ZipFile(BytesIO(file.read(name))) as tab:
            assert tab.testzip() is None
            b = tab.read("Contents")
            assert "GOST type A".encode("utf-16-le") not in b
            assert b.count((10).to_bytes(4, "little") + "ГОСТ тип А".encode("utf-16-le")) == 62


def run(key, build, inspect=False):
    global doc, expected_lines
    prev, folder, title = (READABLE_REVISIONS if readable else REVISIONS)[key]
    expected_lines = []
    out = build / folder
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"K1620F3_{key}.cdw"
    if path.exists():
        raise FileExistsError(path)
    if inspect:
        shutil.copyfile(root / folder / path.name, path)
        verify_layout(path)
        doc = app.Documents.Open(str(path), True, True)
        try:
            assert Path(doc.PathName) == path
            readview()
            assert stampvalues()[0] == title
            capture(path, key)
        finally:
            doc.Close(0)
        return
    shutil.copyfile(root / prev / path.name, path)
    print("Building", path, flush=True)
    doc = app.Documents.Open(str(path), True, False)
    try:
        assert Path(doc.PathName) == path
        readview()
        original = stampvalues()
        assert original == [
            title,
            "КП-02068999-26-07-00.00.000.ДР",
            "1:1",
            "ОмГТУ, АТП-242",
            "Жамилев Э.Р.",
            "Аристов В.В.",
        ]
        if not readable:
            stamp_font(out)
        assert stampvalues() == original
        clear()
        globals()["draw_" + key]()
        doc.Save()
    finally:
        doc.Close(0)
    verify_layout(path)
    pdf = path.with_suffix(".pdf")
    print(key, "export", conv.Convert(str(path), str(pdf), 0, False), flush=True)
    assert pdf.is_file() and pdf.stat().st_size > 10000
    doc = app.Documents.Open(str(path), True, True)
    try:
        readview()
        assert stampvalues() == original
        capture(path, key)
    finally:
        doc.Close(0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("build", help="Новая папка внутри K1620F3/build")
    parser.add_argument("sheets", nargs="?", default="ABC")
    parser.add_argument("--readable", action="store_true", help="Редакции A19_v6, B_v4 и C_v6")
    parser.add_argument(
        "--inspect",
        action="store_true",
        help="Считать объекты из копий опубликованных CDW без перестроения",
    )
    args = parser.parse_args()
    readable = args.readable
    assert re.fullmatch(r"[A-Za-z0-9_-]+", args.build)
    assert args.sheets and set(args.sheets) <= set(READABLE_REVISIONS if readable else REVISIONS)
    model.validate()
    for key in args.sheets:
        run(key, root.parent.parent / "build" / args.build, args.inspect)
