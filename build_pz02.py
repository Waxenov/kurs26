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
out=Path('K1620F3/documents/02_sections');out.mkdir(exist_ok=True)
base=out/'K1620F3_PZ_02_v2'
d=Document();sec=d.sections[0]
sec.page_width=Mm(210);sec.page_height=Mm(297)
sec.left_margin=Mm(30);sec.right_margin=Mm(15);sec.top_margin=sec.bottom_margin=Mm(20)
sec.footer_distance=Mm(10);sec.different_first_page_header_footer=False
num=O('w:pgNumType');num.set(qn('w:start'),'7');sec._sectPr.append(num)
norm=d.styles['Normal'];norm.font.name='Times New Roman';norm.font.size=Pt(14)
norm.paragraph_format.space_after=Pt(0)
ft=sec.footer.paragraphs[0];ft.alignment=1
r=ft.add_run();r.font.size=Pt(12)
fld=O('w:fldSimple');fld.set(qn('w:instr'),'PAGE');ft._p.append(fld)
author='Жамилев Эльдар Русланович'
title='К1620Ф3. Подразделы 1.1–1.5'
d.core_properties.author=author;d.core_properties.title=title
cv=Canvas(str(base.with_suffix('.pdf')),pagesize=A4);cv.setTitle(title);cv.setAuthor(author)
X=30*mm;W=165*mm;H=A4[1]
def page(k):
 global y,first,pg
 if k>7:cv.showPage()
 cv.setFont('T',12);cv.drawCentredString(X+W/2,11*mm,str(k))
 y=20*mm;first=True;pg=k
def para(s,size=14,h=23,align='j',face='T',gap=0,left=0,indent=0):
 global y,first
 p=d.add_paragraph();fmt=p.paragraph_format
 fmt.page_break_before=first and pg>7;first=False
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
 if s.startswith(('1 ','1.1 ','1.2 ','1.3 ','1.4 ','1.5 ')) and face=='B':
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
build=Path('K1620F3/build/pz02')
Image.open('K1620F3/references/task_07.webp').save(build/'task.png')
def pic(key,width,alt,rect=(0,0,1,1),space=4):
 global y,first
 f=build/(key+'.png')
 a,b,c,e=rect
 iw,ih=Image.open(f).size;w=width*mm;h=w*ih*(e-b)/iw/(c-a)
 p=d.add_paragraph();p.alignment=1
 pf=p.paragraph_format;pf.page_break_before=first and pg>7;first=False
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
 if key!='sheet':cv.drawImage(str(f),xx-w*a/(c-a),H-y-h*(1-b)/(e-b),w/(c-a),h/(e-b))
 cv.restoreState();y+=h+2
def sub(s,g=7):para(s,14,24,'l','B',g,12.5*mm)
def cap(s):para(s,13,19,'c','T',5)
def mechanisms():
 global y
 rows=[['Узел','Назначение','Команды','Обратная связь']]
 for k,v in zip(m.axes,['Перемещение руки','Поворот колонны','Разворот головки','Захват заготовки','Захват детали','Управление патроном','Шаг накопителя','Обработка на станке']):
  rows.append([k,v,m.tags(m.indices(k,False)),m.tags(m.indices(k,True))])
 tb=d.add_table(rows=len(rows),cols=4);tb.style='Table Grid';tb.autofit=False
 widths=[16,52,47,50]
 for col,w in zip(tb.columns,widths):col.width=Mm(w)
 for i,rr in enumerate(rows):
  hh=22;row=tb.rows[i];row.height=Pt(hh);row.height_rule=WD_ROW_HEIGHT_RULE.EXACTLY
  x=X
  for j,(s,w) in enumerate(zip(rr,widths)):
   w*=mm;cell=row.cells[j];cell.width=Pt(w);cell.vertical_alignment=1
   p=cell.paragraphs[0];p.alignment=0 if i and j==1 else 1;p.paragraph_format.line_spacing=Pt(14)
   r=p.add_run(s);r.bold=not i;r.font.size=Pt(11.5)
   font='T' if i else 'B';cv.setFont(font,11.5);cv.setLineWidth(.55);cv.rect(x,H-y-hh,w,hh)
   assert pm.stringWidth(s,font,11.5)<w-11,s
   if i and j==1:cv.drawString(x+6,H-y-15,s)
   else:cv.drawCentredString(x+w/2,H-y-15,s)
   x+=w
  y+=hh
