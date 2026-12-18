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
i=1
while (root/f'A19_v{i}').exists():i+=1
out=root/f'A19_v{i}'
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
 for c,field in [(v.LineSegments,'Y1'),(v.DrawingTexts,'Y'),(v.Circles,None)]:
    for j in range(c.Count):
        o=item(c,j)
        if (field and 105<getattr(o,field)<205) or (not field and o.LayerNumber in (1,2)):refs.append(o.Reference)
 for r in refs:assert pen.ksDeleteObj(r)
 print('retained',v.ObjectCount,ts.Count)
 pen.ksLayer(1)

 groups={'B':[3,4,5,25,26,27],'C':[6,7,28,29],'F':[16,17,36],'E,M':[14,15,19,20,21,22,34,35,37,38]}
 cols=[1,2,'B','C',8,9,10,11,12,13,'E,M','F',18,23,24,30,31,32,33]
 assert len(cols)==19 and sorted(i for c in cols for i in groups.get(c,[c]))==list(range(1,39))
 y=227
 box(30,y,247,48)
 line(73,y,73,y+48,1)
 for j in [1,2]:line(30,y+16*j,277,y+16*j,1)
 for j,z in enumerate(['Приборы по месту','Шкаф управления','АРМ']):T(51.5,y+8+16*j,z,4.88,40)
 for j,c in enumerate(cols):
    x=73+204*(j+.5)/19
    T(x,y-5,c,4,9.5)
    line(x,y-2,x,y+3)
    mix=c in groups
    if mix:
        rows=[('ЧПУ' if c=='E,M' else 'ЭП',c),('I/O',c),('I/HS',c)]
    else:
        a,g,_=model.channels[c-1]
        rows=[('BE' if c in [10,13,18] else 'ZE' if c<=22 else 'YA',g),(model.kind(c),a),('I' if c<=22 else 'HS',a)]
    for k,(top,bot) in enumerate(rows):
        Y=y+8+16*k
        circle(x,Y,5)
        line(x-5,Y,x+5,Y)
        T(x,Y-2.22,top,2.5,5.1)
        T(x,Y+2.22,bot,2.5,5.1)
        if k<2:
            if mix or c<=22:arrow(x,Y+5,x,Y+11,mix)
            else:arrow(x,Y+11,x,Y+5)
 for j,(g,ns) in enumerate(groups.items()):
    Y=284+j*8.6
    T(31,Y,g,3.9,14,False)
    for x,head,limit in [(49,'Входы',124),(178,'Выходы',98)]:
        T(x,Y,head+'   '+'    '.join(f'{n} – {tag(n)}' for n in ns if (n<=22)==(x==49)),3.6,limit,False)
 for n,z in [(1,'Функциональная схема'),(2,'КП-02068999-26-07-00.00.000.ДР'),(6,'1:1'),(111,'Аристов В.В.')]:
    prop(stamp,'Text',n).Str=z
 assert stamp.Update
 from win32com.client import VARIANT
 s=pen.GetStamp
 assert s.ksOpenStamp
 try:
    for _ in range(30):
        num=VARIANT(com.VT_BYREF|com.VT_I4,0)
        a=s.ksGetStampColumnText(num)
        if not a:break
        if num.value not in (1,2,6,9,110,111):continue
        for j in range(a.ksGetArrayCount):
            l=struct(29)
            assert a.ksGetArrayItem(j,l)
            b=l.GetTextItemArr
            for k in range(b.ksGetArrayCount):
                q=struct(31)
                assert b.ksGetArrayItem(k,q)
                f=q.GetItemFont
                f.fontName='ГОСТ тип А'
                if num.value==2:f.height=5
                q.SetItemFont(f)
                assert b.ksSetArrayItem(k,q)
            l.SetTextItemArr(b)
            assert a.ksSetArrayItem(j,l)
        assert s.ksSetStampColumnText(num.value,a)
 finally:s.ksCloseStamp
 doc.Save()
 return groups
try:curves=draw()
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
print('missing',[(n,tag(n)) for n in range(1,39) if not any(re.search(r'\b'+tag(n)+r'\b',s) for s in labels)])
stamp=item(doc.LayoutSheets,0).Stamp
print([prop(stamp,'Text',n).Str for n in (1,2,6,110,111)])
print('conditions',sum(model.cond(step[2]).replace('↑','') in labels for step in model.steps))

print('circles',Counter(item(v.Circles,j).LayerNumber for j in range(v.Circles.Count)))
for g,ns in curves.items():
 for n in ns:assert any(f'{n} – {tag(n)}' in s for s in labels)

