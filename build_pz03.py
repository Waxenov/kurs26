from pathlib import Path
from docx import Document
from docx.shared import Pt,Mm
from docx.oxml import OxmlElement as O
from docx.oxml.ns import qn
from docx.enum.text import WD_TAB_ALIGNMENT as TA,WD_TAB_LEADER as TL
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
for f,n in [('T','times'),('B','timesbd'),('I','timesi')]:pm.registerFont(TTFont(f,'C:/Windows/Fonts/'+n+'.ttf'))
out=Path('K1620F3/documents/03_sections');out.mkdir(exist_ok=True)
base=out/'K1620F3_PZ_03_v2'
d=Document();sec=d.sections[0]
sec.page_width=Mm(210);sec.page_height=Mm(297)
sec.left_margin=Mm(30);sec.right_margin=Mm(15);sec.top_margin=sec.bottom_margin=Mm(20)
sec.footer_distance=Mm(10);sec.different_first_page_header_footer=False
num=O('w:pgNumType');num.set(qn('w:start'),'13');sec._sectPr.append(num)
norm=d.styles['Normal'];norm.font.name='Times New Roman';norm.font.size=Pt(14)
norm.paragraph_format.space_after=Pt(0)
ft=sec.footer.paragraphs[0];ft.alignment=1
r=ft.add_run();r.font.size=Pt(12)
fld=O('w:fldSimple');fld.set(qn('w:instr'),'PAGE');ft._p.append(fld)
author='Жамилев Эльдар Русланович'
title='К1620Ф3. Подразделы 1.6–1.12'
d.core_properties.author=author;d.core_properties.title=title
cv=Canvas(str(base.with_suffix('.pdf')),pagesize=A4);cv.setTitle(title);cv.setAuthor(author)
X=30*mm;W=165*mm;H=A4[1]
def page(k):
 global y,first,pg
 if k>13:cv.showPage()
 cv.setFont('T',12);cv.drawCentredString(X+W/2,11*mm,str(k))
 y=20*mm;first=True;pg=k
def para(s,size=14,h=23,align='j',face='T',gap=0,left=0,indent=0):
 global y,first
 p=d.add_paragraph();fmt=p.paragraph_format
 fmt.page_break_before=first and pg>13;first=False
 fmt.line_spacing=Pt(h);fmt.space_before=Pt(gap);fmt.left_indent=Pt(left);fmt.first_line_indent=Pt(indent)
 fmt.widow_control=False;p.alignment=dict(l=0,c=1,r=2,j=3)[align]
 r=p.add_run(s);r.font.size=Pt(size);r.bold=face=='B';r.italic=face=='I'
 cv.setFont(face,size);y+=gap
 lines=[];l=''
 width=lambda t:pm.stringWidth(t,face,size)
 for word in s.split(' '):
  t=l+' '+word if l else word
  if width(t)>W-left-(indent if not lines else 0)-2 and l:lines.append(l);l=word
  else:l=t
 lines.append(l)
 for i,l in enumerate(lines):
  x=X+left+(indent if i==0 else 0);w=X+W-x
  if align=='c':x+=(w-width(l))/2
  if align=='r':x+=w-width(l)
  obj=cv.beginText(x,H-y-h*.5-size*.34);obj.setFont(face,size)
  if align=='j' and i<len(lines)-1 and l.count(' '):obj.setWordSpace((w-width(l))/l.count(' '))
  obj.textOut(l);obj.setWordSpace(0);cv.drawText(obj);y+=h
 if s.startswith('1.') and face=='B':
  lvl=O('w:outlineLvl');lvl.set(qn('w:val'),'0' if s.startswith('1 ') else '1');p._p.get_or_add_pPr().append(lvl)
 return p
def body(s):para(s,14,22.5,indent=12.5*mm)
def head(s):
 para(s,14,24,'c','B')
 global y
 para('',6,14,'l')
def end(): print(pg,round((H-y)/mm,1))

