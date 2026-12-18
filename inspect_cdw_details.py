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

import json
out=Path('K1620F3/inspection')
def at(o,n,i):
 return Dispatch(o._oleobj_.Invoke(o._oleobj_.GetIDsOfNames(n),0,3,True,i))
def props(o):
 r={}
 for n in 'Str FontName Height WidthFactor Italic Bold Style'.split():
  try:
   v=getattr(o,n)
   if isinstance(v,(str,float,int,bool)):r[n]=v
  except:pass
 return r
result=[]
for f in out.glob('*.cdw'):
 doc=app.Documents.Open(str(f.resolve()),True,True)
 try:
  v=doc.ViewsAndLayersManager.Views.ActiveView
  texts=[]
  for j in range(v.DrawingTexts.Count):
   t=item(v.DrawingTexts,j)
   p=props(t);p['lines']=[]
   texts.append(p)
  result.append({'file':f.name,'texts':texts})
  pen=k5.ActiveDocument2D
  rp=pen.RasterFormatParam
  rp.Init
  rp.format=3
  rp.extResolution=150
  rp.extScale=1
  print('raster',pen.SaveAsToRasterFormat(str((out/(f.stem+'.bmp')).resolve()),rp))
 finally:doc.Close(0)
(out/'text_styles.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')

