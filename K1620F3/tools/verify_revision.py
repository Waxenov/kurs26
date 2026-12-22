"""Сверка CDW по данным повторного открытия через API КОМПАСа.
Снимки и копии должны лежать в отдельном каталоге K1620F3/build.
Проверка не ведёт запись в чертёж. Вызывать без флага -O.
"""

import argparse
import itertools
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.dont_write_bytecode = True
import model as m

FOLDERS = {"A": "A19_v5", "B": "B_v3", "C": "C_v5"}
tag = {n: z for n, (z, *_) in enumerate(m.channels, 1)}


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def close(a, b):
    return abs(a - b) < 0.01


def crosses(x, y, w, h, seg):
    a, b, c, d = seg[:4]

    def portion(p, q, lo, hi):
        if p == q:
            return (0.0, 1.0) if lo <= p <= hi else (1.0, -1.0)
        return sorted(((lo - p) / (q - p), (hi - p) / (q - p)))

    l, r = portion(a, c, x + 0.15, x + w - 0.15)
    u, v = portion(b, d, y - h + 0.1, y - 0.1)
    return max(0, l, u) < min(1, r, v)


class Sheet:
    def __init__(self, key, build, folder=None):
        path = (folder or FOLDERS[key]) + f"/K1620F3_{key}.cdw"
        assert (build / path).read_bytes() == (ROOT / "drawings" / "kompas" / path).read_bytes(), (
            path
        )
        d = load((build / path).with_suffix(".json"))
        self.lines = d["lines"]
        self.circles = d["circles"]
        self.labels = [(z, x + w / 2, y - h / 2) for z, x, y, w, h, *_ in d["letters"]]
        assert d["stamp"][1:] == [
            "КП-02068999-26-07-00.00.000.ДР",
            "1:1",
            "ОмГТУ, АТП-242",
            "Жамилев Э.Р.",
            "Аристов В.В.",
        ]
        for z, x, y, w, h, *_ in d["letters"]:
            assert 20 < x < x + w < 292 and 5 < y - h < y < 415, (key, z)
            assert not any(crosses(x, y, w, h, s) for s in self.lines), (key, z, x, y)
        for a, b in itertools.combinations(d["letters"], 2):
            assert min(a[1] + a[3], b[1] + b[3]) <= max(a[1], b[1]) or min(a[2], b[2]) <= max(
                a[2] - a[4], b[2] - b[4]
            ), (key, a, b)
        print(
            key,
            len(self.labels),
            "текстов,",
            len(self.lines),
            "отрезков,",
            len(self.circles),
            "окружностей,",
            d["arcs"],
            "дуг",
        )

    def at(self, x, y, z=None):
        vals = [t for t, u, v in self.labels if close(x, u) and close(y, v)]
        assert len(vals) == 1, (x, y, z, vals)
        if z is not None:
            assert vals[0] == str(z), (x, y, z, vals)
        return vals[0]

    def line(self, x, y, u, v, style=None):
        assert any(
            all(close(a, b) for a, b in zip(s, (x, y, u, v))) and (not style or s[4] == style)
            for s in self.lines
        ), (x, y, u, v)

    def row(self, y):
        return [t for u, t in sorted((u, t) for t, u, v in self.labels if close(y, v))]


