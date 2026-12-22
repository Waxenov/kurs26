"""Циклограмма К1620Ф3, компактный эскиз 02. Отдельная редакция листа Б."""
from pathlib import Path
from collections import Counter
import json,re,sys
import kompas_revision as k

steps='B- A+ D1+ A- C+ A+ D2- A- B+ A+ D2+ E- B+ C- B- E+ D1- A-'.split()
groups=[('A','YA1 a1 a2'),('B','KM1 KM2 b1 b2 b3'),('C','YA4 c1 c2'),('D1','YA2 d1'),('D2','YA3 d2'),('E','y7 y8 e1 e2')]
# Все отрезки задаются началом и концом полки. Фронты вне полки.
# (t,1) конец восходящего фронта; (t,0) конец нисходящего.
r=.18
ed={
 'YA1':(0,[1+r,3+r,5+r,7+r,9+r,17+r]),
 'a1':(1,[1.41,4,5.41,8,9.41,18]),
 'a2':(0,[2,3.41,6,7.41,10,17.41]),
 'KM1':(0,[8+r,9,12+r,13]),
 'KM2':(0,[r,1,14+r,15]),
 'b1':(0,[.82,8.41]),
 'b2':(1,[.41,8.82,12.41,14.82]),
 'b3':(0,[12.82,14.41]),
 'YA4':(0,[4+r,13+r]),
 'c1':(1,[4.41,14]),'c2':(0,[5,13.41]),
 'YA2':(1,[2+r,16+r]),'d1':(0,[3,16.58]),
 'YA3':(0,[6+r,10+r]),'d2':(1,[6.58,11]),
 'y7':(0,[11+r,12]),'y8':(0,[15+r,16]),
 'e1':(0,[11.82,15.41]),'e2':(1,[11.41,15.82]),
 'y10':(0,[r,.49]),'m':(1,[.31,8]),'KM3':(0,[r,.93]),'f1':(1,[.37,.75])}
def active(t):
 return {z for z,(s,ts) in ed.items() if (s+sum(q<=t for q in ts))%2}
assert len(ed)==23 and len(steps)==18
assert active(0)==active(18)==set('a1 b2 c1 d2 e2 f1 m YA2'.split())
assert 'f1' not in active(.5) and 'm' not in active(1)
req=['b1 a1 c1 f1 e2 d2','a2','d1','a1','c2','a2','a2 f1','a1 m','b2','a2 e2','d2','e1','b3','c1','b2 e1','e2','e2','a1']
out=set('YA1 KM1 KM2 YA4 YA2 YA3 y7 y8 KM3 y10'.split())
cmd=['KM2 YA2 KM3 y10','YA1 YA2','YA1','','YA4','YA1 YA4','YA1 YA4 YA3','YA4 YA3','KM1 YA4 YA3','YA1 YA4 YA3','YA1 YA4','YA1 YA4 y7','KM1 YA1 YA4','YA1','KM2 YA1','YA1 y8','YA1 YA2','YA2']
for n in range(1,19):
 assert set(req[n-1].split())<=active(n)
 assert set(cmd[n-1].split())==active(n-.75)&out
 assert ('d1' in active(n))==(3<=n<17)
 assert ('d2' in active(n))==(n<7 or n>=11)
for n in range(1801):
 for pair in ['a1 a2','b1 b2 b3','c1 c2','e1 e2','KM1 KM2','y7 y8']:
  assert len(active(n/100)&set(pair.split()))<=1
print('Checked commands and transitions, closed cycle.')
X=60; L=31; dx=12; R=X+18*dx
y0=72; top=93; rh=9.6; bottom=top+rh*19
def xx(t):return X+t*dx

expected_text=[]
def text(x,y,z,h):
    u,w=k.T(x,y,z,h)
    expected_text.append((str(z),x,y+h/2))
    return u,w
def bar(x,y,fwd,width):
    k.stroke(x,y,fwd,width)
def arrow(x,u,y):
    k.arrow(x,y,u,y)
def line(x,y,u,v,wt):
    k.line(x,y,u,v,1 if wt>.4 else 2)