from PIL import Image
from docx.enum.table import WD_ROW_HEIGHT_RULE
from reportlab.lib.utils import ImageReader
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,'K1620F3/src')
import model as m
build=Path('K1620F3/build/pz03')
def pic(key,width,alt,rect=(0,0,1,1),space=4):
 global y,first
 f=build/(key+'.png')
 a,b,c,e=rect
 iw,ih=Image.open(f).size;w=width*mm;h=w*ih*(e-b)/iw/(c-a)
 p=d.add_paragraph();p.alignment=1
 pf=p.paragraph_format;pf.page_break_before=first and pg>13;first=False
 pf.line_spacing=1.0;pf.space_before=Pt(space)
 r=p.add_run();r.font.size=Pt(1)
 shape=r.add_picture(str(f),width=Pt(w),height=Pt(h))
 shape._inline.docPr.set('descr',alt)
 if key=='task':
  fill=shape._inline.graphic.graphicData.pic.blipFill
  sr=O('a:srcRect')
  for k,v in zip('ltrb',[a,b,1-c,1-e]):sr.set(k,str(round(v*100000)))
  fill.insert(1,sr)
 y+=space;xx=X+(W-w)/2
 cv.saveState();cp=cv.beginPath();cp.rect(xx,H-y-h,w,h);cv.clipPath(cp,stroke=0)
 if key=='graph':cv.drawImage(str(f),xx-w*a/(c-a),H-y-h*(1-b)/(e-b),w/(c-a),h/(e-b))
 cv.restoreState();y+=h+2
def sub(s,g=7):para(s,14,24,'l','B',g,12.5*mm)
def cap(s):para(s,13,19,'c','T',5)
import shutil
shutil.copyfile('K1620F3/documents/graph.png',build/'graph.png')
def tab(name,widths,rows,align,size=11,minimum=21):
 global y
 para(name,13,23,'l','T',6)
 tb=d.add_table(rows=len(rows),cols=len(widths));tb.style='Table Grid';tb.autofit=False
 for col,w in zip(tb.columns,widths):col.width=Mm(w)
 for i,rr in enumerate(rows):
  f='T' if i else 'B';lines=[]
  for s,w in zip(rr,widths):
   ls=[]
   for part in str(s).split('\n'):
    a=''
    for word in part.split():
     ss=(a+' '+word).strip()
     if a and pm.stringWidth(ss,f,size)>w*mm-14:ls.append(a);a=word
     else:a=ss
    ls.append(a)
   lines.append(ls)
  lh=size+2.6
  hh=max(minimum,max(map(len,lines))*lh+6)
  row=tb.rows[i];row.height=Pt(hh);row.height_rule=WD_ROW_HEIGHT_RULE.AT_LEAST
  if not i:row._tr.get_or_add_trPr().append(O('w:tblHeader'))
  x=X
  for j,(cell,w,ls) in enumerate(zip(row.cells,widths,lines)):
   w*=mm;cell.width=Pt(w);cell.vertical_alignment=1
   p=cell.paragraphs[0];p.alignment=int(not i or j not in align);p.paragraph_format.line_spacing=Pt(lh)
   r=p.add_run(str(rr[j]));r.bold=not i;r.font.size=Pt(size)
   cv.setFont(f,size);cv.setLineWidth(.55);cv.rect(x,H-y-hh,w,hh)
   for k,s in enumerate(ls):
    assert pm.stringWidth(s,f,size)<w-10,(w,s)
    yy=H-y-hh/2+(len(ls)-1-2*k)*lh/2-size*.34
    if i and j in align:cv.drawString(x+5.5,yy,s)
    else:cv.drawCentredString(x+w/2,yy,s)
   x+=w
  y+=hh
 para('',4,6,'l')