def check_a(a):
    # Номера у датчиков и исполнительных устройств.
    for x, n, y in [
        (79, 18, 122),
        (90, 1, 138),
        (101, 2, 114),
        (131, 13, 33),
        (147, 12, 33),
        (163, 11, 33),
        (201, 8, 33),
        (217, 9, 33),
        (238, 10, 33),
    ]:
        a.at(x, 15.7, n)
        u = 150 if n <= 2 else x
        if n in (10, 13, 18):
            a.at(u, y, tag[n])
        else:
            a.at(u, y - 2.32, "ZE")
            a.at(u, y + 2.32, n)
            if n <= 2:
                a.at(u - 10, y - 3.65, tag[n])
            else:
                a.at(u + 5.6, y - 9, tag[n])
        if n == 1:
            for seg in [
                (90, 20, 90, 123),
                (90, 123, 124, 123),
                (124, 123, 124, 138),
                (124, 138, 145, 138),
            ]:
                a.line(*seg, 4)
        elif n == 2:
            a.line(101, 20, 101, 114, 4)
            a.line(101, 114, 145, 114, 4)
        else:
            a.line(x, 20, x, y - 5, 4)
    for y, ny, ns in [
        (130, 116, [14, 15, 19, 20, 21, 22]),
        (173, 187, [34, 35, 37, 38]),
        (217.2, 202, [3, 4, 5, 6, 7, 16, 17]),
        (257, 273, [25, 26, 27, 28, 29, 36]),
        (237.1, 273, [23, 24, 30, 31, 32, 33]),
    ]:
        for n in ns:
            xs = [u for t, u, w in a.labels if t == tag[n] and close(w, y)]
            assert len(xs) == 1, (n, xs)
            a.at(xs[0], ny, n)
    # Порты и катушки трёх раздельных распределителей 5/2.
    assert a.row(235.6) == ["4", "2"] * 3 and a.row(253.7) == ["5", "1", "3"] * 3
    assert not any(
        close(y, w) and y >= 265 and y < 285 and abs(x - u) > 1 for x, y, u, w, *_ in a.lines
    )
    check_panel(a)


def check_panel(a):
    groups = {
        "B": [3, 4, 5, 25, 26, 27],
        "C": [6, 7, 28, 29],
        "E,M": [14, 15, 19, 20, 21, 22, 34, 35, 37, 38],
        "F": [16, 17, 36],
    }
    cols = [1, 2, "B", "C", 8, 9, 10, 11, 12, 13, "E,M", "F", 18, 23, 24, 30, 31, 32, 33]
    assert a.row(290.5) == list(map(str, cols))
    assert sorted(n for c in cols for n in groups.get(c, [c])) == list(range(1, 39))
    # Девять отметок на плане и 28 в таблице, все диаметром 10 мм.
    assert sum(close(r, 5) for x, y, r, *_ in a.circles) == 37
    points = sorted(x for x, y, r, *_ in a.circles if close(y, 339.5) and close(r, 0.75))
    assert len(points) == 19
    a.line(points[0], 339.5, points[-1], 339.5)
    assert sum(close(y, 305.5) for x, y, *_ in a.circles) == 9
    for x, c in zip(points, cols):
        a.at(x, 290.5, c)
        a.at(x, 322.5, tag.get(c, c))
        a.line(x, 327.5, x, 339.5)
        if isinstance(c, int) and c <= 22:
            if c in (10, 13, 18):
                a.at(x, 305.5, tag[c])
            else:
                a.at(x, 303.4, "ZE")
                a.at(x, 307.6, c)
            a.line(x, 310.5, x, 317.5)
        else:
            a.line(x, 297, x, 317.5, 4)
    print("А: 38 пар номер/обозначение, 19 граф, 19 точек связи, три распределителя")


def check_readable_a(a):
    for x, y, n in [(150, 138, 1), (150, 114, 2), (147, 37, 12),
                    (163, 37, 11), (201, 37, 8), (217, 37, 9)]:
        a.at(x, y - 2.32, "ZE")
        a.at(x, y + 2.32, n)
    for x, y, n in [(79, 122, 18), (131, 37, 13), (238, 37, 10)]:
        a.at(x, y, tag[n])
        a.at(x, y - 9.5, n)
    for y, ny, ns in [
        (130, 116, [14, 15, 19, 20, 21, 22]),
        (173, 187, [34, 35, 37, 38]),
        (217.2, 202, [3, 4, 5, 6, 7, 16, 17]),
        (265, 281, [25, 26, 27, 28, 29, 36]),
        (237.1, 273, [23, 24, 30, 31, 32, 33]),
    ]:
        for n in ns:
            x, = [u for t, u, w in a.labels if t == tag[n] and close(w, y)]
            a.at(x, ny, n)
    assert a.row(235.6) == ["4", "2"] * 3 and a.row(253.7) == ["5", "1", "3"] * 3
    check_panel(a)


