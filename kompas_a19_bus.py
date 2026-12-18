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
src=root/'A19_v2/K1620F3_A.cdw'
i=3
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
 for j in range(ts.Count):
    o=item(ts,j)
    if 280<420-o.Y<316:refs.append(o.Reference)
 print('legend',len(refs))
 assert len(refs)==12
 for j in range(v.Circles.Count):
    o=item(v.Circles,j)
    if abs(420-o.Yc-204)<.01 and o.Radius<.5:refs.append(o.Reference)
 print('with supply dots',len(refs))
 assert len(refs)==14
 for j in range(v.LineSegments.Count):
    o=item(v.LineSegments,j)
    y,w=420-o.Y1,420-o.Y2
    if 203<y<205 and 203<w<205 and 39<o.X1<152:refs.append(o.Reference)
    elif abs(y-198)<.01 and abs(w-204)<.01 and any(abs(o.X1-k)<.01 for k in (48.5,99.5,150.5)):refs.append(o.Reference)
    elif min(y,w)>255.99 and max(y,w)<262.01 and abs(y-w)>.1:refs.append(o.Reference)
 print('removed',len(refs))
 for r in refs:assert pen.ksDeleteObj(r)
 pen.ksLayer(1)
 xs=[73+204*(j+.5)/19 for j in range(19)]
 line(xs[0],260.5,xs[-1],260.5)
 for x in xs:
    line(x,256,x,262)
    circle(x,260.5,.62,2)
    for k in range(-2,3):
        dx=math.sqrt(.62**2-(k*.21)**2)
        line(x-dx,260.5+k*.21,x+dx,260.5+k*.21)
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
print('missing',[(n,tag(n)) for n in range(1,39) if not any(re.search(r'\b'+tag(n)+r'\b',s) for s in labels)])
stamp=item(doc.LayoutSheets,0).Stamp
print([prop(stamp,'Text',n).Str for n in (1,2,6,110,111)])
print('conditions',sum(model.cond(step[2]).replace('↑','') in labels for step in model.steps))

print('circles',Counter(item(v.Circles,j).LayerNumber for j in range(v.Circles.Count)))

assert all(tag(n) in labels and str(n) in labels for n in range(1,39))
assert not any('Входы' in z or 'Выходы' in z for z in labels)
assert sum(abs(item(v.Circles,j).Yc-159.5)<.01 for j in range(v.Circles.Count))==19

