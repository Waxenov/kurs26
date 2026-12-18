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

import json, hashlib, collections
out=Path('K1620F3/inspection');out.mkdir(exist_ok=True)
def props(o,names):
 r={}
 for n in names.split():
  try:
   v=getattr(o,n)
   if isinstance(v,(str,int,float,bool)):r[n]=v
  except Exception:pass
 return r
def members(o):
 t=o._oleobj_.GetTypeInfo()
 return list(dict.fromkeys(t.GetNames(t.GetFuncDesc(j).memid)[0] for j in range(t.GetTypeAttr().cFuncs)))
import ctypes as ct
ptr=ct.c_void_p()
ct.OleDLL('oleaut32').LoadTypeLibEx(r'D:\EXE\K24\Bin\kAPI7.tlb',2,ct.byref(ptr))
tl=com.ObjectFromAddress(ptr.value,com.IID_ITypeLib)
types={tl.GetDocumentation(i)[0]:tl.GetTypeInfo(i) for i in range(tl.GetTypeInfoCount())}
reports=[]
for f in Path('.').glob('*.cdw'):
 h=hashlib.sha256(f.read_bytes()).hexdigest()
 doc=app.Documents.Open(str(f.resolve()),True,True)
 try:
  r={'file':f.name,'readonly':doc.ReadOnly,'sheets':[],'views':[]}
  for j in range(doc.LayoutSheets.Count):
   s=item(doc.LayoutSheets,j)
   r['sheets'].append({**props(s,'LayoutLibraryFileName LayoutStyleNumber'),**props(s.Format,'Format VerticalOrientation FormatWidth FormatHeight')})
  views=doc.ViewsAndLayersManager.Views
  for j in range(views.Count):
   v=item(views,j)
   r['views'].append(props(v,'Name Number Scale X Y Angle ObjectCount'))
   print(f.name,'VIEW',r['views'][-1])

  def cast(o,name):
   a=types[name]
   q=o._oleobj_.QueryInterface(a.GetTypeAttr().iid)
   return Dispatch(q.QueryInterface(com.IID_IDispatch),typeinfo=a)
  r['objects']=[]
  for j in range(views.Count):
   v=item(views,j)
   dc=v
   r['layers']=[props(item(v.Layers,i),'Name LayerNumber Visible Printable ObjectCount') for i in range(v.Layers.Count)]
   for cn in 'LineSegments Circles Arcs DrawingTexts MacroObjects Rasters InsertionObjects DrawingContours'.split():
    try:
     col=getattr(dc,cn)
     print(cn,col.Count,flush=True)
     for i in range(col.Count):
      o=item(col,i)
      p=props(o,'DrawingObjectType LayerNumber X Y X1 Y1 X2 Y2 Radius Style Height Width Angle Name FileName')
      p['collection']=cn
      if cn=='DrawingTexts':
       tx=o
       p['text']=tx.Str
       p['font']=props(o,'FontName Height WidthFactor Italic Bold')
      r['objects'].append(p)
    except Exception as e:print(cn,str(e),flush=True)
  doc.SaveAs(str((out/(f.stem+'.cdw')).resolve()))

  print(r['sheets'])
  reports.append(r)
 finally:
  doc.Close(0)
 assert hashlib.sha256(f.read_bytes()).hexdigest()==h
(out/'objects.json').write_text(json.dumps(reports,ensure_ascii=False,indent=2),encoding='utf8')


