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
def line(x,y,u,w,st=2):
 if math.hypot(u-x,w-y)>.001:assert pen.ksLineSeg(x,420-y,u,420-w,st)
def poly(*pts,st=2):
 for a,b in zip(pts,pts[1:]):line(*a,*b,st)
def box(x,y,w,h):
 poly((x,y),(x+w,y),(x+w,y+h),(x,y+h),(x,y),st=1)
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
def arrow(x,y,u,w,both=False):
 line(x,y,u,w)
 for i in range(1+both):
    a=math.atan2(w-y,u-x)
    for d in [-.32,.32]:line(u,w,u-2.2*math.cos(a+d),w-2.2*math.sin(a+d))
    x,y,u,w=u,w,x,y


def items(c):
 for i in range(c.Count):yield item(c,i)

def readview():
 global pen,v,ts
 pen=k5.ActiveDocument2D
 v=doc.ViewsAndLayersManager.Views.ActiveView
 ts=v.DrawingTexts
def revise(key):
 labels=[(t.Reference,t.X+t.Width/2,420-t.Y,t.Str,t.LayerNumber) for t in items(ts)]
 remove=set()
 add=[]
 for r,x,y,s,l in labels:
    if key=='A' and 215<y<316:
        remove.add(r)
    elif 'ЧПУ' in s:
        if s=='ЧПУ' and y<50:continue
        if s.startswith('X '):
            p=struct(28)
            assert pen.ksGetObjParam(r,p,-1)==4
            a,ll,b,q,f=font(p)
            q.s=s.replace(' с ЧПУ','')
            assert b.ksSetArrayItem(0,q)
            ll.SetTextItemArr(b)
            assert a.ksSetArrayItem(0,ll)
            p.SetTextLineArr(a)
            assert pen.ksSetObjParam(r,p,-1)
            continue
        remove.add(r)
        if key=='C':add.append((x,y-1.5,s.replace('Пуск программы ЧПУ','Пуск обработки'),3,37))
        elif s=='ЧПУ':add.append((255.5,62,'Станок',3.65,36))
        else:add.append((31,391,'X    –  запрос обмена',3.9,62,False))
 if key=='A':
    marks=[]
    for o in items(v.Circles):
        x,y=o.X-o.Radius,420-o.Yc
        if 215<y<316:remove.add(o.Reference)
        elif y<150 and abs(o.Radius-5.1)<.05:
            pair=[(r,s) for r,u,w,s,l in labels if abs(u-x)<.25 and abs(w-y)<5]
            if not any(s in ('ЧПУ','ЭП','BE','ZE') for r,s in pair):continue
            val=next(s for r,s in pair if s in [a[0] for a in model.channels[:22]])
            remove.update(r for r,s in pair)
            marks.append((x,y))
            if val in ['d11','d12','d21','d22','a1','a2']:
                add.extend([(x,y-2.15,'ZE',2.55,5.6),(x,y+2.15,val,2.55,5.6)])
            else:
                if not val.startswith('p'):remove.add(o.Reference)
                add.append((x,y,val,3.55,7.6))
    print('upper',len(marks),flush=True)
    assert len(marks)==22
    for o in items(v.LineSegments):
        x,y,u,w=o.X1,420-o.Y1,o.X2,420-o.Y2
        if 215<y<316 or (abs(y-w)<.001 and abs(abs(x-u)-10.2)<.01 and any(abs((x+u)/2-X)<.01 and abs(y-Y)<.01 for X,Y in marks)):
            remove.add(o.Reference)
 for r in remove:assert pen.ksDeleteObj(r)
 pen.ksLayer(0)
 for entry in add:T(*entry)
 if key!='A':return
 pen.ksLayer(1)
 y=229
 box(30,y,247,50)
 line(73,y,73,y+50,1)
 for yy in (247,265):line(30,yy,277,yy,1)
 for yy,z in [(238,'Приборы по месту'),(256,'Шкаф управления'),(269.5,'Рабочее место'),(274.5,'оператора')]:
    T(51.5,yy,z,4.7 if yy<270 else 3.4,40)
 cols=[1,2,'B','C',8,9,10,11,12,13,'E,M','F',18,23,24,30,31,32,33]
 xs=[73+204*(j+.5)/19 for j in range(19)]
 line(xs[0],272,xs[-1],272)
 for x,c in zip(xs,cols):
    mix=isinstance(c,str)
    z=c if mix else model.channels[c-1][0]
    T(x,224,c,4,9.5)
    if not mix and c<=22:
        line(x,227,x,233)
        circle(x,238,5)
        T(x,238,z,3.4,7)
        arrow(x,243,x,251)
    else:arrow(x,251,x,233,mix);line(x,233,x,227)
    circle(x,256,5)
    T(x,256,z,3.4,7.4)
    line(x,261,x,272)
    circle(x,272,.63,2)
    for k in range(-2,3):
        dx=math.sqrt(.63**2-(k*.21)**2)
        line(x-dx,272+k*.21,x+dx,272+k*.21)
for key,old,new in [('A','A19_v3','A19_v4'),('B','B_v1','B_v2'),('C','C_v3','C_v4')]:
 out=root.parent.parent/'build'/'revised'/new
 out.mkdir(parents=True,exist_ok=True)
 path=out/f'K1620F3_{key}.cdw'
 if path.exists():raise FileExistsError(path)
 shutil.copyfile(root/old/path.name,path)
 doc=app.Documents.Open(str(path),True,False)
 try:
    readview()
    revise(key)
    doc.Save()
 finally:doc.Close(0)
 print(key,'export',conv.Convert(str(path),str(path.with_suffix('.pdf')),0,False))
 doc=app.Documents.Open(str(path),True,True)
 try:
    readview()
    texts=list(items(ts))
    labels=[o.Str for o in texts]
    print([s for s in labels if 'ЧПУ' in s or 'ЭП' in s],len(labels))
    if key!='C':
        assert all(z in labels and str(i) in labels for i,(z,*_) in enumerate(model.channels,1))
        assert all(model.cond(step[2]).replace('↑','') in labels for step in model.steps)
    else:
        for i,step in enumerate(model.steps,1):
            assert model.cond(step[2]).replace('↑','') in labels
            assert any(s.startswith(f'{i}.  {step[0]} ') for s in labels)
    assert not any('ЧПУ' in s or s in ['ЭП','BE','YA','I/HS','I/O','DI','DO','HS','I','АРМ'] for s in labels)
    assert all(check(t)=='ГОСТ тип А' for t in texts)
    stamp=item(doc.LayoutSheets,0).Stamp
    print([prop(stamp,'Text',n).Str for n in (1,2,6,110,111)])
 finally:doc.Close(0)
