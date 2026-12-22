"""Отдельный обзор Б23. Восемь этапов, сохраняющих порядок событий исходного листа."""
from pathlib import Path
import sys, json, math
from collections import Counter
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base.parent/'tools'))
import kompas_revision as k
from kompas_revision import T,line,box

def original(letter):
    p=base/(letter.lower()+'23_check02')/(letter+'23_v1')/('K1620F3_'+letter+'.cdw')
    assert p.read_bytes()==(k.root/p.parent.name/p.name).read_bytes()
    return json.loads(p.with_suffix('.json').read_text(encoding='utf8'))
A=original('A')
B=original('B')
tags='a1 a2 b1 b2 b3 c1 c2 d1 d2 e1 e2 f1 m YA1 KM1 KM2 YA4 YA2 YA3 y7 y8 KM3 y10'.split()
assert sorted(map(int,A['ends']))==list(range(1,24))
assert all(sum(t[0]==tag for t in A['text'])==1 for tag in tags)
curves={}
for row,(tag,x,y) in enumerate(B['texts'][21:52]):
    if tag not in tags:continue
    cy=34+(row+.5)*9.55
    def rel(x):return round((x-46)/11.35,5)
    segments=sorted((rel(x),round(cy-y,4),rel(u),round(cy-v,4)) for x,y,u,v,s in B['segments'] if s==1 and abs(y-cy)<3)
    assert segments[0][0]==0 and segments[-1][2]==20 and segments[0][1]==segments[-1][3]
    assert all(a[2:]==b[:2] for a,b in zip(segments,segments[1:]))
    curves[tag]=segments
assert set(curves)==set(tags)
def onset(t):
    return {tag for tag,segs in curves.items() if any(x<t<=u and a==b==2.85 for x,a,u,b in segs)}
outs=set(tags[13:])
expected=['YA2 y10','YA2 KM3','YA1 YA2','YA1','','YA4','YA1 YA4','YA1 YA4 YA3','YA4 YA3','KM1 YA4 YA3','YA1 YA4 YA3','YA1 YA4','YA1 YA4 y7','YA1 KM1 YA4','YA1','YA1 KM2','YA1 y8','YA1 YA2','YA2','YA2 KM2']
for i,cmd in enumerate(expected):
    assert onset(i+.5)&outs==set(cmd.split())
def fronts(tag):
    return [u for x,a,u,b in curves[tag] if a!=b]
assert fronts('m')==[.82,9] and fronts('f1')==[1.38,1.82]
assert fronts('d2')[-1]<fronts('y7')[0]<fronts('e1')[0]<fronts('b3')[0]<fronts('c1')[-1]
assert fronts('b2')[2]<fronts('y8')[0]<fronts('e2')[-1]<fronts('YA2')[-1]<fronts('d1')[-1]
print('B23: verified 23 curves, 20 command sets and handoff order',flush=True)

cuts=[0,2,5,9,11,13,15,18,20]
groups=[('A','YA1 a1 a2'),('B','KM1 KM2 b1 b2 b3'),('C','YA4 c1 c2'),('D1','YA2 d1'),('D2','YA3 d2'),('E','e1 e2'),('F','f1'),('M','m')]
visible=[s for _,names in groups for s in names.split()]
assert set(tags)-set(visible)=={'y7','y8','KM3','y10'}
left=67
def X(t):
    for i,(l,r) in enumerate(zip(cuts,cuts[1:])):
        if t<=r:return left+26*(i+(t-l)/(r-l))
def draw():
    box(37,82,238,200,2)
    line(50,92,50,282)
    line(left,82,left,282)
    T(52,87,'Этап',4)
    for i in range(8):
        x=left+26*i
        if i:line(x,82,x,282)
        T(x+13,87,i+1,4.7)
        line(x+13,92,x+13,282,4)
    y=92
    for unit,names in groups:
        line(37,y,275,y)
        T(43.5,y+5*len(names.split()),unit,4.3)
        for j,tag in enumerate(names.split()):
            if j:line(50,y,275,y)
            T(58.5,y+5,tag,4,14)
            segs=curves[tag]
            last=left
            for idx,(a,b,c,d) in enumerate(segs):
                if b==d:continue
                # Для читаемости сохраняем угол фронтов при разной длине этапов.
                u=X(c) if c%1==0 else X(a)+2.35 if a%1==0 else (X(a)+X(c)+2.35)/2
                x=u-2.35
                assert x>=last-.001
                start=y+5-(3.15 if b>0 else -3.15)
                line(last,start,x,start,1)
                line(x,start,u,2*y+10-start,1)
                last=u
            end=y+5-(3.15 if segs[-1][-1]>0 else -3.15)
            line(last,end,275,end,1)
            y+=10
    assert y==282
    T(156,295,'Время условное',3.8)
def verify(path,key):
    txt=[]
    for o in k.items(k.ts):
        p=k.struct(28)
        assert k.pen.ksGetObjParam(o.Reference,p,-1)==4 and k.font(p)[-1].fontName=='ГОСТ тип А'
        txt.append((o.Str,o.X,420-o.Y))
    assert [s for s,x,y in sorted(txt,key=lambda z:z[2]) if 50<x<67 and 92<y<282]==visible
    assert sorted(s for s,x,y in txt if x>67 and y<92)==list('12345678')
    def norm(a):return tuple(round(i,4) for i in a)
    segs=[(o.X1,420-o.Y1,o.X2,420-o.Y2,o.Style) for o in k.items(k.v.LineSegments)]
    assert Counter(map(norm,segs))==Counter(map(norm,k.expected_lines))
    print('Preview checked: 8 stages / 19 traces',len(segs))
k.readable=True
k.READABLE_REVISIONS['B']=('B23_v1','overview','Циклограмма')
k.draw_B=draw
k.capture=verify
k.run('B',base/'b8_review')
