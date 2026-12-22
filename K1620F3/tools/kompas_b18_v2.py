"""Исправление перехода Б18 1→2 на отдельной копии в КОМПАС-3D."""
from pathlib import Path
from collections import Counter
import json
import re
import sys
import kompas_revision as k


assert re.fullmatch(r'b18v2_check[0-9]+', sys.argv[1])
build = Path('K1620F3/build').resolve()
algorithm = build / 'c18_check02/C18_v1/K1620F3_C.json'
assert algorithm.with_suffix('.cdw').read_bytes() == (k.root / 'C18_v1/K1620F3_C.cdw').read_bytes()
data = json.loads(algorithm.read_text(encoding='utf-8'))
condition = [s for s, x, y, *_ in sorted(data['texts'], key=lambda row: row[2])
             if abs(x - 62) < 0.01 and 148 < y < 155]
assert condition == ['KM2=KM3=y10=0', 'b1=f1=1']
expected = {}


def text_row(o):
    p = k.struct(28)
    assert k.pen.ksGetObjParam(o.Reference, p, -1) == 4
    f = k.font(p)[-1]
    assert f.fontName == 'ГОСТ тип А'
    return (o.Str, round(o.X + o.Width / 2, 4), round(420 - o.Y, 4),
            round(o.Width, 4), round(f.height, 4), round(f.ksu, 4), o.LayerNumber)


def segment(o):
    return tuple(round(x, 4) for x in (o.X1, 420-o.Y1, o.X2, 420-o.Y2, o.Style))


def replace_label():
    refs = []
    texts, lines = [], []
    old = {('b1', 44.725, 301.8), ('f1', 51.725, 301.8), ('m', 58.4, 301.8)}
    for o in k.items(k.ts):
        r = text_row(o)
        if r[:3] in old:
            old.remove(r[:3])
            refs.append(o.Reference)
        else:
            texts.append(r)
    assert not old
    for o in k.items(k.v.LineSegments):
        r = segment(o)
        if r == (56.6206, 297.67, 60.6994, 297.67, 2):
            refs.append(o.Reference)
        else:
            lines.append(r)
    assert len(refs) == 4 and k.v.Circles.Count == 2
    for ref in refs:
        assert k.pen.ksDeleteObj(ref)
    k.pen.ksLayer(0)
    for label, y in zip(condition, (295.6, 300.2)):
        k.T(51.4, y, label, 3.2)
        r = text_row(k.item(k.ts, k.ts.Count - 1))
        assert r[:3] == (label, 51.4, round(y + 1.6, 4))
        print(r, flush=True)
        texts.append(r)
    expected.update(texts=Counter(texts), lines=Counter(lines))


def verify(path, key):
    texts = [text_row(o) for o in k.items(k.ts)]
    lines = [segment(o) for o in k.items(k.v.LineSegments)]
    assert Counter(texts) == expected['texts']
    assert Counter(lines) == expected['lines']
    assert k.v.Circles.Count == 2
    assert [s for s,x,y,*_ in sorted(texts, key=lambda r:r[1]) if x>60 and y<81] == list(map(str, range(1,19)))
    assert len([s for s,x,y,*_ in texts if 44<x<60 and 93<y<275.4]) == 19
    path.with_suffix('.json').write_text(json.dumps(dict(stamp=k.stampvalues(), texts=texts,
        segments=lines), ensure_ascii=False), encoding='utf-8')
    print('Reopened CDW, verified all', len(texts), 'labels and', len(lines), 'segments.')


k.readable = True
k.READABLE_REVISIONS['B'] = ('B18_v1', 'B18_v2', 'Циклограмма')
k.clear = lambda: None
k.draw_B = replace_label
k.capture = verify
k.run('B', build / sys.argv[1])