page(7)
para('1 Назначение и устройство комплекса К1620Ф3',14,24,'c','B')
sub('1.1 Назначение и технологические возможности',12)
body('Роботизированный технологический комплекс (РТК) К1620Ф3 предназначен для автоматической загрузки токарного станка и выгрузки обработанных деталей. Промышленный робот (ПР) переносит заготовки из цепного накопителя в патрон станка и возвращает готовые детали в накопитель.')
body('Два независимых захвата позволяют роботу подготовить очередную заготовку во время обработки предыдущей. За один подход к станку робот снимает готовую деталь и устанавливает заготовку. Промежуточный возврат к накопителю для этого не требуется.')
sub('1.2 Состав и компоновка комплекса')
body('По заданию № 7 робот закреплён на станине станка. При повороте вокруг вертикальной оси он обслуживает две рабочие зоны, показанные на рисунке 1.')
pic('task',145,'Компоновка К1620Ф3 из задания № 7',(.043,.124,.953,.398),7)
cap('Рисунок 1 — Компоновка комплекса К1620Ф3')
para('1 — цепной накопитель, 2 — гнездо, 3 — промышленный робот,',12,16,'c')
para('4 — токарный станок, 5 — двухпозиционное захватное устройство,',12,16,'c')
para('6 — шпиндель станка',12,16,'c')
end()
page(8)
body('Механизмы и сигналы комплекса приведены в таблице 1. Обозначения E и M относятся к двум функциям одного станка.')
para('Таблица 1 — Исполнительные механизмы и сигналы управления',13,24,'l','T',7)
mechanisms()
sub('1.3 Технологический процесс',12)
body('В начале установившегося цикла в патроне зажата заготовка. Робот находится у накопителя. Захват D1 открыт, а D2 удерживает готовую деталь, снятую при предыдущем обмене. После пуска обработки цепь перемещается на один шаг и подводит гнездо с очередной заготовкой.')
body('Робот выдвигает руку, зажимает заготовку захватом D1 и извлекает её из гнезда. При втянутой руке головка поворачивается на 180°. Теперь к свободному гнезду обращён D2. Робот укладывает деталь, раскрывает D2 и втягивает руку. В течение этих операций цепь неподвижна.')
body('Получив от станка подтверждение окончания обработки, останова шпинделя и разрешение на обмен, робот поворачивается к патрону. Захват D2 зажимает деталь. После разжима патрона робот отводит деталь поворотом колонны, разворачивает головку и обратным поворотом подаёт заготовку в патрон.')
body('После зажима заготовки в патроне робот раскрывает D1, втягивает руку и возвращается к накопителю с готовой деталью в D2.')
end()
page(9)
sub('1.4 Исполнительные механизмы робота',0)
body('В проекте принята смешанная система приводов. Линейное перемещение руки и движение губок обеспечивают пневмоцилиндры. Для поворота колонны и головки предусмотрены регулируемые электроприводы с обратной связью по положению.')
sub('Механизм A — перемещение руки')
body('Пневмоцилиндр выдвигает руку по команде Y1 и втягивает по команде Y2. Сигнал a2 подтверждает выдвинутое положение, a1 — втянутое. За один цикл рука выдвигается трижды. В такте 3 она подводит D1 к заготовке, в такте 7 подводит D2 к тому же гнезду, а в такте 12 подводит D2 к патрону.')
sub('Механизм B — поворот колонны')
body('Сервопривод колонны имеет три заданных положения. Позиция B1 соответствует гнезду накопителя, B2 — патрону, B3 — отводу детали от патрона. Контроллер выбирает позицию командами YB1, YB2 или YB3. Достижение цели подтверждается соответственно сигналами b1, b2 или b3.')
body('Между накопителем и станком колонна поворачивается при втянутой руке. У патрона в тактах 15–17 рука остаётся выдвинутой. Колонна перемещается из B2 в B3, головка разворачивается, затем колонна возвращается в B2. Угол отвода должен обеспечивать выход детали из патрона и свободный поворот обоих захватов. Его численное значение зависит от размеров установки.')
sub('Механизм C — поворот головки')
body('В положении C1 к рабочей точке обращён захват D1, в положении C2 — захват D2. Команды YC1 и YC2 задают соответствующее положение, а сигналы c1 и c2 подтверждают его достижение. У накопителя головка переходит в C2 после извлечения заготовки. У станка она возвращается в C1 после выхода колонны в B3.')
end()
page(10)
sub('Механизмы D1 и D2 — захваты заготовки и детали',0)
body('У каждого захвата свой пневмоцилиндр и распределитель. Команды Y3 и Y4 замыкают и раскрывают губки D1, команды Y5 и Y6 выполняют те же действия для D2. Раздельное управление позволяет раскрыть один захват, пока второй удерживает предмет.')
body('В пневматических приводах A, D1 и D2 приняты двухпозиционные распределители с двумя электромагнитами. После снятия команды бистабильный распределитель сохраняет выбранную позицию. Поэтому команда зажима может завершиться раньше, чем робот отпустит деталь.')
body('Раскрытие губок подтверждают сигналы d11 и d21. Сигналы d12 и d22 показывают, что губки находятся в рабочем диапазоне зажима. Присутствие предмета контролируется отдельно сигналами p11 и p12. Например, для извлечения заготовки из гнезда требуются одновременно d12 и p11.')
sub('Взаимодействие со станком и накопителем')
body('Патроном E управляет система числового программного управления (ЧПУ) станка. По запросу YE1 она разжимает патрон, по запросу YE2 зажимает его. Выполнение операций подтверждают сигналы e1 и e2. Для пуска обработки M служит запрос YM1, для обмена деталями — YM3. Запрос YM3 действует с такта 10 до конца такта 21. После возврата робота к накопителю ПЛК снимает запрос и ожидает сброса разрешения m3.')
body('Привод F по команде YF перемещает цепь на один шаг. Сигнал f1 подтверждает фиксацию гнезда, а новый положительный фронт f3 отмечает завершение текущего шага. Датчик p21 показывает занятость гнезда. Вид предмета определяется по последовательности операций и карте загрузки партии.')
sub('1.5 Функциональная схема комплекса К1620Ф3')
body('Связи механизмов с программируемым логическим контроллером (ПЛК) показаны на рисунке 2. Полноформатный чертёж приведён в приложении А. Номера сигналов на схеме совпадают с номерами строк сигналов на циклограмме.')
end()
page(11)
pic('sheet',157,'Функциональная схема К1620Ф3. Лист А с таблицей на 19 граф',space=0)
cap('Рисунок 2 — Функциональная схема комплекса К1620Ф3')
end()
page(12)
body('У штриховых линий на схеме указаны номера сигналов. Каналы 1–22 соответствуют входам ПЛК, каналы 23–38 — выходам. Цифры 1–6 на плане относятся к узлам, показанным на рисунке 1.')
pic('band',164,'Сигналы листа А и связь с рабочим местом оператора',space=9)
cap('Фрагмент рисунка 2 — Распределение сигналов по графам')
body('Из 19 граф девять отведены под отдельные дискретные входы и шесть под дискретные выходы. Четыре графы объединяют сигналы по интерфейсам. Приводу B соответствуют каналы 3–5 и 25–27, приводу C — 6, 7, 28 и 29, приводу F — 16, 17 и 36. В графе E, M объединены десять каналов станка 14, 15, 19–22, 34, 35, 37 и 38.')
body('В верхней строке показаны девять сигналов датчиков. У элементов контроля положения руки и губок сверху стоит ZE, снизу — номер позиции. Для этих шести датчиков он совпадает с номером входа. Например, позиции 12 соответствует сигнал d22. Наличие предмета определяют по p11, p12 и p21. Точки на общей линии показывают передачу данных из шкафа на рабочее место оператора.')
body('На каждом распределителе цифра 1 обозначает подвод воздуха, 2 и 4 — выводы к полостям цилиндра, 3 и 5 — выхлоп. Для каждой катушки Y1–Y6 выделен отдельный выход. Катушки Y5 и Y6 переключают один распределитель в противоположные положения и не включаются одновременно.')
body('Порядок чтения схемы можно проследить на примере снятия детали. В такте 13 по каналу 32 поступает команда Y5. Для перехода к такту 14 контроллер проверяет канал 12 (d22) и канал 13 (p12). Если оба сигнала равны единице, по каналу 34 выдаётся запрос YE1. Отвод детали разрешён при наличии сигнала e1 по каналу 14 и отсутствии e2 по каналу 15.')
end()
d.save(base.with_suffix('.docx'));cv.save()
from pypdf import PdfReader,PdfWriter,Transformation
from io import BytesIO
pdf=base.with_suffix('.pdf')
doc=PdfReader(BytesIO(pdf.read_bytes()))
sheet=PdfReader('K1620F3/drawings/kompas/A19_v5/K1620F3_A_A3.pdf').pages[0]
box=sheet.mediabox
scale=157/297
doc.pages[4].merge_transformed_page(sheet,Transformation().translate(-float(box.left),-float(box.bottom)).scale(scale).translate(34*mm,H-(20+420*scale)*mm))
writer=PdfWriter()
for p in doc.pages:writer.add_page(p)
writer.add_metadata({'/Title':title,'/Author':author})
writer.write(str(pdf))
