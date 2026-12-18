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
out=Path('K1620F3/documents/04_patents');out.mkdir(exist_ok=True)
base=out/'K1620F3_PZ_04'
d=Document();sec=d.sections[0]
sec.page_width=Mm(210);sec.page_height=Mm(297)
sec.left_margin=Mm(30);sec.right_margin=Mm(15);sec.top_margin=sec.bottom_margin=Mm(20)
sec.footer_distance=Mm(10);sec.different_first_page_header_footer=False
num=O('w:pgNumType');num.set(qn('w:start'),'23');sec._sectPr.append(num)
norm=d.styles['Normal'];norm.font.name='Times New Roman';norm.font.size=Pt(14)
norm.paragraph_format.space_after=Pt(0)
ft=sec.footer.paragraphs[0];ft.alignment=1
r=ft.add_run();r.font.size=Pt(12)
fld=O('w:fldSimple');fld.set(qn('w:instr'),'PAGE');ft._p.append(fld)
author='Жамилев Эльдар Русланович'
title='К1620Ф3. Подразделы Раздел 2. Патентный поиск'
d.core_properties.author=author;d.core_properties.title=title
cv=Canvas(str(base.with_suffix('.pdf')),pagesize=A4);cv.setTitle(title);cv.setAuthor(author)
X=30*mm;W=165*mm;H=A4[1]
def page(k):
 global y,first,pg
 if k>23:cv.showPage()
 cv.setFont('T',12);cv.drawCentredString(X+W/2,11*mm,str(k))
 y=20*mm;first=True;pg=k
def para(s,size=14,h=23,align='j',face='T',gap=0,left=0,indent=0):
 global y,first
 p=d.add_paragraph();fmt=p.paragraph_format
 fmt.page_break_before=first and pg>23;first=False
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
 if s.startswith('2') and face=='B':
  lvl=O('w:outlineLvl');lvl.set(qn('w:val'),'0' if s.startswith('2 ') else '1');p._p.get_or_add_pPr().append(lvl)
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
build=Path('K1620F3/build/pz04')
def pic(key,width,alt,rect=(0,0,1,1),space=4):
 global y,first
 f=build/(key+'.png')
 a,b,c,e=rect
 iw,ih=Image.open(f).size;w=width*mm;h=w*ih*(e-b)/iw/(c-a)
 p=d.add_paragraph();p.alignment=1
 pf=p.paragraph_format;pf.page_break_before=first and pg>23;first=False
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
 cv.drawImage(str(f),xx-w*a/(c-a),H-y-h*(1-b)/(e-b),w/(c-a),h/(e-b))
 cv.restoreState();y+=h+2
def sub(s,g=7):para(s,14,24,'l','B',g,12.5*mm)
def cap(s):para(s,13,19,'c','T',5)
import shutil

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

from docx.opc.constants import RELATIONSHIP_TYPE as RT
urls=["https://patentimages.storage.googleapis.com/02/9d/06/a4316d465adfd4/SU1549745A1.pdf","https://patentimages.storage.googleapis.com/a6/aa/8d/fbe6786c1658f7/SU1360967A1.pdf","https://patentimages.storage.googleapis.com/7a/08/c8/08a58414588b8b/SU880901A1.pdf"]
def source(i,txt):
 p=para(txt,11.5,17,'c')
 r=p.runs[0]
 link=O('w:hyperlink');url=urls[i-1]
 link.set(qn('r:id'),p.part.relate_to(url,RT.HYPERLINK,is_external=True))
 link.append(r._r);p._p.append(link)
 cv.linkURL(url,(X,H-y,X+W,H-y+17),relative=0)
