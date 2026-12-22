"""Лист В. Установившийся цикл А23 / Б18, три колонки. КОМПАС-3D v24."""
from pathlib import Path
from itertools import permutations
from collections import Counter
import re, json, sys
import kompas_revision as k
from kompas_revision import poly, line, box, arc, arrow, circle

# Присваивания выполняются один раз на входе. Неперечисленные выходы сохраняются.
commands = [
    'KM2=KM3=y10=1', 'YA1=1', 'YA2=0', 'YA1=0', 'YA4=1', 'YA1=1',
    'YA3=1, пуск T2', 'YA1=0', 'KM1=1', 'KM1=0, YA1=1', 'YA3=0', 'y7=1',
    'y7=0, KM1=1', 'KM1=0, YA4=0', 'KM2=1', 'KM2=0, y8=1',
    'y8=0, YA2=1, пуск T1', 'YA1=0']
guards = ['', 'a2=1', 'd1=1', 'a1=1', 'c2=1', 'a2=1', 'd2=0, T2=1',
          'a1=m=1', 'b2=1', 'a2=1', 'd2=1', 'e1=1', 'b3=1', 'c1=1',
          'b2=1', 'e2=1', 'd1=0, T1=1', 'a1=1']
inputs='a1 a2 b1 b2 b3 c1 c2 d1 d2 e1 e2 f1 m'.split()
outputs='YA1 KM1 KM2 YA4 YA2 YA3 y7 y8 KM3 y10'.split()
def project(code,build):
    p=k.root/(code+'_v1')/('K1620F3_'+code[0]+'.cdw')
    src=k.root.parents[1]/'build'/build/p.parent.name/p.name
    assert p.read_bytes()==src.read_bytes()
    return json.loads(src.with_suffix('.json').read_text(encoding='utf8'))

def audit():
    a=project('A23','a23_check02')
    b=project('B18','b18_check01')
    assert sorted(map(int,a['ends']))==list(range(1,24))
    assert all(any(o[0]==s for o in a['text']) for s in inputs+outputs)
    rows=[s for s,x,y in sorted(b['texts'],key=lambda t:t[2]) if abs(x-52)<.02 and 93<y<275.4]
    assert set(inputs+outputs)-set(rows)=={'m','f1','KM3','y10'}
    def levels(time):
        x=60+time*12
        on=set()
        for i,s in enumerate(rows):
            yc=93+(i+.5)*9.6
            u,v,r,w=next((u,v,r,w) for u,v,r,w,t in b['segments'] if t==1
                         and abs(v-yc)<3 and u-.0001<=x<=r+.0001)
            if v+(x-u)*(w-v)/(r-u)<yc:on.add(s)
        return on
    assert levels(0)==levels(18)==set('a1 b2 c1 d2 e2 YA2'.split())
    # Независимые события допускают разное время реакции станка, цепи и колонны.
    cases=0
    for order in permutations(['b1','f0','f1','m0','m1']):
        if order.index('f0')>order.index('f1') or order.index('m0')>order.index('m1'):continue
        cases+=1
        latched={'KM2','KM3','y10'}
        last=1
        b1,f1,m=0,1,1
        seen=set()
        for event in order:
            seen.add(event)
            if event=='b1':b1=1
            if event[0]=='f':f1=int(event[1])
            if event[0]=='m':m=int(event[1])
            if b1:latched.discard('KM2')
            if not m:latched.discard('y10')
            if not last and f1:latched.discard('KM3')
            last=f1
            assert (not latched and b1 and f1)==({'b1','f0','f1','m0'}<=seen)
    assert cases==30
    on={'YA2'}
    for n,z in enumerate(commands,1):
        for item in z.split(', '):
            if item.startswith('пуск'):
                assert item[5:] in guards[n-1]
                continue
            *names,value=item.split('=')
            for name in names:
                assert name in outputs
                if value=='1':on.add(name)
                else:on.discard(name)
        assert not {'KM1','KM2'}<=on and not {'y7','y8'}<=on
        assert on.intersection(rows)==levels(n-.5).intersection(outputs),(n,on)
        if n==1:
            assert on=={'KM2','KM3','y10','YA2'}
            on={'YA2'}
            continue
        for part in guards[n-1].split(', '):
            *names,value=part.split('=')
            for name in names:
                if name in rows:assert (name in levels(n))==(value=='1')
    assert on=={'YA2'}
    print('A23, B18 verified. 30 event orders, 18 steps.')

hw=30.5
expected=[]
def label(x,y,z,h=3.5,w=0):
    expected.append((str(z),x,y+h/2))
    return k.T(x,y,z,h,w)
def pill(x,y,z):
    for sign in (-1,1):
        u=x+sign*17
        arc(u,y-5,u+sign*5,y,u,y+5)
        line(x-17,y+5*sign,x+17,y+5*sign,1)
    label(x,y,z,4)
def con(x,y,s):
    circle(x,y,4.0)
    label(x,y,s,3.55)
def io(x,y,h,s,n=None):
    poly((x-hw+3.5,y),(x+hw,y),(x+hw-3.5,y+h),(x-hw,y+h),(x-hw+3.5,y),st=1)
    if n:label(x-hw-3.5,y+h/2,n,3.35,6.6)
    if isinstance(s,str):label(x,y+h/2,s,3.75,50)
    else:
        for i,z in enumerate(s):label(x,y+h/2+(i-.5)*5,z,3.35,50)
