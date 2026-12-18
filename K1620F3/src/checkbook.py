from model import *
import xlsxwriter as xl
from xlsxwriter.utility import xl_col_to_name as col
w=xl.Workbook('../out/K1620F3_signals.xlsx')
def fmt(**kw):return w.add_format(dict(font_name='Calibri',font_size=11,valign='vcenter',**kw))
top=w.add_format(dict(font_name='Calibri',font_size=16,bold=1,font_color='white',bg_color='#163449',valign='vcenter',indent=1))
hint=fmt(font_color='#203746',bg_color='#E9F1F4',indent=1,text_wrap=True)
hd=fmt(bold=True,bg_color='#156760',font_color='white',align='center',text_wrap=True)
ok=fmt(bg_color='#D9F0E7',font_color='#0D5249',align='center',bold=True)
red=fmt(bg_color='#F9DCD1',font_color='#932000',bold=True)
cell=[fmt(bg_color=c,text_wrap=True,indent=1) for c in ['#F1F5F7','#FFFFFF']]
mid=[fmt(bg_color=c,text_wrap=True,align='center') for c in ['#F1F5F7','#FFFFFF']]
digit=[fmt(bg_color=c,align='center',font_color='#1355A2') for c in ['#F1F5F7','#FFFFFF']]
activein=fmt(bg_color='#C9E6FE',bold=True,font_color='#124A80')
activeout=fmt(bg_color='#C4E9DC',bold=True,font_color='#004D40')
def setup(s,ws,title,desc,cols,h=33):
 s.hide_gridlines(2);s.set_landscape();s.set_paper(8);s.fit_to_pages(1,1);s.set_margins(.26,.26,.45,.45);s.set_footer('&LК1620Ф3   /   АТП-242&R&P')
 for i,v in enumerate(ws):s.set_column(i,i,v)
 e=len(ws)-1
 s.merge_range(0,0,0,e,title,top);s.set_row(0,34)
 s.merge_range(1,0,1,e,desc,hint);s.set_row(1,h)
 s.write_row(2,0,cols,hd);s.set_row(2,32);s.set_zoom(85)
def fault(s,a):
 s.conditional_format(a,dict(type='text',criteria='containing',value='Проверить',format=red))
sm=w.add_worksheet('Такты');s=w.add_worksheet('Сигналы');mp=w.add_worksheet('Каналы')
setup(sm,[8,11,18,57,23,17,17,17],'К1620Ф3     /     Проверка 22 тактов','Графы F–H вычисляются по листу «Сигналы». F проверяет условие перехода, G — согласованность конечных положений и удержания, H — совпадение с эталонной трассой. Изменения одного такта автоматически не переносятся на следующий.',['Такт','Узел','Команда','Действие','Условие','Переход','Контроль','Эталон'],40)
sm.freeze_panes(3,3);sm.autofilter('A3:H25')
setup(s,[7,12,10]+[5.6]*23+[16],'К1620Ф3     /     Матрица состояний','Входы фиксируются на границе такта, выходы — во время его выполнения. Синие ячейки можно менять (0 или 1). Для проверки снятия детали измените p12 в такте 13 с 1 на 0 и откройте «Такты». Графа S0 сравнивает начало с концом.', ['№','Сигнал','Узел','0']+list(range(1,23))+['S0'],36)
s.freeze_panes(3,4)
setup(mp,[8,13,13,14,18,66],'К1620Ф3     /     Реестр каналов','Номера соответствуют листу А. Команды приводов и подтверждения от ЧПУ заданы логически. Физические адреса не присвоены.', ['№','Тег','Узел','Тип','Интерфейс','Назначение'])
mp.freeze_panes(3,2);mp.autofilter('A3:F41')
rmap={k:i+4 for i,(k,_,_) in enumerate(channels)}
for i,(k,g,text) in enumerate(channels):
 r=3+i;s.set_row(r,18);mp.set_row(r,20)
 for a,v in enumerate([i+1,k,g,'Вход' if i<22 else 'Выход',kind(i+1),text]):
  mp.write(r,a,v,cell[i%2] if a==5 else mid[i%2])
  if a<3:s.write(r,a,v,mid[i%2])
 for t in range(23):
  v=int(k in (states[t] if i<22 else outputs(t)))
  s.write_number(r,t+3,v,digit[i%2] if t and i<22 else mid[i%2])
 s.write_formula(r,26,f'=IF(D{r+1}=Z{r+1},"Да","Проверить")',ok,'Да')
s.data_validation('E4:Z25',dict(validate='list',source=['0','1']))
for a,f in [('D4:Z25',activein),('D26:Z41',activeout)]:
 s.conditional_format(a,dict(type='cell',criteria='==',value=1,format=f))
fault(s,'AA4:AA41');fault(sm,'F4:H25')
for t,(a,cmd,c,descr,ch) in enumerate(steps,1):
 r=t+2;sm.set_row(r,42)
 for j,v in enumerate([t,a,active(t),descr,cond(c)]):sm.write(r,j,v,cell[t%2] if j==3 else mid[t%2])
 def ref(k,p=0):return "'Сигналы'!"+col(t+3-p)+str(rmap[k])
 def checklist(items):return '=IF(AND('+','.join(items)+'),"Да","Проверить")'
 tests=[]
 for tok in c.split():
  k=tok.lstrip('^!');tests.append(ref(k)+'='+('0' if tok.startswith('!') else '1'))
  if tok.startswith('^'):tests.append(ref(k,1)+'=0')
 sm.write_formula(r,5,checklist(tests),ok,'Да')
 control=['+'.join(ref(k) for k in q.split())+'=1' for q in ['a1 a2','b1 b2 b3','c1 c2','d11 d12','d21 d22','e1 e2']]
 if 10<=t<=21:control.extend([ref(k)+'=1' for k in ('m1','m3')])
 if 4<=t<=18:control.extend([ref(k)+'=1' for k in ('d12','p11')])
 if t<=7 or t>=13:control.extend([ref(k)+'=1' for k in ('d22','p12')])
 if t in (11,21):control.append(ref('a1',1)+'=1')
 if t in (15,16,17):control.extend([ref(k,1)+'=1' for k in ['a2','e1','d22','p12','d12','p11']])
 if t==19:control.append(ref('e2',1)+'=1')
 if t==14:control.extend([ref(k,1)+'=1' for k in ['d22','p12']])
 if t==2:control.extend([ref(k,1)+'=1' for k in ['m5','a1','b1']])
 sm.write_formula(r,6,checklist(control),ok,'Да')
 sm.write_formula(r,7,checklist([ref(k)+'='+str(int(k in (states[t]|outputs(t)))) for k in rmap]),ok,'Да')
sm.merge_range('A27:H27','Контроль границы цикла    /    исходные уровни 0 и состояние после такта 22',hd)
sm.set_row(26,24);sm.set_row(27,30)
sm.merge_range('A28:E28','Все 38 каналов вернулись к исходным значениям',hint)
sm.merge_range('F28:H28','',ok);sm.write_formula('F28','=IF(COUNTIF(\'Сигналы\'!AA4:AA41,"Да")=38,"Да","Проверить")',ok,'Да');fault(sm,'F28:H28')
w.close()