def check_b(b):
    assert b.row(22.5) == ["№", "Узел", "S0"] + list(map(str, range(1, 23)))
    left, right = 57, 274
    dx = (right - left) / 22
    rows = 0
    for n, z in tag.items():
        ys = [v for t, u, v in b.labels if t == str(n) and close(u, 34.75)]
        assert len(ys) == 1, n
        y = ys[0]
        b.at(44.25, y, z)
        vals = [int(z in (m.states[t] if n <= 22 else m.outputs(t))) for t in range(23)]
        b.at(53.5, y, vals[0])
        curve = sorted(
            (a, r, c, s)
            for a, r, c, s, st, ly in b.lines
            if ly == 1 and st == 1 and abs(r - y) < 2.1 and abs(s - y) < 2.1
        )
        assert close(curve[0][0], left) and close(curve[-1][2], right)
        for first, second in zip(curve, curve[1:]):
            assert close(first[2], second[0]) and close(first[3], second[1])

        def sample(t):
            pos = left + dx * t
            part = [(r, s) for a, r, c, s in curve if a < pos < c]
            assert len(part) == 1 and close(*part[0]), (n, t, part)
            value = part[0][0]
            assert close(abs(value - y), 2.005), (z, t, value)
            return int(value < y)

        assert int(curve[0][1] < y) == vals[0]
        for t in range(1, 23):
            assert sample(t - 0.015) == vals[t], (n, t, vals[t])
        jumps = sum(not close(r, s) for a, r, c, s in curve)
        assert jumps == sum(p != q for p, q in zip(vals, vals[1:])) + 2 * (n in (16, 18)), (
            n,
            jumps,
        )
        if n in (16, 18):
            assert [sample(t) for t in (1.04, 1.4, 1.75)] == [1, 0, 1]
        if n == 17:
            assert [sample(t) for t in (1.75, 1.98, 2.4)] == [0, 1, 0]
        rows += 1
    for j, (act, *_) in enumerate(m.steps):
        z = act.rstrip("−+")
        if z[0] in "BC":
            z = z[0]
        if z.startswith("X"):
            z = "M"
        y = next(v for t, u, v in b.labels if t == z and close(u, 44.25))
        x = left + dx * (j + 0.5)
        if act[-1] in "+−" or act == "F":
            strokes = [
                (a, c)
                for a, r, c, s, st, ly in b.lines
                if st == 1
                and ly == 0
                and close(r, y)
                and close(s, y)
                and abs((a + c) / 2 - x) < dx / 2
            ]
            assert len(strokes) == (3 if act.endswith("−") else 1), act
        else:
            b.at(x, y, act)
    print("Б:", rows * 22, "уровней на концах тактов, 38 состояний в S0 и 22 действия")