def draw():
    for u in [L,X,R]:line(u,y0,u,bottom,.25)
    line(44,top,44,bottom,.18)
    for v in [y0,y0+9.5,top,bottom]:line(L,v,R,v,.23)
    text((L+X)/2,y0+4.75,'Такт',3.65)
    text((L+X)/2,top-5.8,'Ход',3.65)
    for j,op in enumerate(steps):
     if j:line(xx(j),y0,xx(j),bottom,.147)
     mid=xx(j+.5)
     k.line(mid,top,mid,bottom,4)
     text(mid,y0+4.75,j+1,4.35)
     text(mid,top-7.5,op[:-1],3.75)
     bar(mid,top-2.45,op[-1]=='+',7.1)
    cy=top
    for name,tags in groups:
     rows=tags.split()
     text(37.5,cy+len(rows)*rh/2,name,4.35)
     for j,tag in enumerate(rows):
      if cy>top:line(44 if j else L,cy,R,cy,.15 if j else .25)
      y=cy+rh/2
      text(52,y,tag,3.85)
      s,events=ed[tag]
      prev=0
      for t in events:
       u=y+2.92*(1-2*s)
       if t-r>prev:line(xx(prev),u,xx(t-r),u,.52)
       line(xx(t-r),u,xx(t),2*y-u,.52)
       s=1-s;prev=t
      if prev<18:line(xx(prev),y+2.92*(1-2*s),R,y+2.92*(1-2*s),.52)
      cy+=rh
    assert abs(cy-bottom)<.001
    ly=bottom+10
    bar(40,ly,True,13)
    text(65,ly,'Прямой ход',3.5)
    bar(126,ly,False,13)
    text(154,ly,'Обратный ход',3.5)
    text(250,ly,'Время условное',3.5)
    # Условия завершения действий в порядке исходной циклограммы.
    conditions=['b1 f1 ¬m','a2','d1','a1','c2','a2','¬d2 T2','a1 m','b2','a2','d2','e1','b3','c1','b2','e2','¬d1 T1','a1']
    def cond(x,y,z):
     words=z.split()
     ww=[4.0 if w=='¬m' else 4.65 for w in words]
     start=x-(sum(ww)+2.35*(len(words)-1))/2
     for w,wid in zip(words,ww):
      ux,tw=text(start+wid/2,y,w.replace('¬',''),3.2)
      if w.startswith('¬'):line(ux+.2,y-2.53,ux+tw+.32,y-2.53,.2)
      start+=wid+2.35
    for j,z in enumerate(steps):
     x=38.8+(j%9)*25.3
     y=ly+18+15*(j//9)
     text(x,y,z.replace('-','−'),3.8)
     arrow(x+6,261.65 if j%9==8 else x+19.2,y+.2)
     cond(x+12.6,y-3.2,conditions[j])
    for n,v in enumerate(['10','1']):
     y=ly+18+15*n
     k.circle(265.2,y,3.55,2)
     text(265.2,y,v,3.15)

    y=ly+45
    text(124,y,'Такт 1      KM2, KM3, y10',3.45)
    text(169,y,'f1',3.45)
    for n,v in enumerate('101'):
     x=179+11*n
     text(x,y,v,3.45)
     if n<2:arrow(x+2,x+9,y)

def verify(path,key):
    t=[]
    for o in k.items(k.ts):
        p=k.struct(28)
        assert k.pen.ksGetObjParam(o.Reference,p,-1)==4
        assert k.font(p)[-1].fontName=='ГОСТ тип А'
        t.append((o.Str,o.X+o.Width/2,420-o.Y))
    def norm(a):return tuple(round(x,4) for x in a)
    segs=[(o.X1,420-o.Y1,o.X2,420-o.Y2,o.Style) for o in k.items(k.v.LineSegments)]
    assert Counter(map(norm,segs))==Counter(map(norm,k.expected_lines))
    assert k.v.Circles.Count==2
    assert len(t)==len(expected_text)
    for z,x,y in expected_text:
        assert any(z==s and abs(x-u)<.05 and abs(y-v)<.05 for s,u,v in t),(z,x,y)
    assert [z for z,x,y in sorted(t,key=lambda p:p[1]) if x>X and y<81]==list(map(str,range(1,19)))
    rows=[z for z,x,y in sorted(t,key=lambda p:p[2]) if 44<x<X and top<y<bottom]
    assert len(rows)==19 and rows==[z for _,g in groups for z in g.split()]
    # Считываем уровни непосредственно с отрезков CDW в первой четверти и в конце каждого такта.
    for i,tag in enumerate(rows):
        cy=top+(i+.5)*rh
        curve=sorted((x,y,u,v) for x,y,u,v,st in segs if st==1 and abs(y-cy)<3 and abs(v-cy)<3)
        assert abs(curve[0][0]-X)<.01 and abs(curve[-1][2]-R)<.01
        for a,b in zip(curve,curve[1:]):
            assert abs(a[2]-b[0])<.01 and abs(a[3]-b[1])<.01
        for tick in range(1,19):
            for tm in (tick-.75,tick):
                x=xx(tm)
                a,b,u,v=next(q for q in curve if q[0]-.0001<=x<=q[2]+.0001)
                assert (b+(x-a)*(v-b)/(u-a)<cy)==(tag in active(tm)),(tag,tm)
    path.with_suffix('.json').write_text(json.dumps(dict(stamp=k.stampvalues(),texts=t,segments=segs),ensure_ascii=False),encoding='utf8')
    print('Verified',len(t),'texts,',len(segs),'lines, 18 columns, 19 curves')
assert re.fullmatch('b18_check[0-9]+',sys.argv[1])
k.readable=True
k.READABLE_REVISIONS['B']=('B23_v1','B18_v1','Циклограмма')
k.draw_B=draw
k.capture=verify
k.run('B',Path('K1620F3/build',sys.argv[1]).resolve())