page(23)
para('2 Патентный поиск',14,25,'c','B')
body('Для К1620Ф3 отобраны решения по трём узлам комплекса — поворотной головке, захватам и цепному накопителю.')
body('В базе Google Patents поиск вели по сочетаниям слов «манипулятор», «два захвата», «загрузка металлорежущего станка», «цепной магазин-накопитель». Изучены описания, формулы и чертежи трёх авторских свидетельств СССР. Нумерация позиций на рисунках 6–8 сохранена по оригиналам.')
sub('2.1 Поворотная головка с двумя захватами')
body('В манипуляторе В. Н. Борисова один захват снимает готовую деталь, а второй после поворота на 180° подводит заготовку к патрону. На рисунке 6 показаны рука 4, захватное устройство 5, заготовка 15, готовая деталь 17 и патрон 18.')
pic('f6',83,'Манипулятор, общий вид и установка заготовки в патрон')
cap('Рисунок 6 — Положение захватов при обслуживании станка')
source(1,'В. Н. Борисов. «Манипулятор». SU 1549745 A1, лист 3, фиг. 1 и 2.')
body('Вдоль оси патрона захваты могут смещаться на направляющих. Подпружиненные плунжеры компенсируют отклонение ширины заготовки. В К1620Ф3 при повороте C в такте 16 также заняты оба захвата. Осевой компенсатор в проекте не предусмотрен. Для выбора его хода нужны допуски на ширину заготовки и глубина посадки в патрон.')
end()
page(24)
sub('2.2 Захват заготовки в ограниченном пространстве',0)
body('В авторском свидетельстве SU 1360967 A1 В. Н. Борисов рассматривает загрузку станка заготовками типа валов и фланцев. При плотном размещении валов в магазине раскрытые губки могут задеть соседнюю заготовку. В конструкции предусмотрен механизм качания захватной головки.')
body('На рисунке 7 показаны зажимные элементы 14 и 15. Движение одного элемента передаётся другому через зубчатые венцы. Рычаги установлены на коромыслах. Такое устройство позволяет изменять положение зажимных элементов при подводе захвата к заготовке.')
pic('f7',78,'Зажимные элементы и механизм их перемещения')
cap('Рисунок 7 — Зажимные элементы захватной головки')
source(2,'В. Н. Борисов. «Устройство для загрузки металлорежущего станка».')
source(2,'SU 1360967 A1, лист 1, фиг. 6.')
body('Для К1620Ф3 критичны два положения. В такте 3 к занятому гнезду подходит раскрытый D1, а D2 удерживает готовую деталь. В такте 7 к тому же гнезду подходит D2, при этом в D1 уже находится заготовка. В обоих случаях требуется проверить зазор до соседних предметов для всей головки.')
body('Сигналы d11 и d21 подтверждают раскрытие губок, но по ним нельзя определить величину зазора. Для проверки нужны шаг гнёзд, размеры деталей и габариты раскрытых захватов. Механизм качания в схему К1620Ф3 не включён.')
end()
page(25)
sub('2.3 Цепной накопитель заготовок и деталей',0)
body('В цепном магазине-накопителе SU 880901 груз размещается на обеих ветвях цепного контура. На планках 3 закреплены оси 4 с роликами 5. Между соседними рядами роликов образуются каналы 9 для размещения изделий. Стрелками на рисунке 8 показано направление движения цепи.')
pic('f8',74,'Цепной магазин с грузонесущими планками и роликами')
cap('Рисунок 8 — Размещение изделий на ветвях цепного магазина')
source(3,'Б. И. Кузнецов, Э. В. Макаревич, А. В. Фильчиков.')
source(3,'«Цепной магазин-накопитель». SU 880901, лист 3, фиг. 2.')
body('В рассмотренном устройстве изделия поступают и выходят по разным лоткам. После заполнения канала привод перемещает цепи на один шаг. В К1620Ф3 робот выполняет обе операции в одном гнезде. Поэтому выдача следующей команды YF сразу после извлечения заготовки нарушила бы порядок обмена.')
body('В такте 2 контроллер проверяет новый фронт f3, фиксацию гнезда f1 и его занятость p21. После извлечения заготовки в такте 5 сигнал p21 снимается. Цепь остаётся неподвижной до укладки детали в такте 8 и выхода руки в такте 9. Следующий шаг выполняется только в новом цикле.')
end()
page(26)
sub('2.4 Сопоставление технических решений',0)
body('В таблице 7 приведены сведения о публикациях и их связь с узлами К1620Ф3. Индексы Международной патентной классификации (МПК) указаны по титульным листам описаний.')
tab('Таблица 7 — Результаты патентного поиска',[10,36,28,40,51],[
['№','Документ СССР и дата публикации','МПК','Название','Сопоставление с К1620Ф3'],
['1','SU 1549745 A1\n15.03.1990','B25J 11/00','Манипулятор','После поворота на 180° захваты меняются местами. В аналоге предусмотрена осевая податливость захватов.'],
['2','SU 1360967 A1\n23.12.1987','B23Q 7/04','Устройство для загрузки металлорежущего станка','Механизм качания облегчает подвод губок. В проекте зазоры проверяют для двух положений головки.'],
['3','SU 880901 A1\n15.11.1981','B65G 17/16','Цепной магазин-накопитель','В обоих случаях цепь движется по шагам. В проекте забор и укладка выполняются в одном гнезде.']],[3,4],10.5,33)
body('Ближе всего к принятой последовательности обмена у станка решение В. Н. Борисова по авторскому свидетельству SU 1549745. В обоих случаях робот несёт заготовку и готовую деталь одновременно. В К1620Ф3 перед разворотом головки колонна отводит деталь из патрона в положение B3.')
body('Для проверки компоновки нужны размеры захватов и гнёзд, глубина посадки заготовки и траектория отвода. По имеющимся данным можно сопоставить порядок действий механизмов. Численные значения зазоров и угла отвода требуют отдельного расчёта.')
body('Состав системы управления сохранён. Подачу цепи, поворот головки и передачу деталей описывают те же 38 сигналов и 22 такта, что и на листах А, Б и В.')
end()
d.save(base.with_suffix('.docx'));cv.save()

