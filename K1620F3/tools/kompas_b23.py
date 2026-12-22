"""Лист Б для A23_v1. Время условное, t=1 соответствует концу такта 1."""
import sys, re, json
from pathlib import Path
from collections import Counter
import kompas_revision as k
from kompas_revision import line,T,stroke,box

labels='a1 a2 b1 b2 b3 c1 c2 d1 d2 e1 e2 f1 m YA1 KM1 KM2 YA4 YA2 YA3 y7 y8 KM3 y10'.split()
# Знак задаёт направление движения. Для D и E прямой ход — зажим.
groups=[
 ('A',[14,1,2],[3,-5,7,-9,11,-19]),
 ('B',[15,16,3,4,5],[10,14,-16,-20]),
 ('C',[17,6,7],[6,-15]),
 ('D1',[18,8],[4,-18]),('D2',[19,9],[-8,12]),
 ('E',[20,21,10,11],[-13,17]),('F',[22,12],[2]),('M',[23,13],[1])]
# Начало и конец фронтов заданы долями такта. Между концевиками есть зона хода.
high={
 1:[(0,2.38),(5,6.38),(9,10.38),(19,20)],
 2:[(3,4.38),(7,8.38),(11,18.38)],
 3:[(0,9.38),(19.82,20)],4:[(9.82,13.38),(15.82,19.38)],5:[(13.82,15.38)],
 6:[(0,5.38),(15,20)],7:[(6,14.38)],
 8:[(4,17.55)],9:[(0,7.55),(12,20)],
 10:[(12.82,16.38)],11:[(0,12.38),(16.82,20)],
 12:[(0,1.38),(1.82,20)],13:[(0,.82),(9,20)],
 14:[(2.18,4.18),(6.18,8.18),(10.18,18.18)],
 15:[(9.18,10),(13.18,14)],16:[(15.18,16),(19.18,20)],
 17:[(5.18,14.18)],18:[(0,3.18),(17.18,20)],19:[(7.18,11.18)],
 20:[(12.18,13.18)],21:[(16.18,17.18)],22:[(1.18,2)],23:[(.18,1)]}
def active(t):
    return {i for i,spans in high.items() if any(a<=t<b or (t==b==20 and i!=16) for a,b in spans)}
def check():
    assert sorted(i for _,ids,_ in groups for i in ids)==list(range(1,24))
    assert sorted(abs(n) for _,_,moves in groups for n in moves)==list(range(1,21))
    assert active(0)==active(20)=={1,3,6,9,11,12,13,18}
    commands=['5a','59','15','1','','4','14','146','46','246','146','14','147','124','1','13','18','15','5','35']
    targets=[[],[12],[2,12],[2,8],[1],[7,1],[2,12],[2,12],[1,13],[4,1],[2,11],[9,11],[10,2],[5,2,10],[6,5,2,10],[4,2,10],[11,2],[2,11],[1,11],[3,1,6,11,12]]
    for n,(cmd,target) in enumerate(zip(commands,targets),1):
        assert {i-13 for i in active(n-.5) if i>13}=={int(x,16) for x in cmd}
        assert set(target)<=active(n)
        assert (8 in active(n))==(4<=n<18) and (9 in active(n))==(n<8 or n>=12)
        assert (13 in active(n))==(n>=9)
    assert 12 not in active(1.5)
    for i in range(2001):
        for pair in [(1,2),(3,4,5),(6,7),(10,11),(15,16),(20,21)]:
            assert len(active(i/100).intersection(pair))<=1
check()
left,x0,right,top,rh=46,29,273,34,9.55
dx=(right-left)/20
bottom=top+31*rh
def X(t):return left+t*dx
def draw():
    box(x0,23,right-x0,bottom-23,2)
    line(left,23,left,bottom)
    for j in range(20):
        if j:line(X(j),23,X(j),bottom)
        line(X(j+.5),top,X(j+.5),bottom,4)
        T(X(j+.5),28.5,j+1,4.5)
    for u in (1,9):line(X(u),16,X(u),21)
    line(X(1),17,X(5)-6,17)
    line(X(5)+6,17,X(9),17)
    T(X(5),17,'КТ',4)
    y=top+rh/2
    for unit,ids,moves in groups:
        line(x0,y-rh/2,right,y-rh/2)
        T((x0+left)/2,y,unit,4.3)
        for t in moves:stroke(X(abs(t)-.5),y,t>0,6.6)
        for i in ids:
            y+=rh
            line(x0,y-rh/2,right,y-rh/2)
            T((x0+left)/2,y,labels[i-1],3.9,14)
            lo,hi=y+2.85,y-2.85
            t=0
            for a,b in high[i]:
                if a:
                    line(X(t),lo,X(a-.18),lo,1)
                    line(X(a-.18),lo,X(a),hi,1)
                end=b-.18 if b<20 or i==16 else b
                line(X(a),hi,X(end),hi,1)
                if end!=b:line(X(end),hi,X(b),lo,1)
                t=b
            if t<20:line(X(t),lo,right,lo,1)
        y+=rh
    assert abs(y-rh/2-bottom)<.001
    stroke(39,344,True,14)
    T(66,344,'Прямой ход',4)
    stroke(123,344,False,14)
    T(153,344,'Обратный ход',4)
    T(249,344,'Время условное',4)
def verify(path,key):
    texts=[]
    for o in k.items(k.ts):
        p=k.struct(28)
        assert k.pen.ksGetObjParam(o.Reference,p,-1)==4
        assert k.font(p)[-1].fontName=='ГОСТ тип А'
        texts.append((o.Str,o.X,420-o.Y))
    assert [z for z,x,y in sorted(texts,key=lambda t:t[2]) if x<left and top<y<bottom]==[z for u,ids,_ in groups for z in [u]+[labels[i-1] for i in ids]]
    assert [z for z,x,y in sorted(texts,key=lambda t:t[1]) if 23<y<top]==list(map(str,range(1,21)))
    segs=[(o.X1,420-o.Y1,o.X2,420-o.Y2,o.Style) for o in k.items(k.v.LineSegments)]
    def norm(a):return tuple(round(x,4) for x in a)
    assert Counter(map(norm,segs))==Counter(map(norm,k.expected_lines))
    path.with_suffix('.json').write_text(json.dumps(dict(stamp=k.stampvalues(),texts=texts,segments=segs),ensure_ascii=False),encoding='utf8')
    print('Verified',len(texts),len(segs))
assert re.fullmatch('b23_check[0-9]+',sys.argv[1])
k.readable=True
k.READABLE_REVISIONS['B']=('B_v4','B23_v1','Циклограмма')
k.draw_B=draw
k.capture=verify
k.run('B',Path('K1620F3/build',sys.argv[1]).resolve())
