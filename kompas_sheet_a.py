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

import sys, re, math, xml.etree.ElementTree as ET
root=Path(__file__).resolve().parent/'K1620F3'
sys.path.insert(0,str(root/'src'))
sys.dont_write_bytecode=True
import model
src=root/'drawings/latest/K1620F3_A.svg'
dest=root/'drawings/kompas'
dest.mkdir(exist_ok=True)
i=1
while (dest/f'v{i}').exists(): i+=1
dest=dest/f'v{i}'
dest.mkdir()
cdw=dest/'K1620F3_A.cdw'
pdf=cdw.with_suffix('.pdf')
print(cdw)
doc=app.Documents.Add(1,True)
def seq(s):return list(map(float,re.findall(r'-?\d+(?:\.\d+)?(?:e[+-]?\d+)?',s)))
def line(x,y,u,v,st):
    if math.hypot(u-x,v-y)>.001:
        assert pen.ksLineSeg(x,420-y,u,420-v,st)
def label(x,y,z,h,w,center):
    h=round(h*.69,3)
    limit=0
    if 225<=y<=309 and x>73:limit=6.15
    elif 225<=y<=309:limit=39
    elif y in (324,337):limit=19.4
    elif y in (33.603,82.603):limit=7.1
    elif x==198:limit=86
    elif x==31:limit=72
    if z in ('т. 12','R · S0'):x+=1.2
    if y in (328,341) and x<270:limit=7.5
    factor=min(.94,w*1.08)
    for attempt in range(2):
        ref=pen.ksText(x,420-y-h*.5,0,h,factor,0,z)
        assert ref,z
        t=item(texts,texts.Count-1)
        width=t.Width
        if limit and width>limit+.1 and not attempt:
            factor*=limit/width
            pen.ksDeleteObj(ref)
            continue
        if center:
            t.X=x-width/2
            assert t.Update
        break
try:
    s=item(doc.LayoutSheets,0)
    s.LayoutLibraryFileName=str(exe.parent.parent/'Sys'/'GRAPHIC.LYT')
    s.Format.Format=3
    s.Format.VerticalOrientation=True
    assert s.Update
    print(s.LayoutLibraryFileName,s.LayoutStyleNumber)
    pen=k5.ActiveDocument2D
    view=doc.ViewsAndLayersManager.Views.ActiveView
    texts=view.DrawingTexts
    elems=list(ET.parse(src).getroot().find('{*}g'))
    start=next(i for i,e in enumerate(elems) if e.text=='16' and 'translate(40 23)' in e.get('transform',''))
    layer=0
    for e in elems[start:]:
        a=e.attrib
        tag=e.tag.split('}')[-1]
        b=float(a.get('stroke-width',0))
        st=4 if a.get('stroke-dasharray','').startswith('3') else 3 if 'stroke-dasharray' in a else 1 if b>=.4 else 2
        if tag=='text':
            x,y,r,w,_=seq(a['transform'])
            label(x,y,e.text,float(a['font-size']),w,a['text-anchor']=='middle')
        elif tag=='circle':
            x,y,r=[float(a[k]) for k in ('cx','cy','r')]
            assert pen.ksCircle(x,420-y,r,1 if b>=.35 else 2)
            if a.get('fill')=='black':
                for dy in (-.22,0,.22):line(x-r*.7,y+dy,x+r*.7,y+dy,2)
        elif tag=='rect':
            x,y,w,h=[float(a[k]) for k in ('x','y','width','height')]
            if x==30 and y in (225,273):
                layer+=1
                pen.ksLayer(layer)
            for u,v,U,V in [(x,y,x+w,y),(x+w,y,x+w,y+h),(x+w,y+h,x,y+h),(x,y+h,x,y)]:line(u,v,U,V,st)
            if a.get('fill')=='black':line(x+w/2,y,x+w/2,y+h,1)
        elif tag=='polyline':
            pts=[tuple(map(float,p.split(','))) for p in a['points'].split()]
            if pts[0][1] in (328,341):
                if len(pts)==2:pts=[(pts[0][0]+.7,pts[0][1]),(pts[1][0]-1.5,pts[1][1])]
                else:pts=[(x-1.5,y) for x,y in pts]
            if len(pts)==71:
                assert pen.ksArcBy3Points(*(k for x,y in pts[::35] for k in (x,420-y)),st)
            elif pts==[(27,140),(183,140)]:
                for u,v in [(27,55.75),(66.25,98.7),(104.3,156.5),(181.5,183)]:line(u,140,v,140,st)
            elif pts==[(107,66.5),(230,66.5)]:
                line(107,66.5,163.5,66.5,3)
                line(174.5,66.5,230,66.5,3)
            else:
                for p,q in zip(pts,pts[1:]):line(*p,*q,st)
        else:raise ValueError(tag)
    stamp=s.Stamp
    for num,value in [(1,'Функциональная схема\nКомплекс К1620Ф3'),(9,'ОмГТУ, АТП-242'),(6,'Б/м')]:
        prop(stamp,'Text',num).Str=value
    print('stamp',stamp.Update)
    print('texts',texts.Count,'objects',view.ObjectCount)
    doc.SaveAs(str(cdw))
finally:
    doc.Close(0)
assert cdw.is_file()
try:
    params=prop(conv,'ConverterParameters',0)
    params.CutByFormat=True
    params.EmbedFonts=True
except Exception as e: print(e)
print('PDF',conv.Convert(str(cdw),str(pdf),0,False))
doc=app.Documents.Open(str(cdw),True,False)
v=doc.ViewsAndLayersManager.Views.ActiveView
ts=v.DrawingTexts
labels=[item(ts,j).Str for j in range(ts.Count)]
missing=set(row[0] for row in model.channels)-set(labels)
print('readback',v.ObjectCount,ts.Count,v.LineSegments.Count,v.Circles.Count,v.Arcs.Count,v.Rasters.Count,v.Layers.Count,missing)
for i,(tag,_,_) in enumerate(model.channels,1):
    assert labels.count(tag)>=2 and str(i) in labels,(i,tag)
for step in model.steps:
    assert model.cond(step[2]) in labels,step
print('all transitions and channels OK')
assert not missing and not doc.ReadOnly and v.Rasters.Count==0
assert pdf.read_bytes().startswith(b'%PDF')

