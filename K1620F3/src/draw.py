from font_path import font_path
import os,math,ezdxf,html
from PIL import ImageFont
from ezdxf.enums import TextEntityAlignment as TA
from model import *
font=ImageFont.truetype(font_path(),100)
def begin(w=297,h=420):
 global sv,doc,m,H,layer
 H=h
 sv=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}mm" height="{h}mm" viewBox="0 0 {w} {h}"><rect width="100%" height="100%" fill="white"/>']
 doc=ezdxf.new('R2010',setup=True);doc.units=4;m=doc.modelspace()
 doc.styles.add('GOSTLAT',font='arial.ttf');doc.styles.add('GOSTB',font='arialbd.ttf')
 for nm in ['Frame','Object','Signal','Legend','Logic','Grid','Trace']:doc.layers.add(nm,color=7)
 layer='Frame'
def group(name):
 global layer
 layer=name
def attrs(lw):
 return dict(layer=layer,lineweight=min([13,15,18,20,25,30,35,40,50,53,60,70,80],key=lambda t:abs(t-lw*100)))
def L(x,y,X,Y,w=.25,d=False):
 if d:
  n=math.hypot(X-x,Y-y)
  if n<.01:return
  for i in range(math.ceil(n/3.2)):
   f=i*3.2/n;g=min((i*3.2+1.9)/n,1)
   L(x+(X-x)*f,y+(Y-y)*f,x+(X-x)*g,y+(Y-y)*g,w)
  return
 sv.append(f'<path d="M{x} {y}L{X} {Y}" stroke="black" stroke-width="{w}" fill="none"/>')
 m.add_line((x,H-y),(X,H-Y),dxfattribs=attrs(w))
def P(pts,w=.25,d=False):
 for a,b in zip(pts,pts[1:]):L(*a,*b,w,d)
def R(x,y,a,b,w=.35,d=False):
 P([(x,y),(x+a,y),(x+a,y+b),(x,y+b),(x,y)],w,d)
def O(x,y,r,w=.3):
 sv.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="black" stroke-width="{w}"/>')
 m.add_circle((x,H-y),r,dxfattribs=attrs(w))
def T(x,y,txt,s=3.1,align='m',b=False,limit=None):
 txt=str(txt)
 if not txt:return
 if limit:s=min(s,limit*100/font.getlength(txt)/(1.08 if b else 1))
 a={'l':'start','m':'middle','r':'end'}[align]
 sv.append(f'<text x="{x}" y="{y+s*.34}" font-family="Liberation Sans,Arial,sans-serif" text-anchor="{a}" font-size="{s}" font-weight="{700 if b else 400}">{html.escape(txt)}</text>')
 m.add_text(txt,height=.698*s,dxfattribs={'style':'GOSTB' if b else 'GOSTLAT','layer':layer}).set_placement((x,H-y),align={'l':TA.MIDDLE_LEFT,'m':TA.MIDDLE_CENTER,'r':TA.MIDDLE_RIGHT}[align])
def arrow(x,y,X,Y,w=.3,both=False,size=1.6):
 L(x,y,X,Y,w)
 for x0,y0,x1,y1 in [(x,y,X,Y)]+([(X,Y,x,y)] if both else []):
  a=math.atan2(y1-y0,x1-x0)
  for angle in [a+.42,a-.42]:L(x1,y1,x1-size*math.cos(angle),y1-size*math.sin(angle),w)
def arc(x,y,r,a1,a2,w=.32,head=False):
 p=[(x+r*math.cos(math.radians(a)),y+r*math.sin(math.radians(a))) for a in [a1+(a2-a1)*i/40 for i in range(41)]]
 P(p,w)
 if head:arrow(*p[-2],*p[-1],w)
def end(name,dx=True):
 sv.append('</svg>');open(name+'.svg','w',encoding='utf-8').write('\n'.join(sv))
 if dx:
  doc.set_modelspace_vport(height=H*1.08,center=(148.5,H/2))
  doc.header['$MEASUREMENT']=1;doc.saveas(name+'.dxf')
def sheet(no,name,subtitle,notes):
 begin();R(20,5,272,410,.65)
 T(25,13,'К1620Ф3',4.7,'l',True);T(156,13,name.upper(),4.9,'m',True,194);T(287,13,'0'+str(no)+' / 03',3.3,'r',True)
 L(24,19,288,19,.4)
 R(107,360,185,55,.55)
 for x in [124,147,162,174]:L(x,360,x,415,.25)
 for y in range(365,415,5):L(107,y,185,y,.22)
 L(185,360,185,415,.5);L(185,375,292,375,.5);L(250,375,250,415,.4)
 for y in (381,391,398):L(250,y,292,y,.3)
 for x in (264,278):L(x,375,x,391,.25)
 L(271,391,271,398,.25)
 for x,t in zip([115.5,135.5,154.5,168,179.5],['Изм.','Лист','№ докум.','Подп.','Дата']):T(x,382.5,t,2.38)
 for j,t in enumerate(['Разраб.','Пров.','','Н. контр.','Утв.']):T(109,387.5+5*j,t,2.5,'l')
 T(217.5,382,'Роботизированный',3.25);T(217.5,387,'токарный комплекс',3.25)
 for j,v in enumerate(subtitle):T(217.5,396+6*j,v,3.8,'m',True,61)
 for x,t in zip([257,271,285],['Лит.','Масса','Масштаб']):T(x,378,t,2.32)
 T(285,386,'Б/м',2.8);T(260,394.5,'Лист  1',2.65);T(281,394.5,'Листов  1',2.65)
 T(271,403.5,'ОмГТУ',3.4,'m',True);T(271,409,'АТП-242',3.2)
 T(24,364,notes[0],3.05,'l',True,78)
 for k,t in enumerate(notes[1:]):T(24,370+5*k,t,2.84,'l',False,79)
 T(24,411,'Учебный проект    •    Формат А3',2.75,'l')
