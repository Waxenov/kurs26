from font_path import font_path
from model import *
import math,html
from PIL import ImageFont
s=['<svg xmlns="http://www.w3.org/2000/svg" width="297mm" height="420mm" viewBox="0 0 297 420"><rect width="297" height="420" fill="white"/><g stroke="#000" fill="none" stroke-linecap="round" stroke-linejoin="round">']
ft=ImageFont.truetype(font_path(True),100)
def t(x,y,z,h=4,a='middle',w=.76,rot=0,mw=0):
 z=str(z)
 if mw:w=min(w,mw*100/(h*ft.getlength(z)))
 s.append(f'<text transform="translate({x} {y}) rotate({rot}) scale({w} 1)" y="{h*.35}" font-family="Liberation Sans" font-style="italic" font-size="{h}" fill="black" stroke="none" text-anchor="{a}">{html.escape(z)}</text>')
def ln(x,y,X,Y,b=.28,d=False):
 p([(x,y),(X,Y)],b,d)
def p(k,b=.28,d=False,fill='none'):
 attr=' stroke-dasharray="3.3,1.8"' if d==True else ' stroke-dasharray="7,1.4,.7,1.4"' if d==2 else ''
 s.append('<polyline points="'+' '.join(f'{x},{y}' for x,y in k)+f'" stroke-width="{b}" fill="{fill}"{attr}/>')
def box(x,y,w,h,b=.37,fill='none'):
 s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" stroke-width="{b}" fill="{fill}"/>')
def cir(x,y,r,b=.32,fill='white'):
 s.append(f'<circle cx="{x}" cy="{y}" r="{r}" stroke-width="{b}" fill="{fill}"/>')
def arr(x,y,X,Y,b=.33,double=False):
 ln(x,y,X,Y,b)
 for i in range(1+double):
  u=math.atan2(Y-y,X-x);k=min(2.7,math.hypot(X-x,Y-y)/2.3)
  p([(X,Y),(X-k*math.cos(u-.27),Y-k*math.sin(u-.27)),(X-.73*k*math.cos(u),Y-.73*k*math.sin(u)),(X-k*math.cos(u+.27),Y-k*math.sin(u+.27)),(X,Y)],.14,False,'black')
  x,y,X,Y=X,Y,x,y
def arc(x,y,r,a,b,l=.3,ar=0,d=False):
 v=[(x+r*math.cos(math.radians(a+(b-a)*i/70)),y+r*math.sin(math.radians(a+(b-a)*i/70)))for i in range(71)]
 p(v,l,d)
 if ar:arr(*v[-7],*v[-1],l)
def inst(x,y,k,z,r=5.1):
 cir(x,y,r,.35)
 ln(x-r,y,x+r,y,.22)
 t(x,y-.47*r,k,.745*r,mw=1.58*r)
 t(x,y+.46*r,z,.738*r,mw=1.56*r)
def port(x,y,n):
 t(x,y,n,4.87)
def col(x,y,n,top=23,k='ZE'):
 port(x,top,n);ln(x,top+3.4,x,y-5.2,.23,True)
 inst(x,y,k,channels[n-1][0])
def leader(x,y,X,Y,z,dx=7):
 p([(x,y),(X,Y),(X+dx,Y)],.25);cir(x,y,.55,.13,'black')
 t(X+dx/2,Y-2.8,z,4.34)
# Frame and main lettering
box(20,5,272,410,.62);box(278,5,14,70,.46)
for y,he,parts in [(165,120,[(60,'Перв. примен.'),(60,'Справ. №')]),(295,120,[(35,'Подп. и дата'),(25,'Инв. № дубл.'),(25,'Взам. инв. №'),(20,'Подп. и дата'),(15,'Инв. № подл.')])]:
 box(8,y,12,he,.4);ln(12.8,y,12.8,y+he,.29)
 for h,k in parts:
  t(10.3,y+h/2,k,3.15,rot=-90,mw=h-1.6);y+=h;ln(8,y,20,y,.28)