page(13)
sub('1.6 Датчики и входные сигналы',0)
body('Система управления получает 22 входных сигнала. Девять поступают на дискретные входы ПЛК, остальные передаются от приводов и системы ЧПУ. Номера в таблице 2 соответствуют каналам функциональной схемы.')
ins=[['№','Источник','Вход','Условие формирования логической единицы']]
for n,(z,u,s) in enumerate(m.channels[:22],1):
 src={'Сеть':'Привод '+u,'ЧПУ':'Станок','DI':'Датчик'}.get(m.kind(n),m.kind(n))
 ins.append([n,src,z,s.replace('ЧПУ подтверждает разжим патрона','Патрон разжат').replace('ЧПУ подтверждает зажим патрона','Патрон зажат').replace('ЧПУ разрешает','Станок разрешает') if n!=22 else 'Пуск принят, обработка выполняется'])
tab('Таблица 2 — Входные сигналы системы управления',[13,29,21,102],ins,[3],11,20)
body('Для контроля захвата используются два независимых признака. Так, сигнал d22 показывает, что губки D2 находятся в рабочем диапазоне, а p12 подтверждает наличие детали. Разжим патрона разрешён только при одновременном выполнении обоих условий.')
end()
page(14)
sub('1.7 Управляющие элементы',0)
body('ПЛК формирует 16 выходных команд. Через дискретные выходы он управляет шестью электромагнитами распределителей. Остальные команды поступают на приводы B, C, F и в систему ЧПУ станка.')
outs=[['№','Выход','Действие','Такты действия']]
for n,(z,u,s) in enumerate(m.channels[22:],23):
 ts=[str(i) for i in range(1,23) if z in m.outputs(i)]
 outs.append([n,z,s,'10–21' if n==38 else ', '.join(ts)])
tab('Таблица 3 — Команды управления механизмами комплекса',[13,23,94,35],outs,[2],11.5,22)
body('Команда действует до выполнения условия перехода, указанного в таблице 5. Например, в такте 3 команда Y1 снимается после выдвижения руки и сброса признака её втянутого положения. Распределитель сохраняет выбранную позицию после отключения катушки.')
body('Запрос YM3 сохраняется с начала такта 10 до конца такта 21. Он действует одновременно с командами робота и патрона. В такте 22 ПЛК снимает запрос и ожидает, пока ЧПУ сбросит разрешение m3.')
end()
page(15)
sub('1.8 Исходное состояние комплекса',0)
body('Началом установившегося цикла принято состояние S0 после возврата робота к накопителю. В патроне находится новая заготовка, а захват D2 удерживает деталь, снятую при предыдущем обмене. Положения механизмов и соответствующие сигналы приведены в таблице 4.')
s0=[['Узел','Активные входы','Состояние перед пуском обработки'],
['A, B, C','a1, b1, c1','Рука втянута. Колонна у накопителя. К гнезду обращён захват D1.'],
['D1','d11','Губки раскрыты, заготовки в захвате нет.'],
['D2','d22, p12','Губки удерживают готовую деталь.'],
['E, M','e2, m1, m2','Патрон зажат. Шпиндель остановлен. Сохранён признак окончания прошлой обработки.'],
['F','f1, p21','Гнездо зафиксировано и занято ранее уложенной деталью.']]
assert set(', '.join(r[1] for r in s0[1:]).split(', '))==m.start
tab('Таблица 4 — Исходное состояние S0',[26,38,101],s0,[2],12,32)
body('Остальные входы и все выходы в S0 равны нулю. Признак m2 сохраняется до принятия нового пуска. В такте 1 контроллер ожидает подтверждения начала обработки m5 и снятия предыдущего признака m2.')
body('Датчик p21 реагирует на любой предмет в гнезде. Тип предмета определяется по карте загрузки и последовательности операций. Перед повтором цикла проверяется, что в следующем гнезде ожидается заготовка.')
body('Условие R разрешает повтор при выбранном автоматическом режиме, отсутствии запроса на останов и наличии следующей заготовки. Пуск с пустым станком и выгрузка последней детали требуют отдельных операций. Алгоритм в приложении В описывает установившийся цикл.')
body('Например, при исчерпании запаса заготовок в D2 ещё остаётся обработанная деталь, а в патроне зажата последняя заготовка. В этом случае даже при совпадении всех сигналов с S0 автоматический повтор запрещён.')
end()
page(16)
sub('1.9 Граф функционирования',0)
body('Каждому такту соответствует вершина графа на рисунке 3. Под номером вершины указано действие, у стрелки — условие перехода. Строки читаются по направлению стрелок.')
pic('graph',157,'Граф функционирования К1620Ф3, такты 1–22')
cap('Рисунок 3 — Граф функционирования комплекса К1620Ф3')
para('Формула включения механизмов',13,22,'l','B',7,12.5*mm)
for j in (0,11):para(' → '.join(s[0] for s in m.steps[j:j+11])+(' →' if not j else ''),12,18,'c','B')
body('Знак ¬ означает отрицание, точка — логическое И, стрелка ↑ — переход сигнала от нуля к единице. X обозначает запрос обмена со станком, X0 — его снятие. После сброса m3 возврат к такту 1 возможен при выполнении R и S0.')
end()
def steps(start):
 rows=[['Такт','Команды','Действие механизма','Переход']]
 for i in range(start,start+11):
  act,o,c,desc,ch=m.steps[i-1]
  rows.append([i,m.active(i),desc,m.cond(c)])
 tab('Таблица 5 — Последовательность работы комплекса по тактам' if start==1 else 'Продолжение таблицы 5 — Такты 12–22',[15,34,76,40],rows,[2],11,34)
