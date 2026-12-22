"""К1620Ф3. Лист А, 24 канала. Запуск из корня при работающем КОМПАС v24."""
import kompas_revision as k
from kompas_revision import line, poly, box, T, circle, arrow, dot, arc
from collections import Counter
import sys,math
from pathlib import Path
tags="a1 a2 b1 b2 b3 c1 c2 d1 d2 e1 e2 f1 m y1 y2 y3 y4 y5 y6 y7 y8 y9 y10 y11".split()
ends={}
from kompas_revision import leader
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

def end(x,y,n):
    assert n not in ends
    ends[n]=(x,y)
    T(x,y,n,4)
def sensor(x,y,n,u,w):
    circle(x,y,5)
    line(x-5,y,x+5,y)
    T(x,y-2,'ZS',2.55)
    T(x,y+2,n,2.55)
    r=math.hypot(u-x,w-y)
    line(x+5*(u-x)/r,y+5*(w-y)/r,u,w)
    dot(u,w)
def layout():
    for j,z in enumerate(['A – рука','B – колонна','C – головка','D1, D2 – схваты','E – патрон','F – накопитель','M – станок']):
        T(34,28+j*10,z,4.2,60,False)
    magazine()
    lathe()
    robot()
    for x,n,u in [(158,9,164),(206,8,200)]:
        sensor(x,35,n,u,67)
        T(x+10,35,tags[n-1],3.7)
        line(x,30,x,19,4)
        end(x,14,n)
    for n,h,x in [(1,138,119),(2,114,101)]:
        sensor(147,h,n,174,h)
        T(157,h-4,tags[n-1],3.7)
        line(142,h,x,h,4)
        if n==1:
            line(x,h,x,126,4)
            end(x,121,n)
        else:
            line(x,h,x,20,4)
            end(x,15,n)
    sensor(47,113,12,55,139)
    T(47,104,'f1',3.65)
    line(52,113,84,113,4)
    end(89,113,12)
    # Обмен со станком. Сигналы у границы станка.
    for x,n in zip([230,241,252],[10,11,13]):
        line(x,47,x,19,4)
        end(x,14,n)
        T(x-4.6,29,tags[n-1],3.45)
    for x,n in zip([235,248,261],[21,22,24]):
        line(x,104,x,151,4)
        T(x-5.3,128,tags[n-1],3.6)
        end(x,156,n)
def cylinder(x,label,n,idx):
    T(x-15,200,label,5)
    box(x-16,207,25,12)
    box(x-8,207,1.6,12)
    e=x+(16 if idx==1 else 12)
    poly((x-6.4,211.9),(e,211.9),(e,214.1),(x-6.4,214.1),st=1)
    if idx!=1:
        for s in (-1,1):
            poly((e,213+s*1.1),(e+2.6,213+s*4),(e+7,213+s*4),
                 (e+7,213+s*2),(e+3.4,213+s*2),(e,213),st=1)
    y=236
    for u,z,b in [(-9,4,-12),(-3,2,5)]:
        poly((x+b,219),(x+b,225),(x+u,225),(x+u,y))
        T(x+u+1.9,233,z,2.5)
    box(x-12,y,24,12)
    line(x,y,x,y+12,1)
    for s in (-1,1):
        a=x+6*s
        arrow(a,y+12,a-3*s,y)
        arrow(a+3*s,y,a+4.5*s,y+12)
        u=a-4.5*s
        line(u,y+12,u,y+9.4)
        line(u-1,y+9.4,u+1,y+9.4)
    poly(*[(x-12-i*1.45,y+6+dy) for i,dy in enumerate([0,-3,3,-3,3,-3,0])])
    box(x+12,y+3,6,6)
    line(x+12,y+9,x+18,y+3)
    T(x+15,233,'YA'+str(idx),3.6)
    line(x+15,245,x+15,270,4)
    end(x+15,275,n)
    for j,num in enumerate([5,1,3]):
        u=x-10.5+4.5*j
        T(u+1.75,251,num,2.5)
        line(u,248,u,257)
        if num==1:poly((u,257),(u-1.6,260),(u+1.6,260),(u,257))
        else:poly((u-1.6,257),(u+1.6,257),(u,260),(u-1.6,257))
def drive(x,name,ins,outs):
    T(x-17,200,name,5)
    def ports(nums,top):
        for j,n in enumerate(nums):
            u=x+10*(j-(len(nums)-1)/2)
            line(u,216 if top else 251,u,199 if top else 270,4)
            end(u,194 if top else 275,n)
    ports(ins,True)
    box(x-14,216,28,35)
    circle(x,233.5,7)
    T(x,233.5,'M',4.4)
    for nums,h in [(ins,220.5),(outs,246.5)]:
        for j,n in enumerate(nums):
            T(x+10*(j-(len(nums)-1)/2),h,tags[n-1],3.2)
    ports(outs,False)

def panel():
    box(22,291,268,60)
    line(62,291,62,351,1)
    for y in [309,331]:line(22,y,290,y,1)
    T(42,297,'Приборы',4)
    T(42,303,'по месту',4)
    T(42,317,'Шкаф',4)
    T(42,323,'управления',4)
    T(42,341,'АРМ',4.8)
    line(62,312,290,312)
    line(62,327,290,327)
    line(185.5,312,185.5,327)
    for i,z in enumerate(tags):
        x=66.75+9.5*i
        T(x,286.5,i+1,4)
        line(x,291,x,312,4)
        line(x,312,x,313,2)
        circle(x,317,4,2)
        T(x,317,z,3.55,6.6)
    T(124.25,324.1,'Входы',3.6)
    T(237,324.1,'Выходы',3.6)
    line(176,327,176,335)
    box(133,335,86,12,2)
    T(176,341,'Контроль состояния комплекса',3.65,79)
def draw():
    layout()
    for i,(label,n) in enumerate([('A',14),('D1',19),('D2',20)]):
        cylinder(47+i*45,label,n,i+1)
    drive(186,'B',[3,4,5],[15,16,17])
    drive(226,'C',[6,7],[18])
    drive(266,'F',[],[23])
    panel()
    assert set(ends)==set(range(1,25))

def verify(path,key):
    from json import dumps
    t=[]
    for o in k.items(k.ts):
        p=k.struct(28)
        assert k.pen.ksGetObjParam(o.Reference,p,-1)==4
        assert k.font(p)[-1].fontName=='ГОСТ тип А'
        t.append([o.Str,o.X,420-o.Y,o.Width])
    segs=[(o.X1,420-o.Y1,o.X2,420-o.Y2,o.Style) for o in k.items(k.v.LineSegments)]
    def norm(a):return tuple(round(x,4) for x in a)
    assert Counter(map(norm,segs))==Counter(map(norm,k.expected_lines))
    def row(y):return [z for z,x,w,l in sorted(t,key=lambda p:p[1]) if abs(w-y)<0.2]
    assert row(288.5)==list(map(str,range(1,25))),row(288.5)
    assert row(318.775)==tags,row(318.775)
    path.with_suffix('.json').write_text(dumps(dict(text=t,ends=ends,stamp=k.stampvalues(),segments=len(segs)),ensure_ascii=False),encoding='utf8')
    print('Verified',len(t),'texts,',len(segs),'lines,',k.v.Circles.Count,'circles,',k.stampvalues())
k.readable=True
k.READABLE_REVISIONS['A']=('A19_v6','A24_v1','Функциональная схема')
k.draw_A=draw
k.capture=verify
k.run('A',Path('K1620F3/build',sys.argv[1]).resolve())