box(107,360,185,55,.6)
for x in [114,124,147,162,172]:ln(x,360,x,385,.28)
for x in [124,147,162,172]:ln(x,385,x,415,.28)
for y in range(365,415,5):ln(107,y,172,y,.23)
ln(172,360,172,415,.52);ln(172,375,292,375,.5)
ln(242,375,242,415,.5);ln(172,400,242,400,.35)
for y in (380,395,400):ln(242,y,292,y,.33)
for x in [257,274]:ln(x,375,x,395,.32)
for x in [247,252]:ln(x,380,x,395,.25)
ln(265,395,265,400)
for x,v in [(110.5,'Изм.'),(119,'Лист'),(135.5,'№ докум.'),(154.5,'Подп.'),(167,'Дата')]:t(x,382.5,v,3.3)
for j,v in enumerate(['Разраб.','Пров.','Т. контр.','','Н. контр.','Утв.']):t(108,387.5+5*j,v,3.28,'start')
for x,v in [(249.5,'Лит.'),(265.5,'Масса'),(283,'Масштаб')]:t(x,377.5,v,3.55)
t(207,387.5,'Функциональная схема',7.45,mw=64)
t(207,407.5,'Комплекс К1620Ф3',5.45)
t(253.5,397.5,'Лист   1',3.3);t(278.5,397.5,'Листов   1',3.3)
t(267,407.5,'ОмГТУ  АТП-242',6.15,mw=46);t(283,387.5,'Б/м',4.4)
t(258,417.3,'Формат   А3',3.36);t(188,417.3,'Копировал',3.3)
# Field sensor leads
for x,y,n in [(40,85,16),(55,85,17),(72,85,18)]:
 col(x,y,n,k='BE' if n==18 else 'ЭП')
p([(40,90),(40,116),(47,116),(47,123)],.22,True)
p([(55,90),(55,108),(61,108),(61,139)],.22,True)
p([(72,90),(72,102),(101.5,102),(101.5,137.2)],.22,True)
# Accumulator
for r in [16,7]:
 arc(47,140,r,90,270,.52);arc(90,140,r,-90,90,.52);ln(47,140-r,90,140-r,.52);ln(47,140+r,90,140+r,.52)
for x in [47+8.6*j for j in range(6)]:
 ln(x,124,x,133);ln(x,147,x,156)
for x in [51.3+8.6*j for j in range(5)]:
 for y in [128.5,151.5]:cir(x,y,2.4,.32)
for xx,base in [(47,90),(90,-90)]:
 for j in range(1,5):
  ang=math.radians(base+36*j)
  ln(xx+7*math.cos(ang),140+7*math.sin(ang),xx+16*math.cos(ang),140+16*math.sin(ang))
arr(54,119,78,119);ln(27,140,183,140,.18,2)
cir(101.5,140,2.8,.47)
cir(61,140,5.25,.43);t(61,140,'M',5)
t(70,136.8,'F',4.2)
p([(61,145.3),(61,161),(49,161)],.22,True);t(45,161,'36',4.55);t(66,161,'YF',3.75)
leader(36,151,31,163,1,-5);leader(103,143,109,155,2)
# Machine plan 
box(110,48,118,37,.55);box(112,50,114,33,.25)
box(116,56,19,21,.58);box(135,57,6,19,.58)
box(141,57.5,6,4,.5);box(141,71.5,6,4,.5)
box(141,61.5,17,10,.5)
for u in [143,146,149,152,155,158]:
 ln(u,61.5,max(141,u-7),min(71.5,61.5+(u-141)*1.42857),.18)
box(200,54,21,25,.5);box(203,58,14,17,.34)
p([(200,63),(197,63),(194,66.5),(200,66.5)],.49)
box(180,61.5,10,10,.5)
for j in range(1,6):
 v=j*3;ln(180+min(v,10),61.5+max(0,v-10),180+max(0,v-10),61.5+min(v,10),.19)
for x in [206,214]:
 for y in [61,72]:cir(x,y,1,.25)
ln(107,66.5,230,66.5,.18,2);t(125,61,'M',4.9);t(124.7,72,'6',4.7);t(131,52.8,'E',4.3)
leader(218,85,224,91,4)
# Channels from chuck, head and grippers
for x,n,k in [(113,14,'ЧПУ'),(125,15,'ЧПУ'),(138,11,'ZE'),(150,12,'ZE'),(162,13,'BE'),(176,8,'ZE'),(188,9,'ZE'),(200,10,'BE'),(212,6,'ЭП'),(224,7,'ЭП')]:
 col(x,36,n,k=k)