page(17)
sub('1.10 Последовательность работы комплекса по тактам',0)
body('В такте 1 запускается обработка, в тактах 2–9 робот обслуживает накопитель. В такте 10 он запрашивает обмен и ожидает разрешения станка. Знак «+» между командами в таблице 5 означает их совместное действие.')
steps(1)
body('Для шага цепи требуется новый фронт f3. Даже если гнездо занято и зафиксировано, прежнее подтверждение не даёт разрешения на подвод руки к следующей заготовке.')
end()
page(18)
body('К началу такта 12 к патрону обращён открытый захват D2. Захват D1 удерживает заготовку. При обмене сохраняются подтверждение остановки шпинделя m1 и разрешение ЧПУ m3.')
steps(12)
body('В такте 19 раскрытие D1 подтверждается сигналом d11. Пока рука выдвинута, заготовка ещё может находиться в зоне датчика p11. Поэтому отсутствие заготовки в D1 проверяется после отвода руки в такте 20. Тот же порядок принят при раскрытии D2 в тактах 8 и 9.')
body('В тактах 15–17 сигнал a2 остаётся равным единице. Пока колонна отводит деталь в B3, головка поворачивается и колонна возвращается в B2, рука остаётся выдвинутой. Команда Y2 на втягивание руки поступает только в такте 20.')
end()
page(19)
sub('1.11 Циклограмма работы комплекса',0)
body('На циклограмме (рисунок 4, приложение Б) показаны восемь строк действий и 38 строк сигналов. В графе S0 даны начальные значения. Верхний уровень означает 1, нижний — 0. Сплошной отрезок в строке действия обозначает прямой ход, штриховой — обратный. Для B и C указана требуемая позиция. Ширина тактов условная.')
body('Для руки A прямой ход означает выдвижение, обратный — втягивание. Для D1, D2 и E это зажим и разжим соответственно. У накопителя F показан один шаг. В строке M символы X и X0 обозначают подачу и снятие запроса обмена.')
body('В такте 2 цепь смещается на один шаг. Пока гнездо движется, сигнал фиксации f1 снят. Между соседними предметами может кратковременно пропасть p21. На рисунке оба сигнала восстановились к фронту f3. При извлечении заготовки в такте 5 сигнал p21 равен нулю. После укладки детали в такте 8 он вновь равен единице.')
tab('Таблица 6 — Положение заготовки и детали в конце отдельных тактов',[19,31,30,40,45],[
['Такт','Захват D1','Захват D2','Патрон','Гнездо'],
['S0','Пуст','Деталь','Заготовка','Деталь'],
['2','Пуст','Деталь','Обработка','Заготовка'],
['5','Заготовка','Деталь','Обработка','Свободно'],
['9','Заготовка','Пуст','Обработка','Деталь'],
['15','Заготовка','Деталь','Свободен','Деталь'],
['20–22','Пуст','Деталь','Заготовка','Деталь']],[],11,24)
body('В таблице 6 приведён случай, когда обработка заканчивается в такте 10. Если станок завершит её раньше, сигнал m5 снимется раньше. Порядок перемещений робота у накопителя при этом сохранится.')
body('После такта 22 все входы и выходы возвращаются к исходным значениям. За цикл цепь смещается на одно гнездо. Таким образом, при повторении состояний механизмов робот обслуживает уже следующую позицию цепи.')
end()
def sheet(n,key,name):
 page(n)
 pic(key,159,name,space=0)
 cap(name)
 end()
