"""Run with .venv Python and KOMPAS v24 already running, without modal dialogs."""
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

folder = Path(__file__).resolve().parent / "tests_v24"
folder.mkdir(exist_ok=True)
path = folder / "K1620F3_test.cdw"
i = 1
while path.exists():
    i += 1
    path = folder / f"K1620F3_test_{i}.cdw"

def count(document):
    return document.ViewsAndLayersManager.Views.ActiveView.ObjectCount

doc = app.Documents.Add(1, True)
try:
    s = item(doc.LayoutSheets, 0)
    s.Format.Format = 3
    s.Format.VerticalOrientation = True
    print(s.Update, s.Format.FormatWidth, s.Format.FormatHeight)
    pen = k5.ActiveDocument2D
    before = count(doc)
    refs = []
    def line(x, y, u, v, style=1):
        refs.append(pen.ksLineSeg(x, y, u, v, style))
    def box(x, y, w, h):
        line(x,y,x+w,y)
        line(x+w,y,x+w,y+h)
        line(x+w,y+h,x,y+h)
        line(x,y+h,x,y)
    def label(x,y,h,t):
        refs.append(pen.ksText(x,y,0,h,1,0,t))
    def circle(x,y,r):
        refs.append(pen.ksCircle(x,y,r,1))

    label(36,378,8,"К1620Ф3")
    label(36,359,5,"Двухпозиционная головка робота")
    line(36,349,274,349)
    label(36,332,4,"Вид сверху. Условная схема")
    label(36,294,5,"D1")
    label(241,294,5,"D2")
    for sign in (-1, 1):
        x = 155 + sign*91
        circle(x,249,16)
        box(min(x-16*sign,x+16*sign),265,32,6)
        box(x-16,227,32,6)
        box(155+sign*64-8,225,16,48)
        box(155+sign*43-13,240,26,18)
        line(x,219,x,279,3)
    circle(155,249,30)
    circle(155,249,14)
    line(36,249,274,249,3)
    line(155,206,155,292,3)
    label(137,302,5,"C / 180°")
    label(36,192,4,"Заготовка")
    label(214,192,4,"Готовая деталь")
    line(36,176,274,176,2)
    label(36,155,5,"Контрольные элементы")
    line(36,132,136,132)
    line(36,127,36,137,2)
    line(136,127,136,137,2)
    label(154,130,4,"Отрезок 100 мм")
    circle(86,101,10)
    label(154,99,4,"Окружность Ø20 мм")
    label(36,73,3.5,"Тест API  /  КОМПАС-3D v24  /  А3")
    if not all(refs) or count(doc) - before != len(refs):
        raise RuntimeError((before, count(doc), len(refs), refs))
    expected = count(doc)
    doc.SaveAs(str(path))
    if not path.is_file():
        raise RuntimeError("Save failed")
finally:
    doc.Close(0)

opened = app.Documents.Open(str(path), True, False)
fmt = item(opened.LayoutSheets, 0).Format
print(path, path.stat().st_size, fmt.FormatWidth, fmt.FormatHeight, count(opened), expected)
if (fmt.FormatWidth, fmt.FormatHeight) != (297,420) or count(opened) != expected or opened.ReadOnly:
    raise RuntimeError("Reopen check failed")
print("OK", len(refs), "new objects")