for x,X,Y in [(113,135,58),(125,138,58),(138,154,61),(150,156,61),(162,158,61.5),(176,181,61),(188,184,61),(200,188,61.5),(212,172,62),(224,173,64)]:
 y={113:46,125:43.2,138:49,150:46,162:43.2,176:44,188:44.7,200:47,212:49,224:53.3}[x]
 p([(x,41.1),(x,y),(X,y),(X,Y)],.205,True)
 cir(X,Y,.43,.13,'black')
# arm
box(166,70,6,31,.53,'white');box(162,99,14,34,.55,'white');box(163.8,101,10.4,4,.32)
ln(169,81,169,130,.18,2)
for a in [1,-1]:
 for b in [1,-1]:
  p([(169+5*a,66.5+b*2.7),(169+8*a,66.5+b*2.7),(169+8*a,66.5+b*5.36),(169+15*a,66.5+b*5.36)],.8)
box(163.5,62,11,9,.48,'white');cir(169,66.5,3.8,.42);t(169,66.5,'C',4.2)
t(155,76.8,'D2',4.2);t(183,76.8,'D1',4.2)
arc(169,66.5,12,209,331,.37,1);t(164.8,51.9,'180°',3.65)
leader(172,71,180,92,5)
# sensors for A, angular feedback
for x,y,n,Y in [(85,112,1,125),(98,94,2,106)]:
 col(x,y,n);X=112 if n==1 else 109; p([(x+5.1,y),(X,y),(X,Y),(162,Y)],.215,True)
 cir(162,Y,.92,.35)
t(157,122,'a1',3.9);t(157,103,'a2',3.9)
t(179,104,'A',4.95)
arr(190,105,190,122,.35,True)
arc(169,140,27,191,240,.41,1);arc(169,140,49,-86,-63,.35,1)
ln(175,128.3,198.8,81.7,.2,2)
t(126,136,'B1',4.4);t(156,91,'B2',4.4);t(207,94,'B3',4.4)
cir(169,140,12.5,.54);cir(169,140,9.1,.3);t(169,140,'B',5.8)
leader(176,150,182,157,3)
for j in range(3):
 x=198+j*13
 inst(x,123,'ЭП','b'+str(j+1));t(x,111,j+3,4.6);ln(x,114,x,117.9,.23,True)
 p([(x,128.1),(x,130+2.6*j),(169+math.sqrt(12.5**2-(10-2.6*j)**2),130+2.6*j)],.235,True)
 p([(x,142),(x,137.9+j*2.7),(181.5,137.9+j*2.7)],.20,True)
 t(x,155,25+j,4.6);ln(x,151.8,x,148.4,.24,True)
 t(x,145.9,'YB'+str(j+1),3.7)
# Lathe handshake
for j in range(4):
 x=236+11.5*j
 col(x,36,19+j,k='ЧПУ');ln(x,41.1,x,55,.23,True)
box(234,55,43,23,.4);t(255.5,62,'ЧПУ',5.2);t(255.5,71,'К1620Ф3',5.25)
arr(228,67,234,67,.33,True)
for j,n in enumerate([34,35,37,38]):
 x=237+12.1*j
 ln(x,78,x,89,.23,True);t(x,92,channels[n-1][0],3.7);t(x,98,n,4.5)
# head target commands
for x,n in [(246,28),(266,29)]:
 t(x,111,n,4.55);ln(x,114,x,119,.23,True);t(x,122,channels[n-1][0],4.1)
 ln(x,125,x,130,.25)