def formula(y):
 group('Logic')
 L(24,y,288,y,.35);T(25,y+4.4,'ФОРМУЛА ВКЛЮЧЕНИЯ',3.05,'l',True)
 T(288,y+4.4,'Под стрелкой — условие перехода.     ¬ — инверсия,   · — И,   ↑ — новый фронт.',2.87,'r')
 for j in range(2):
  Y=y+11.5+13*j
  for k in range(11):
   t=11*j+k;x=30+22.9*k
   a,o,c,_,_=steps[t]
   T(x,Y,a,3.42,'m',True)
   arrow(x+4,Y,x+18.6,Y,.27,size=1.35)
   T(x+11.4,Y+4,cond(c),2.72,'m',False,22.2)
  T(282,Y,'т. 12' if j==0 else 'R, S0',3.05,'m',True)
def cycle():
 sheet(2,'Циклограмма работы комплекса',['Циклограмма'],['УСЛОВИЯ ЧТЕНИЯ','Ось времени разделена на такты.','Ширина такта не задаёт длительность.','Верхний уровень сигнала — 1, нижний — 0.','В строке узла приведено действие.','Отсутствие команды означает сохранение','достигнутого положения механизма.','X — запрос обмена, X0 — снятие запроса.'])
 group('Legend')
 T(24,24,'Установившийся режим   /   Один обмен за цикл',3.3,'l',True)
 T(288,24,'Исходные уровни указаны в графе «0».  Шаг F совмещён с обработкой.',2.94,'r')
 x=52;dx=236/22;top=36;rh=5.86;bot=top+46*rh
 group('Grid');R(24,28,264,bot-28,.45)
 L(43,28,43,bot);T(33.5,32,'Канал',3,'m',True);T(47.5,32,'0',3,'m',True)
 for j in range(22):
  X=x+j*dx;L(X,28,X,bot,.37 if j in [0,2,9,10,14,17,21] else .15);T(X+dx/2,32,j+1,3.3,'m',True)
 r=0
 for a in axes:
  group('Grid');Y=top+rh*r;L(24,Y,288,Y,.44);T(33.5,Y+rh/2,a,3.4,'m',True)
  T(47.5,Y+rh/2,{'A':'−','B':'1','C':'1','D1':'−','D2':'+','E':'+','F':'•','M':'0'}[a],2.96)
  for t,(act,o,*_) in enumerate(steps,1):
   if (act.startswith(a) or (a=='M' and act in ['X','X0'])):T(x+dx*(t-.5),Y+rh/2,act,3.0,'m',True)
  r+=1
  for k in indices(a,False)+indices(a,True):
   Y=top+rh*r;group('Grid');L(24,Y,288,Y,.13)
   tag=channels[k-1][0];T(25,Y+rh/2,str(k).zfill(2),2.37,'l');T(36,Y+rh/2,tag,2.9,'m',k>22)
   vals=[int(tag in (s if k<=22 else outputs(i))) for i,s in enumerate(states)]
   T(47.5,Y+rh/2,vals[0],2.8)
   group('Trace')
   def lev(v):return Y+rh-(rh-2)*v-1
   last=(x,lev(vals[0]));pts=[last]
   for t in range(1,23):
    X=x+(t-1)*dx;u,v=vals[t-1:t+1]
    if t==2 and tag in ['f1','p21']:
     pts.extend([(X+dx*.15,lev(1)),(X+dx*.23,lev(0)),(X+dx*.7,lev(0)),(X+dx*.84,lev(1))])
    elif u!=v:
     pos=(.05 if k>22 else (.82 if v else .14))
     if k<=22 and tag=='m5' and t==10:pos=.35
     if k<=22 and tag in ['m1','m2'] and t==10:pos=.58
     if tag=='f3' and t==3:pos=.18
     if tag=='m3' and t==22:pos=.55
     pts.extend([(X+dx*pos,lev(u)),(X+dx*(pos+.09),lev(v))])
    pts.append((X+dx,lev(v)))
   P(pts,.47 if k>22 else .34);r+=1
 assert r==46
 T(24,bot+4.7,'Графики отражают один допустимый обмен. Сигнал m2 может появиться раньше такта 10. Условие перехода проверяется по факту.',2.98,'l',False,264)
 T(24,bot+9.3,'Команда действует до подтверждения. YM3 удерживается в тактах 10–21. Импульс f3 относится к новому шагу накопителя.',2.98,'l')
 formula(321);end('B_cycle')
if __name__=='__main__':cycle()
