import pythoncom as com
from win32com.client.dynamic import Dispatch
from pathlib import Path
import win32process, win32api

def active(clsid):
    return Dispatch(com.GetActiveObject(clsid).QueryInterface(com.IID_IDispatch))

k5 = active('{6B0B5194-4ACD-4095-9BC1-11179FBBB05A}')
app = active('{8C3719B5-0DF2-4C12-9CA8-3AF4827A3BBB}')

def item(collection, idx):
    obj = collection._oleobj_
    return Dispatch(obj.Invoke(obj.GetIDsOfNames('Item'), 0, 2, True, idx))

pid = win32process.GetWindowThreadProcessId(app.MainWindowHandle)[1]
proc = win32api.OpenProcess(0x410, False, pid)
try:
    exe = Path(win32process.GetModuleFileNameEx(proc, 0))
finally:
    proc.Close()
print(exe, pid)
if exe != Path(r'D:\EXE\K24\Bin\KOMPAS.exe') or k5.ksGetHWindow != app.MainWindowHandle:
    raise RuntimeError("Expected KOMPAS v24 on both interfaces")
def prop(obj,name,*args):
    raw=obj._oleobj_
    return Dispatch(raw.Invoke(raw.GetIDsOfNames(name),0,2,True,*args))
conv=prop(app,'Converter',str(exe.parent/'Pdf2d.dll'))

import shutil
root=Path('K1620F3/drawings/kompas').resolve()
src=root/'v5/K1620F3_A.cdw'
i=6
while (root/f'v{i}').exists():i+=1
out=root/f'v{i}'
print(out)
out.mkdir(exist_ok=True)
path=out/'K1620F3_A.cdw'
shutil.copyfile(src,path)
doc=app.Documents.Open(str(path),True,False)
pen=k5.ActiveDocument2D
ts=doc.ViewsAndLayersManager.Views.ActiveView.DrawingTexts
stamp=item(doc.LayoutSheets,0).Stamp
def struct(n):
    v=k5.GetParamStruct(n)
    v.Init
    return v
def font(p):
 a=p.GetTextLineArr
 l=struct(29)
 assert a.ksGetArrayItem(0,l)
 b=l.GetTextItemArr
 q=struct(31)
 assert b.ksGetArrayItem(0,q)
 return a,l,b,q,q.GetItemFont
def apply(t):
 p=struct(28)
 assert pen.ksGetObjParam(t.Reference,p,-1)==4
 a,l,b,q,f=font(p)
 f.fontName='ГОСТ тип А'
 q.SetItemFont(f)
 assert b.ksSetArrayItem(0,q)
 l.SetTextItemArr(b)
 assert a.ksSetArrayItem(0,l)
 p.SetTextLineArr(a)
 assert pen.ksSetObjParam(t.Reference,p,-1)
def check(t):
 p=struct(28)
 assert pen.ksGetObjParam(t.Reference,p,-1)==4
 return font(p)[-1].fontName

import math,sys,re,xml.etree.ElementTree as ET
sys.path.insert(0,str(root.parent.parent/'src'))
sys.dont_write_bytecode=True
import model
v=doc.ViewsAndLayersManager.Views.ActiveView
def line(x,y,u,w,st=2):
 if math.hypot(u-x,w-y)>.001:assert pen.ksLineSeg(x,420-y,u,420-w,st)
def poly(*pts,st=2):
 for a,b in zip(pts,pts[1:]):line(*a,*b,st)
def box(x,y,w,h,st=1):
 poly((x,y),(x+w,y),(x+w,y+h),(x,y+h),(x,y),st=st)
def circle(x,y,r,st=1):
 assert pen.ksCircle(x,420-y,r,st)
def T(x,y,z,h=3.5,limit=0,center=True):
 z=str(z)
 assert pen.ksText(x,420-y-h/2,0,h,.98,0,z)
 t=item(ts,ts.Count-1)
 apply(t)
 if limit and t.Width>limit:
    p=struct(28)
    pen.ksGetObjParam(t.Reference,p,-1)
    a,l,b,q,f=font(p)
    f.ksu=f.ksu*limit/t.Width
    q.SetItemFont(f)
    b.ksSetArrayItem(0,q)
    l.SetTextItemArr(b)
    a.ksSetArrayItem(0,l)
    p.SetTextLineArr(a)
    assert pen.ksSetObjParam(t.Reference,p,-1)
 if center:
    t.X=x-t.Width/2
    assert t.Update
def sensor(x,y,pos,num):
 circle(x,y,5)
 T(x,y-1.95,'ZS',2.45)
 T(x,y+1.95,str(pos)+'А',2.45,6.6)
 line(x,y-5,x,y-10)
 T(x,y-13,num,3.2)
