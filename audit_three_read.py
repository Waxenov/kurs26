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

import tempfile,shutil,json
root=Path('K1620F3/drawings/kompas')
for sheet,folder in [('A','A19_v2'),('B','B_v1'),('C','C_v3')]:
 with tempfile.TemporaryDirectory(dir='.',ignore_cleanup_errors=True) as tmp:
    path=Path(tmp).resolve()/f'K1620F3_{sheet}.cdw'
    import hashlib
    src=root/folder/path.name
    shutil.copyfile(src,path)
    print(sheet,hashlib.sha256(path.read_bytes()).hexdigest())
    doc=app.Documents.Open(str(path),False,True)
    try:
        v=doc.ViewsAndLayersManager.Views.ActiveView
        def items(c):
            for j in range(c.Count):yield item(c,j)
        labels=[(round(t.X+t.Width/2,3),round(420-t.Y,3),t.Str) for t in items(v.DrawingTexts)]
        lines=[(l.X1,420-l.Y1,l.X2,420-l.Y2) for l in items(v.LineSegments) if sheet!='B' or l.LayerNumber==1]
        print(sheet,len(labels),len(lines))
        Path('audit3_'+sheet+'.json').write_text(json.dumps((labels,lines)),encoding='utf8')
    finally:doc.Close(0)
    assert src.read_bytes()==path.read_bytes()