box(240,130,32,12,.37);t(256,136,'Привод C',4.27)
ln(256,142,256,146,.35);cir(256,152,6,.45);t(256,152,'M',4.7)
# actuators
def actuator(x,g):
 y=172
 t(x-19,y+3,g,5.1)
 box(x-12,y,24,8,.45);box(x-5,y,1.25,8,.34,'black')
 box(x-3.75,y+3,21,2,.4)
 p([(x-9,y+8),(x-9,y+12),(x-7,y+12),(x-7,y+17)],.38)
 p([(x+9,y+8),(x+9,y+14),(x-2,y+14),(x-2,y+17)],.38)
 yy=y+17;box(x-9,yy,18,9,.4);ln(x,yy,x,yy+9,.34)
 for u,v in [(x-9,x-3),(x+9,x+3)]:
  if u<x:
   arr(x-4.5,yy+9,x-7,yy,.29);arr(x-2,yy,x-2,yy+9,.29)
   ln(x-7,yy+9,x-7,yy+7);ln(x-8,yy+7,x-6,yy+7)
  else:
   arr(x+4.5,yy+9,x+7,yy,.29);arr(x+2,yy,x+2,yy+9,.29)
   ln(x+7,yy+9,x+7,yy+7);ln(x+6,yy+7,x+8,yy+7)
 for xx in [x-7,x-2]:
  ln(xx,yy+9,xx,yy+10.9);p([(xx-1.25,yy+10.9),(xx+1.25,yy+10.9),(xx,yy+13),(xx-1.25,yy+10.9)])
 ln(x-4.5,yy+9,x-4.5,yy+15,.36)
 for j,n in enumerate(indices(g,False)):
  xx=x-14+23*j;box(xx,yy+2,5,5,.37);ln(xx,yy+7,xx+5,yy+2)
  u=x-17+34*j;ln(xx+(5 if j else 0),yy+4.5,u,yy+4.5,.3)
  t(u,yy+1,channels[n-1][0],4.1)
  ln(u,yy+4.5,u,yy+14,.23,True);port(u,yy+17,n)
for x,g in [(53,'A'),(104,'D1'),(155,'D2')]:actuator(x,g)
arr(40,204,47,204,.36);ln(47,204,150.5,204,.36)
for xx in [48.5,99.5]:cir(xx,204,.4,.25,'black')
for j,v in enumerate(['A   –  выдвижение руки','B   –  поворот колонны','C   –  поворот головки на 180°','D1 –  захват заготовки','D2 –  захват готовой детали','E   –  патрон станка','F   –  цепной накопитель','M  –  обработка на станке']):t(198,166+6.05*j,v,4.82,'start',.78)
# instrumentation rows
def band(y,n1,n2):
 x0=30;x=73;dx=204/(n2-n1+1);r=min(4.44,dx/2-.23)
 box(x0,y,247,36,.48);ln(x,y,x,y+36,.41)
 for j in [1,2]:ln(x0,y+12*j,277,y+12*j,.4)
 for j,v in enumerate(['Приборы по месту','Шкаф управления','АРМ']):t(51.5,y+6+j*12,v,4.88,mw=40)
 for i in range(n1,n2+1):
  a,g,d=channels[i-1];X=x+dx*(i-n1+.5)
  t(X,y-4.6,i,4.43)
  ln(X,y-2.15,X,y+6-r,.2,True)
  upper='ЧПУ' if kind(i)=='ЧПУ' else 'ЭП' if kind(i) in ['Сеть','Привод F'] else 'BE' if i in (10,13,18) else 'ZE' if i<=22 else 'YA'
  for j,(k,v) in enumerate([(upper,g),(kind(i) if kind(i) in ['DI','DO'] else 'IN' if i<=22 else 'OUT',a),('I' if i<=22 else 'HS',a)]):
   Y=y+6+12*j
   inst(X,Y,k,v,r)
   if j<2:
    if i<=22:arr(X,Y+r,X,Y+12-r,.2)
    else:arr(X,Y+12-r,X,Y+r,.2)
band(225,1,22);band(273,23,38)
# two-line state sequence
for j in [0,1]:
 y=328+13*j
 for k in range(11):
  x=37+21.25*k;a,_,c,_,_=steps[11*j+k]
  t(x,y,a,4.35,w=.78);arr(x+4.4,y,x+16.9,y,.28)
  t(x+10.6,y-4,cond(c),3.42,w=.75,mw=19.8)
 t(271.5,y,'т. 12' if j==0 else 'R · S0',4.18)
t(31,362,'Положения колонны',4.32,'start')
for j,v in enumerate(['B1   –  у накопителя','B2   –  у патрона','B3   –  отвод от патрона']):t(31,370+6.3*j,v,3.95,'start')
for j,v in enumerate(['X    –  запрос обмена с ЧПУ','X0  –  снятие запроса','R    –  разрешение повтора','S0  –  исходное состояние']):t(31,391+5.7*j,v,3.9,'start')
s.append('</g></svg>')
open('K1620F3_A.svg','w',encoding='utf-8').write(''.join(s))