def arrow(x,y,u,w,both=False):
 line(x,y,u,w)
 for i in range(1+both):
    a=math.atan2(w-y,u-x)
    for d in [-.32,.32]:line(u,w,u-2.2*math.cos(a+d),w-2.2*math.sin(a+d))
    x,y,u,w=u,w,x,y
def tag(n):return model.channels[n-1][0]
def draw():
 assert prop(stamp,'Text',110).Str=='Жамилев Э.Р.'
 refs=[]
 for c,field in [(v.LineSegments,'Y1'),(v.DrawingTexts,'Y'),(v.Circles,None),(v.Arcs,None)]:
    for j in range(c.Count):
        o=item(c,j)
        if not field or getattr(o,field)>105:refs.append(o.Reference)
 for r in refs:assert pen.ksDeleteObj(r)
 print('retained',v.ObjectCount,ts.Count)
 pen.ksLayer(0)
 svg=root.parent/'latest/K1620F3_A.svg'
 for i,e in enumerate(ET.parse(svg).getroot().find('{*}g')):
    if not (95<=i<=139 or 143<=i<=181 or 262<=i<=281 or 297<=i<=319 or 381<=i<=386 or 412<=i<=535):continue
    a=e.attrib
    kind=e.tag.split('}')[-1]
    b=float(a.get('stroke-width',0))
    st=3 if a.get('stroke-dasharray','').startswith('7') else 1 if b>=.4 else 2
    if kind=='text':
        x,y,_,_,_=map(float,re.findall(r'-?\d+(?:\.\d+)?',a['transform']))
        z=e.text
        if i==138:z='M3'
        if i==274:y=79.5
        if i==181:x+=2
        if i in (442,448,479,485,516,522):y=209
        if i in (412,449,486):z=['Ц1','Ц2','Ц3'][(i-412)//37]
        if z in ['Y1','Y2','Y3','Y4','Y5','Y6']:z='YA'+z[-1]
        T(x,y,z,float(a['font-size'])*.71,85 if i>=528 else 0,i<528)
    elif kind=='circle':
        x,y,r=[float(a[k]) for k in ('cx','cy','r')]
        circle(x,y,r,1 if b>=.35 else 2)
    elif kind=='rect':
        x,y,w,h=[float(a[k]) for k in ('x','y','width','height')]
        box(x,y,w,h,st)
        if a['fill']=='black':line(x+w/2,y,x+w/2,y+h,1)
    else:
        pts=[tuple(map(float,p.split(','))) for p in a['points'].split()]
        if len(pts)==71:assert pen.ksArcBy3Points(*(k for x,y in pts[::35] for k in (x,420-y)),st)
        elif i==135:
            for u,w in [(27,55.75),(66.25,98.7),(104.3,156.5),(181.5,183)]:line(u,140,w,140,3)
        elif i==175:
            line(107,66.5,163.5,66.5,3)
            line(174.5,66.5,230,66.5,3)
        else:
            if i in (441,447,478,484,515,521):pts[-1]=(pts[-1][0],205.5)
            poly(*pts,st=st)
 # Местные приборы
 for x,u,pos,n,y in [(119,151,6,11,45),(135,155,7,12,41),(151,158,8,13,37),(188,181,3,8,37),(204,185,4,9,41),(220,189,5,10,45)]:
    sensor(x,27,pos,n)
    poly((x,32),(x,y),(u,y),(u,61.4))
    circle(u,61.4,.42,2)
 for x,y,pos,n,X,Y in [(115,121,1,1,162,121),(126,106,2,2,162,106)]:
    sensor(x,y,pos,n)
    poly((x+5,y),(X if pos==2 else 135,y),(X if pos==2 else 135,125 if pos==1 else y),(162,125 if pos==1 else 106))
 sensor(44,100,9,16)
 line(44,105,44,124)
 sensor(99,100,10,18)
 poly((99,105),(99,113),(101.5,113),(101.5,137.2))
 box(35,51,59,23)
 T(64.5,57,'Привод накопителя F',3.6,55)
 T(64.5,67,'16, 17  /  36',3.3)
 poly((44,87-3),(44,74))
 poly((61,74),(61,134.75))
 T(65,110,'Привод цепи',3,0,False)
 for j,z in enumerate(['1   Накопитель','2   Гнездо обмена','3   Робот','4   Станок','5   Головка','6   Шпиндель']):
    T(30+43*(j//3),18+8*(j%3),z,3.35,40,False)
 line(30,40,101,40)
 for x,z in [(53,'A'),(104,'D1'),(155,'D2')]:
    T(x,167.5,z,3.4)
 T(71,81,'Шаг цепи',3,0,False)
 T(255,47,'14, 15, 19–22',3.3)
 arrow(255,54.8,255,50)
 T(255,89,'34, 35, 37, 38',3.3)
 arrow(255,85,255,78)
 for y,m,u,nums in [(113,2,'C','6, 7  /  28, 29'),(140,1,'B','3–5  /  25–27')]:
    circle(213,y,6)
    T(213,y,'M'+str(m),3.7)
    box(229,y-10,48,20)
    T(253,y-5.3,'Сервопривод '+u,3.3,45)
    T(253,y+4.8,nums,3.1)
    arrow(229,y-2,218.65,y-2)
    arrow(218.65,y+2,229,y+2)
    T(215,y+10,'Энкодер '+u,2.8)
 line(181.5,140,207,140,3)
 poly((207,113),(200,113),(200,97),(203,81),(174.5,73),(174.5,70),st=3)
 for i,x in enumerate((53,104,155)):
    T(x+15.5,183.8,'Р'+str(i+1),3.2)
 # Связи с ПЛК
 pen.ksLayer(1)
 left=29
 right=281
 box(left,220,right-left,89)
 line(65,220,65,309,1)
 for y in [231,265,292]:line(left,y,right,y,1)
 T(47,225.5,'Узел',3.5)
 T(47,243,'Каналы',3.5)
 T(47,250,'связи',3.5)
 T(47,275,'Шкаф',3.5)
 T(47,282,'управления',3.5,32)
 T(47,300,'АРМ',4)
 edges=[65,110,146,177,204,231,281]
 groups=[('Датчики',[1,2,8,9,10,11,12,13,18],[]),('Электромагниты',[],[23,24,30,31,32,33]),('Привод B',[3,4,5],[25,26,27]),('Привод C',[6,7],[28,29]),('Привод F',[16,17],[36]),('ЧПУ станка',[14,15,19,20,21,22],[34,35,37,38])]
 for j,(title,ins,outs) in enumerate(groups):
    a,b=edges[j:j+2]
    x=(a+b)/2
    if j:line(a,220,a,265)
    T(x,225.5,title,3.4,b-a-3)
    if j in (0,1,5):
        ns=ins+outs
        for k,n in enumerate(ns):
            xx=a+(b-a)*(.25+.5*(k//5)) if j!=1 else a+(b-a)*(.25+.5*(k//3))
            yy=235+6.5*(k%5) if j!=1 else 239+9*(k%3)
            T(xx,yy,str(n)+'  '+tag(n),3,(b-a)/2-2)
    else:
        for k,n in enumerate(ins+outs):
            T(x,248+(k-(len(ins+outs)-1)/2)*5.35,str(n)+'  '+tag(n),3,b-a-3)
    if j==0:arrow(x,265,x,274)
    elif j==1:arrow(x,274,x,265)
    else:arrow(x,265,x,274,True)
 box(69,274,208,13)
 line(110,274,110,287)
 line(146,274,146,287)
 T(89.5,280.5,'DI   /   9 входов',3.4,36)
 T(128,280.5,'DO   /   6 выходов',3.5,33)
 T(211.5,280.5,'ПЛК комплекса     ·     Обмен с приводами и ЧПУ',3.6,124)
 arrow(173,287,173,297,True)
 T(173,302,'Панель оператора     ·     Состояние механизмов, номер такта, диагностика',3.6,205)
 T(30,315,'1–22   Входы ПЛК                         23–38   Команды ПЛК                         ZS   Контроль положения',3.1,248,False)
 print('drawn',v.ObjectCount,ts.Count)
 doc.Save()
try:draw()
finally:doc.Close(0)
pdf=path.with_suffix('.pdf')
print('export',conv.Convert(str(path),str(pdf),0,False))
doc=app.Documents.Open(str(path),True,False)
pen=k5.ActiveDocument2D
v=doc.ViewsAndLayersManager.Views.ActiveView
ts=v.DrawingTexts
from collections import Counter
objs=[item(ts,j) for j in range(ts.Count)]
labels=[o.Str for o in objs]
print(Counter(check(o) for o in objs))
print('missing',[(n,tag(n)) for n in range(1,39) if str(n)+'  '+tag(n) not in labels])
print('stamp',prop(item(doc.LayoutSheets,0).Stamp,'Text',110).Str,'raster',v.Rasters.Count,'layers',v.Layers.Count)
print('conditions',sum(model.cond(step[2]).replace('↑','') in labels for step in model.steps))