def diamond(x,y,d,txt):
    poly((x-hw,y),(x,y-d),(x+hw,y),(x,y+d),(x-hw,y),st=1)
    if isinstance(txt,str):label(x,y,txt,3.55,36)
    else:
        for i,z in enumerate(txt):label(x,y+4.8*(i-.5),z,3.12,36)
def loop(x,y,back):
    u=x-hw-9.2
    poly((x-hw,y),(u,y),(u,back))
    arrow(u,back,x-hw+1.75,back)
    label(u+4.4,y-4,'нет',2.92,7.3)
def down(x,y,z):
    line(x,y,x,z)
    label(x+6.7,(y+z)/2-.6,'да',3.0)
def regular(x,y,n,pitch):
    h=9.3+(pitch-46)*.28
    gap=(pitch-2*h-18.0-1.6)/4
    io(x,y,h,commands[n-1],n)
    a=y+h+gap
    line(x,y+h,x,a)
    probe=', '.join(re.findall('[a-zT][0-9]?',guards[n-1]))
    io(x,a,h,probe)
    b=a+h+gap+9
    line(x,a+h,x,b-9)
    diamond(x,b,9,guards[n-1])
    loop(x,b,a+h/2)
    return b+9
def draw():
    x=62
    pill(x,14,'НАЧАЛО')
    line(x,19,x,23)
    box(x-hw,23,2*hw,10)
    label(x,28,'YA2=1, остальные выходы 0',3.45,57)
    line(x,33,x,41)
    con(x-hw-5.8,37,'В')
    arrow(x-hw-1.8,37,x,37)
    io(x,41,13,('a1, a2, b1, b2, b3, c1, c2','d1, d2, e1, e2, f1, m'))
    line(x,54,x,57)
    diamond(x,70,13,('a1=b2=c1=d2=e2=f1=m=1','a2=b1=b3=c2=d1=e1=0'))
    loop(x,70,47.5)
    down(x,83,89)
    # Такт 1. Установку не повторять в петле. У каждого выхода свой сброс.
    io(x,89,10,commands[0],1)
    line(x,99,x,103)
    io(x,103,9,'b1, f1, m')
    line(x,112,x,116)
    box(x-hw,116,2*hw,18)
    label(x,120,'При b1=1 снять KM2',3.35)
    label(x,125,'При m=0 снять y10',3.35)
    label(x,130,'При смене f1 с 0 на 1 снять KM3',3.3,56.5)
    line(x,134,x,138)
    diamond(x,150,12,('KM2=KM3=y10=0','b1=f1=1'))
    loop(x,150,107.5)
    down(x,162,169)
    for col,(x,y,pitch,first,last) in enumerate([(62,169,46,2,6),(149,23,53.5,7,12),(236,23,46.5,13,18)]):
        if col:
            con(x,14,'АБ'[col-1])
            line(x,18,x,y)
        for n in range(first,last+1):
            end=regular(x,y,n,pitch)
            y+=pitch
            if n!=last:down(x,end,y)
        if col<2:
            down(x,end,end+8)
            con(x,end+12,'АБ'[col])
    down(x,end,305)
    diamond(x,315,10,'Повтор цикла?')
    line(x+hw,315,x+hw+9,315)
    con(x+hw+13,315,'В')
    label(x+hw+4.3,311,'да',3.0)
    line(x,325,x,338)
    label(x+6.3,331.5,'нет',3.0)
    pill(x,343,'КОНЕЦ')

def verify(path,key):
    text=[]
    for o in k.items(k.ts):
        p=k.struct(28)
        assert k.pen.ksGetObjParam(o.Reference,p,-1)==4
        assert k.font(p)[-1].fontName=='ГОСТ тип А'
        text.append((o.Str,o.X+o.Width/2,420-o.Y,o.Width))
    assert len(text)==len(expected)
    for z,x,y in expected:
        assert any(z==s and abs(x-u)<.05 and abs(y-v)<.05 for s,u,v,_ in text),(z,x,y)
    assert sorted(int(z) for z,*_ in text if z.isdigit())==list(range(1,19))
    for tag in inputs+outputs:
        assert any(re.search(r'(?<!\w)'+tag+r'(?!\w)',s) for s,*_ in text),tag
    assert k.v.Circles.Count==6 and k.v.Arcs.Count==4
    segs=[(o.X1,420-o.Y1,o.X2,420-o.Y2,o.Style) for o in k.items(k.v.LineSegments)]
    def norm(a):return tuple(round(x,4) for x in a)
    assert Counter(map(norm,segs))==Counter(map(norm,k.expected_lines))
    path.with_suffix('.json').write_text(json.dumps(dict(stamp=k.stampvalues(),texts=text,segments=segs),ensure_ascii=False),encoding='utf8')
    print('Verified',len(text),'texts and',len(segs),'lines in re-opened CDW.')
assert re.fullmatch('c18_check[0-9]+',sys.argv[1])
audit()
k.readable=True
k.READABLE_REVISIONS['C']=('C_v6','C18_v1','Алгоритм управления')
k.draw_C=draw
k.capture=verify
k.run('C',Path('K1620F3/build',sys.argv[1]).resolve())
