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
while (root/f'C_v{i}').exists():i+=1
out=root/f'C_v{i}'
print(out)
out.mkdir(exist_ok=True)
path=out/'K1620F3_C.cdw'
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
def pill(x,y,z,w=44):
 r=4.5
 for d in (-1,1):
    a=x+d*(w/2-r)
    assert pen.ksArcBy3Points(a,420-y+r,a+d*r,420-y,a,420-y-r,1)
    line(x-w/2+r,y+d*r,x+w/2-r,y+d*r,1)
 T(x,y,z,3.8,w-5)
def con(x,y,n):
 circle(x,y,4)
 T(x,y,n,3.5)
def io(x,y):
 poly((x-19,y),(x+23,y),(x+19,y+12),(x-23,y+12),(x-19,y),st=1)
def test(x,y,z,front=False):
 poly((x-23,y),(x,y-8),(x+23,y),(x,y+8),(x-23,y),st=1)
 T(x+1.6*front,y,z,3.5,21 if front else 22)
 if front:
    a=item(ts,ts.Count-1).X-1.6
    arrow(a,y+1.9,a,y-1.9)
def draw():
 assert prop(stamp,'Text',110).Str=='Жамилев Э.Р.'
 refs=[]
 for c,field in [(v.LineSegments,'Y1'),(v.DrawingTexts,'Y'),(v.Circles,None),(v.Arcs,None)]:
    for j in range(c.Count):
        o=item(c,j)
        refs.append(o.Reference)
 for r in refs:assert pen.ksDeleteObj(r)
 print('retained',v.ObjectCount,ts.Count)
 pen.ksLayer(0)

 import ast
 desc=ast.literal_eval((root.parent.parent/'src/logic.py').read_text(encoding='utf8').splitlines()[1].split('=',1)[1])
 x=64
 pill(x,14,'НАЧАЛО')
 line(x,18.5,x,29)
 con(87,24,4)
 arrow(83,24,x,24)
 test(x,37,'S0 = 1')
 poly((41,37),(36,37),(36,43))
 pill(32+4,48,'СТОП',18)
 line(36,43,36,43.5)
 T(37,33.5,'нет',2.8)
 T(69,49,'да',2.8)
 line(x,45,x,57)
 checks=[]
 for j,(first,last) in enumerate([(1,6),(7,12),(13,18),(19,22)]):
    x=64+63*j
    start=57 if not j else 24
    if j:
        con(x,15,j)
        line(x,19,x,start)
    for t in range(first,last+1):
        y=start+53.5*(t-first)
        act,o,c,*_=model.steps[t-1]
        io(x,y)
        title=f'{t}.  {act}   '+desc[t-1]
        cmd=model.active(t)
        if t!=22:cmd='   '.join(s+' = 1' for s in sorted(model.outputs(t)))
        T(x+1,y+3.35,title,3.0,37)
        T(x-1,y+8.35,cmd,3.0,36)
        line(x,y+12,x,y+18)
        io(x,y+18)
        poll=', '.join(s.lstrip('!^') for s in c.split())
        T(x,y+24,poll,3.8,36)
        line(x,y+30,x,y+34)
        z=model.cond(c).replace('↑','')
        test(x,y+42,z,t==2)
        poly((x-23,y+42),(x-30,y+42),(x-30,y+15))
        arrow(x-30,y+15,x,y+15)
        T(x-26,y+33,'нет',2.8,7)
        T(x+17,y+48.7,'да',2.8)
        if t<last:line(x,y+50,x,y+53.5)
        checks.append((x,y,title,cmd,poll,z))
    if j<3:
        line(x,y+50,x,y+58)
        con(x,y+62,j+1)
 line(x,234.5,x,242)
 test(x,250,'R = 1')
 line(x+23,250,x+29,250)
 con(x+33,250,4)
 T(x+25,246,'да',2.8)
 T(x+6,254+7,'нет',2.8)
 line(x,258,x,266)
 pill(x,270.5,'КОНЕЦ')
 for i,s in enumerate(['S0  –  исходное состояние','R  –  разрешение повтора','¬  –  отрицание','·  –  логическое И']):
    T(227,289+i*8,s,3.5,57,False)
 arrow(228,323,228,319)
 T(231,321,'–  положительный фронт',3.5,51,False)
 T(227,332,'Остальные выходы равны 0.',3.1,57,False)
 for n,z in [(1,'Алгоритм управления'),(2,'КП-02068999-26-07-00.00.000.ДР'),(6,'1:1'),(111,'Аристов В.В.')]:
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
 return checks
try:checks=draw()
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

stamp=item(doc.LayoutSheets,0).Stamp
print([prop(stamp,'Text',n).Str for n in (1,2,6,9,110,111)])
read=[(t.X+t.Width/2,420-t.Y,t.Str) for t in objs]
for x,y,*seq in checks:
 for d,z in zip([4.85,9.85,25.9,43.75],seq):
    assert any(abs(X-x)<2 and abs(Y-y-d)<.3 and s==z for X,Y,s in read),z
print('steps',len(checks),'yes/no',labels.count('да'),labels.count('нет'),'connectors',v.Circles.Count)
print([z for z in labels if 'YM3' in z])

