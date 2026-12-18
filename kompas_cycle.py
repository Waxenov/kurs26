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
while (root/f'B_v{i}').exists():i+=1
out=root/f'B_v{i}'
print(out)
out.mkdir(exist_ok=True)
path=out/'K1620F3_B.cdw'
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
 x0=28; left=54; right=276; dx=(right-left)/22
 y0=20; top=29; rh=6.12; bottom=top+46*rh
 box(x0,y0,right-x0,bottom-y0,2)
 for x in [36,47,left]:line(x,y0,x,bottom)
 for x,t in [(32,'№'),(41.5,'Узел'),(50.5,'S0')]:T(x,24.5,t,3.2,9)
 for j in range(22):
    x=left+j*dx
    if j:line(x,y0,x,bottom)
    T(x+dx/2,24.5,j+1,3.7)
    line(x+dx/2,top,x+dx/2,bottom,4)
 r=0
 curves={}
 for unit in model.axes:
    y=top+r*rh
    line(x0,y,right,y,1)
    T(41.5,y+rh/2,unit,3.5)
    for j,(act,*_) in enumerate(model.steps):
        if act.startswith(unit) or (unit=='M' and act in ['X','X0']):
            T(left+(j+.5)*dx,y+rh/2,act,3,8.5)
    r+=1
    for n in model.indices(unit,False)+model.indices(unit,True):
        y=top+r*rh
        line(x0,y,right,y)
        z=tag(n)
        T(32,y+rh/2,n,2.7)
        T(41.5,y+rh/2,z,3.2,9.5)
        vals=[int(z in (s if n<=22 else model.outputs(k))) for k,s in enumerate(model.states)]
        T(50.5,y+rh/2,vals[0],2.8)
        def lev(value):return y+rh-1.08-(rh-2.16)*value
        pts=[(left,lev(vals[0]))]
        for k in range(1,23):
            x=left+(k-1)*dx
            u,w=vals[k-1:k+1]
            if k==2 and z in ('f1','p21'):
                pts.extend([(x+dx*d,lev(e)) for d,e in [(.12,1),(.26,0),(.57,0),(.72,1)]])
            elif u!=w:
                d=.01 if n>22 else (.74 if w else .16)
                if z=='m5' and k==10:d=.24
                if z in ('m1','m2') and k==10:d=.46
                if z=='m3' and k==22:d=.5
                if z=='f3' and k==2:d=.81
                pts.extend([(x+d*dx,lev(u)),(x+(d+.14)*dx,lev(w))])
        pts.append((right,lev(vals[-1])))
        curves[n]=pts
        r+=1
 assert r==46
 line(x0,bottom,right,bottom,1)
 pen.ksLayer(1)
 for pts in curves.values():poly(*pts,st=1)
 T(28,316,'S0  –  исходное состояние.    Верхний уровень  –  1, нижний  –  0.    Ширина такта условная.',3.1,181,False)
 T(276-34,316,'YM3  –  обмен в тактах 10–21',3.1,65)
 for n,z in [(1,'Циклограмма'),(2,'КП-02068999-26-07-00.00.000.ДР'),(6,'1:1'),(111,'Аристов В.В.')]:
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
 return curves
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
print('missing',[(n,tag(n)) for n in range(1,39) if tag(n) not in labels])
stamp=item(doc.LayoutSheets,0).Stamp
print([prop(stamp,'Text',n).Str for n in (1,2,6,110,111)])
print('conditions',sum(model.cond(step[2]).replace('↑','') in labels for step in model.steps))
def key(x,y,u,w):return tuple(round(i,3) for i in [x,y,u,w])
lines=v.LineSegments
actual=set()
for j in range(lines.Count):
 o=item(lines,j)
 if o.LayerNumber==1:actual.add(key(o.X1,420-o.Y1,o.X2,420-o.Y2))
expected={key(*p,*q) for pts in curves.values() for p,q in zip(pts,pts[1:])}
print('segments',len(actual),len(expected),len(expected-actual))
assert actual==expected