def check_c(c, readable=False):
    labels = [z for z, x, y in c.labels]
    assert labels.count("да") == labels.count("нет") == 24
    assert len(c.circles) == 8
    assert sorted(int(c.at(x, y)) for x, y, *_ in c.circles) == [1, 1, 2, 2, 3, 3, 4, 4]
    assert {"НАЧАЛО", "Все выходы равны 0", "S0=1", "СТОП", "R=1", "КОНЕЦ"} <= set(labels)
    if readable:
        assert labels.count("YM3=1 в тактах 10–21.") == 1
        assert "В ромбе опрашиваются входы." in labels
        assert "Прочие неуказанные выходы равны 0." in labels
    for t, (_, _, logic, *_) in enumerate(m.steps, 1):
        j, r = divmod(t - 1, 6)
        x = 61.5 + 62.5 * j
        y = (24 if j else 63) + 53.6 * r
        c.at(x - 26.5, y + 5.5, t)
        cmd = c.at(x, y + 5.5)
        actual = set(cmd.split(", "))
        if readable and 11 <= t <= 21:
            assert "YM3=1" not in actual
            actual.add("YM3=1")
        assert actual == (
            {z + "=1" for z in m.outputs(t)} if t < 22 else {"YM3=0"}
        ), (t, cmd)
        if readable:
            assert not any(close(x, u) and close(y + 21.5, v) for _, u, v in c.labels)
            center = y + 31.6
            c.line(x, y + 11, x, center - 8.6)
        else:
            poll = c.at(x, y + 21.5)
            assert poll.split(", ") == [z.lstrip("!^") for z in logic.split()], (t, poll)
            center = y + 39.6
        # Восстановление предиката по записям в самом ромбе.
        terms = []
        for z, u, v in c.labels:
            if abs(x - u) > 2 or abs(center - v) > 2.1:
                continue
            for part in z.split(", "):
                if "=" not in part:
                    assert t == 2 and part == "f3"
                    assert (
                        sum(
                            1
                            for a, b, d, e, *_ in c.lines
                            if close(a, d)
                            and close(b - e, 3.1)
                            and abs(x - a) < 6
                            and abs(center - (b + e) / 2) < 3
                        )
                        == 1
                    )
                    terms.append("^f3")
                else:
                    *words, val = part.split("=")
                    assert val in ("0", "1")
                    terms.extend(("!" if val == "0" else "") + word for word in words)
        assert sorted(terms) == sorted(logic.split()), (t, terms, logic)
        c.at(x + 6, center + (13.1 if readable else 11.3), "да")
        c.at(x - 27.3, center - 4.3, "нет")
        # Ветвь «нет» возвращается на опрос, а не на формирование команды.
        c.line(x - 23.5, center, x - 31, center)
        poll_y = y + (17 if readable else 21.5)
        c.line(x - 31, center, x - 31, poll_y)
        c.line(x - 31, poll_y, x if readable else x - 21.7, poll_y)
        if t not in (6, 12, 18, 22):
            c.line(x, center + 8.6, x, y + 53.6)
    for j in (1, 2, 3):
        x = 61.5 + 62.5 * j
        c.at(x, 14, j)
        c.line(x, 18, x, 24)
        prev = x - 62.5
        bottom = (63 if j == 1 else 24) + 5 * 53.6 + (40.2 if readable else 48.2)
        c.line(prev, bottom, prev, bottom + 7)
        c.at(prev, bottom + 11, j)
    c.at(61.5, 48, "S0=1")
    c.at(91, 36.7, 4)
    c.line(87, 36.7, 61.5, 36.7)
    c.at(249, 250, "R=1")
    c.at(282.5, 250, 4)
    c.line(272.5, 250, 278.5, 250)
    print("В: 22 команды, 22 опроса, 22 предиката, 24 пары ветвей и 4 пары соединителей")


def verify(build):
    m.validate()
    graph = [
        "".join(t.itertext())
        for t in ET.parse(ROOT / "documents/graph.svg").iter()
        if t.tag.endswith("text")
    ]
    cycle = load(ROOT / "data/cycle.json")
    signals = load(ROOT / "data/signals.json")
    assert len(signals) == 38 and len(cycle) == 22
    for i, sig in enumerate(signals, 1):
        assert (sig["channel"], sig["tag"], sig["unit"]) == (i, tag[i], m.channels[i - 1][1])
    for j, row in enumerate(cycle):
        act, _, logic, *_ = m.steps[j]
        assert row["step"] == j + 1 and row["action"] == act
        assert row["condition"] == m.cond(logic) and set(row["outputs"]) == m.outputs(j + 1)
        assert (
            set(row["inputs_before"]) == m.states[j] and set(row["inputs_after"]) == m.states[j + 1]
        )
        assert graph[5 + j * 3 : 8 + j * 3] == [str(j + 1), act, m.cond(logic)]
    assert graph[-2:] == ["R · S0 → 1", "¬R → окончание"]
    for key, check in zip("ABC", (check_a, check_b, check_c)):
        check(Sheet(key, build))
    print("Цикл и граф согласованы с моделью. Проверена штатная последовательность.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Запустите Python без флага -O")
    parser = argparse.ArgumentParser()
    parser.add_argument("build", help="Подкаталог K1620F3/build со снимками КОМПАСа")
    parser.add_argument("--readable", action="store_true")
    parser.add_argument("--sheets", default="AB", choices=("A", "B", "AB", "C", "ABC"))
    args = parser.parse_args()
    build = ROOT / "build" / args.build
    if args.readable:
        m.validate()
        if "A" in args.sheets:
            check_readable_a(Sheet("A", build, "A19_v6"))
        if "B" in args.sheets:
            check_b(Sheet("B", build, "B_v4"))
        if "C" in args.sheets:
            check_c(Sheet("C", build, "C_v6"), readable=True)
    else:
        verify(build)