sheet(20,'B','Рисунок 4 — Циклограмма работы комплекса К1620Ф3')
page(21)
sub('1.12 Алгоритм управления',0)
body('На рисунке 5 показан алгоритм управления комплексом. Полноформатный чертёж приведён в приложении В. После пуска контроллер обнуляет выходы и проверяет исходное состояние S0. Если хотя бы одно из требуемых условий не выполнено, алгоритм переходит к блоку «Стоп». При подтверждении S0 контроллер выдаёт запрос YM1 на запуск программы станка.')
body('Число слева от первого блока обозначает номер такта. В блоке указаны команды, остальные выходы равны нулю. Второй блок задаёт опрос входов. В ромбе все условия должны выполняться одновременно. Ветвь «нет» возвращает к опросу при сохранении команды, ветвь «да» ведёт к следующей операции.')
body('Например, в такте 13 включается Y5 при сохранении YM3. Контроллер опрашивает d22 и p12. Если губки достигли рабочего положения, но датчик не обнаружил деталь, опрос продолжается. Только при наличии обоих подтверждений разрешён переход к такту 14 и выдача запроса YE1 на разжим патрона.')
body('Соединители 1, 2 и 3 связывают такты 6 и 7, 12 и 13, 18 и 19. Запрос YM3 сохраняется в тактах 10–21.')
body('В такте 10 условие ¬m5 из таблицы 5 записано в ромбе как m5 = 0. Стрелка у f3 в такте 2 означает переход сигнала с 0 на 1.')
body('В такте 22 контроллер снимает YM3 и ожидает сброса m3. Если R равно нулю, выполнение завершается. При R = 1 соединитель 4 возвращает управление к проверке S0. Условия R и S0 вычисляются в системе управления и не увеличивают число каналов на функциональной схеме.')
body('Граф и алгоритм описывают штатную последовательность операций. Ветвь повторного опроса не задаёт предельное время ожидания. Контроль превышения времени, обработка отказов и восстановление после останова требуют отдельной разработки.')
end()
sheet(22,'C','Рисунок 5 — Алгоритм управления комплексом К1620Ф3')
d.save(base.with_suffix('.docx'));cv.save()
from pypdf import PdfReader,PdfWriter,Transformation
from io import BytesIO
pdf=base.with_suffix('.pdf')
doc=PdfReader(BytesIO(pdf.read_bytes()))
for n,key,folder in [(20,'B','B_v3'),(22,'C','C_v5')]:
 sheet=PdfReader(f'K1620F3/drawings/kompas/{folder}/K1620F3_{key}_A3.pdf').pages[0]
 box=sheet.mediabox
 scale=159/297
 doc.pages[n-13].merge_transformed_page(sheet,Transformation().translate(-float(box.left),-float(box.bottom)).scale(scale).translate(33*mm,H-(20+420*scale)*mm))
writer=PdfWriter()
for p in doc.pages:writer.add_page(p)
writer.add_metadata({'/Title':title,'/Author':author})
writer.write(str(pdf))
