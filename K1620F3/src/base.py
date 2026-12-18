from docx import Document
from docx.shared import Mm, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH as TA
from docx.enum.table import WD_TABLE_ALIGNMENT,WD_CELL_VERTICAL_ALIGNMENT
from docx.opc.constants import RELATIONSHIP_TYPE as RT
def init(label):
 global d
 d=Document()
 s=d.sections[0]
 s.page_width=Mm(210);s.page_height=Mm(297)
 s.left_margin=Mm(27);s.right_margin=Mm(16);s.top_margin=Mm(21);s.bottom_margin=Mm(21);s.header_distance=Mm(10);s.footer_distance=Mm(10)
 st=d.styles['Normal'];st.font.name='Times New Roman';st.font.size=Pt(14);st.paragraph_format.line_spacing=1.21;st.paragraph_format.space_after=Pt(4)
 for i in [1,2,3]:
  st=d.styles['Heading '+str(i)];st.font.name='Times New Roman';st.font.size=Pt(16 if i==1 else 14);st.font.color.rgb=RGBColor.from_string('000000');st.font.bold=True;st.paragraph_format.space_before=Pt(6);st.paragraph_format.space_after=Pt(7);st.paragraph_format.line_spacing=1.07
 def small(p,t):
  p.paragraph_format.line_spacing=1;p.paragraph_format.space_after=Pt(0);r=p.add_run(t);r.font.size=Pt(9);r.font.name='Arial';r.font.color.rgb=RGBColor.from_string('444444')
 small(s.header.paragraphs[0],'ОмГТУ     /     АТП-242                                       К1620Ф3     •     '+label)
 f=s.footer.paragraphs[0];f.alignment=TA.RIGHT;small(f,'Задание № 7      /      ');fld=OxmlElement('w:fldSimple');fld.set(qn('w:instr'),'PAGE');f._p.append(fld)
 d.core_properties.author='АТП-242';d.core_properties.title=label+' — К1620Ф3'
 return d
def h(t,i=2,new=False):
 a=d.add_heading(t,i);a.paragraph_format.page_break_before=new
def p(t,sz=14):
 a=d.add_paragraph();a.alignment=TA.JUSTIFY;a.paragraph_format.first_line_indent=Mm(12.5);a.add_run(t).font.size=Pt(sz);return a
def link(t,id):
 a=d.add_paragraph();a.paragraph_format.line_spacing=1.12;a.paragraph_format.space_after=Pt(8)
 a.add_run(t+' ').font.size=Pt(12)
 b=OxmlElement('w:hyperlink');b.set(qn('r:id'),a.part.relate_to('https://patents.google.com/patent/'+id+'/ru',RT.HYPERLINK,is_external=True))
 r=OxmlElement('w:r');rp=OxmlElement('w:rPr')
 for k,v in [('u','single'),('color','184769'),('sz','24')]:
  e=OxmlElement('w:'+k);e.set(qn('w:val'),v);rp.append(e)
 r.append(rp);x=OxmlElement('w:t');x.text=id;r.append(x);b.append(r);a._p.append(b)
def tab(head,rows,widths,size=11):
 tb=d.add_table(rows=0,cols=len(widths));tb.style='Table Grid';tb.autofit=False;tb.alignment=WD_TABLE_ALIGNMENT.CENTER
 for col,w in zip(tb.columns,widths):col.width=Mm(w)
 for i,row in enumerate([head]+rows):
  rw=tb.add_row();pr=rw._tr.get_or_add_trPr();pr.append(OxmlElement('w:cantSplit'))
  if not i:pr.append(OxmlElement('w:tblHeader'))
  for j,(c,t,w) in enumerate(zip(rw.cells,row,widths)):
   c.width=Mm(w);c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
   if i==0:
    sh=OxmlElement('w:shd');sh.set(qn('w:fill'),'E9EEF2');c._tc.get_or_add_tcPr().append(sh)
   a=c.paragraphs[0];a.paragraph_format.line_spacing=1.04;a.paragraph_format.space_after=Pt(3);a.paragraph_format.space_before=Pt(3)
   if j==0 or i==0:a.alignment=TA.CENTER
   r=a.add_run(str(t));r.bold=(i==0);r.font.size=Pt(size)
