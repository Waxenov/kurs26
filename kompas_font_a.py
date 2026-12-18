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
src=root/'v4/K1620F3_A.cdw'
out=root/'v5'
out.mkdir(exist_ok=True)
path=out/'K1620F3_A.cdw'
if not path.exists():shutil.copyfile(src,path)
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

try:
    objs=[item(ts,j) for j in range(ts.Count)]
    t,=[o for o in objs if o.Str.startswith('↑')]
    x,y=t.X,t.Y
    print(t.Str,x,y,t.Width)
    p=struct(28)
    assert pen.ksGetObjParam(t.Reference,p,-1)==4
    a,l,b,q,f=font(p)
    q.s=q.s[1:]
    assert b.ksSetArrayItem(0,q)
    l.SetTextItemArr(b)
    assert a.ksSetArrayItem(0,l)
    p.SetTextLineArr(a)
    w=t.Width
    assert pen.ksSetObjParam(t.Reference,p,-1)
    t.X=x+max(w-t.Width,2.4)
    assert t.Update
    print(t.Str,t.X,t.Y,t.Width)
    x=t.X-1.25
    pen.ksLayer(t.LayerNumber)
    for dx,dy in [(0,-2.8),(-.65,-1),(.65,-1)]:
        assert pen.ksLineSeg(x,y+2.55,x+dx,y+2.55+dy,2)
    doc.Save()
finally:doc.Close(0)
print(conv.Convert(str(path),str(path.with_suffix('.pdf')),0,False))
doc=app.Documents.Open(str(path),True,False)
pen=k5.ActiveDocument2D
ts=doc.ViewsAndLayersManager.Views.ActiveView.DrawingTexts
from collections import Counter
print(Counter(check(item(ts,j)) for j in range(ts.Count)))
print(prop(item(doc.LayoutSheets,0).Stamp,'Text',110).Str)

