"""Одна редактируемая записка с оглавлением и тремя приложениями.

Основа — разделы 01–04 с одинаковыми стилями, полями и колонтитулами.
В приложение Word входит изображение листа с разрешением 300 dpi.
Для печати используйте векторные PDF, для правки схем — исходные CDW.
"""

from copy import deepcopy
from io import BytesIO
from pathlib import Path
import tempfile
from docx import Document
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, RGBColor
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from assemble_review import AUTHOR, D, K, SHEETS, raster

PARTS = [
    "01_front/K1620F3_PZ_01_v2.docx",
    "02_sections/K1620F3_PZ_02_v2.docx",
    "03_sections/K1620F3_PZ_03_v2.docx",
    "04_patents/K1620F3_PZ_04.docx",
]


def include(doc, path):
    part = Document(path)
    assert len(part.sections) == 1
    assert doc.styles.element.xml == part.styles.element.xml
    body = doc._element.body
    part.paragraphs[0].paragraph_format.page_break_before = True
    for elem in part._element.body:
        if elem.tag == qn("w:sectPr"):
            continue
        block = deepcopy(elem)
        for obj in block.iter():
            for attr in (qn("r:embed"), qn("r:id")):
                if attr not in obj.attrib:
                    continue
                rel = part.part.rels[obj.get(attr)]
                if rel.reltype == RT.IMAGE:
                    rid, _ = doc.part.get_or_add_image(BytesIO(rel.target_part.blob))
                else:
                    assert rel.reltype == RT.HYPERLINK and rel.is_external
                    rid = doc.part.relate_to(rel.target_ref, RT.HYPERLINK, is_external=True)
                obj.set(attr, rid)
        body.insert(len(body) - 1, block)


def bookmark(p, index, name):
    start = OxmlElement("w:bookmarkStart")
    start.set(qn("w:id"), str(index))
    start.set(qn("w:name"), name)
    end = OxmlElement("w:bookmarkEnd")
    end.set(qn("w:id"), str(index))
    p._p.insert(1, start)
    p._p.append(end)


def link(toc, index, dest):
    # В оглавлении метка и номер страницы обновляются независимо.
    heading, number = toc.text.split("\t")
    key = f"K1620F3_{index:02d}"
    bookmark(dest, index, key)
    label, tail = toc.runs
    assert label.text == heading and tail.text == "\t" + number
    ref = OxmlElement("w:hyperlink")
    ref.set(qn("w:anchor"), key)
    label.font.color.rgb = RGBColor(0, 0, 0)
    label.font.underline = False
    ref.append(label._r)
    toc._p.insert(1, ref)
    tail.text = "\t"
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), f" PAGEREF {key} \\h ")
    digits = deepcopy(tail._r)
    digits.remove(digits.find(qn("w:tab")))
    val = OxmlElement("w:t")
    val.text = number
    digits.append(val)
    field.append(digits)
    toc._p.append(field)


def appendix(doc):
    sec = doc.add_section(WD_SECTION.NEW_PAGE)
    sec.page_width, sec.page_height = Mm(297), Mm(420)
    sec.left_margin = sec.right_margin = sec.top_margin = sec.bottom_margin = Mm(0)
    sec.header_distance = sec.footer_distance = Mm(0)
    sec.different_first_page_header_footer = False
    sec.footer.is_linked_to_previous = False
    # Новый раздел создаёт пустой абзац после последнего параграфа.
    br = doc.paragraphs[-1].paragraph_format
    br.space_after = br.space_before = Pt(0)
    br.line_spacing = Pt(1)
    out = {}
    with tempfile.TemporaryDirectory() as tmp:
        for i, (key, folder, title) in enumerate(SHEETS):
            name = "Приложение " + title
            p = doc.add_paragraph()
            pf = p.paragraph_format
            pf.page_break_before = bool(i)
            pf.left_indent = pf.first_line_indent = pf.right_indent = Mm(0)
            pf.space_after = pf.space_before = Pt(0)
            pf.line_spacing = Pt(1)
            pf.widow_control = False
            run = p.add_run()
            run.font.size = Pt(1)
            page = Path(tmp) / key
            raster(K / folder / f"K1620F3_{key}_A3.pdf", page, 4961)
            shape = run.add_picture(str(page.with_suffix(".png")), width=Mm(297), height=Mm(420))
            shape._inline.docPr.set("descr", name)
            # Привязка к листу позволяет сохранить печатный размер и рамку.
            shape_xml = shape._inline
            a = OxmlElement("wp:anchor")
            for attr, val in dict(
                distT=0,
                distB=0,
                distL=0,
                distR=0,
                simplePos=0,
                relativeHeight=i + 1,
                behindDoc=0,
                locked=0,
                layoutInCell=1,
                allowOverlap=1,
            ).items():
                a.set(attr, str(val))
            pos = OxmlElement("wp:simplePos")
            pos.set("x", "0")
            pos.set("y", "0")
            a.append(pos)
            for direction in ("H", "V"):
                side = OxmlElement("wp:position" + direction)
                side.set("relativeFrom", "page")
                off = OxmlElement("wp:posOffset")
                off.text = "0"
                side.append(off)
                a.append(side)
            a.append(shape_xml.find(qn("wp:extent")))
            margin = OxmlElement("wp:effectExtent")
            for k in "ltrb":
                margin.set(k, "0")
            a.append(margin)
            a.append(OxmlElement("wp:wrapNone"))
            for k in list(shape_xml):
                a.append(k)
            shape_xml.getparent().replace(shape_xml, a)
            out[name] = p
    return out


def main():
    doc = Document(D / PARTS[0])
    for f in PARTS[1:]:
        include(doc, D / f)
    toc = [p for p in doc.paragraphs if "\t" in p.text and p.text.split("\t")[-1].isdecimal()]
    assert len(toc) == 23
    headings = {p.text: p for p in doc.paragraphs}
    headings.update(appendix(doc))
    for j, p in enumerate(toc, 1):
        link(p, j, headings[p.text.split("\t")[0]])
    for n, prop in enumerate(doc._element.xpath("//wp:docPr"), 1):
        prop.set("id", str(n))
        prop.set("name", "Рисунок " + str(n))
    assert n == 12
    doc.core_properties.author = AUTHOR
    doc.core_properties.last_modified_by = AUTHOR
    doc.core_properties.title = "К1620Ф3. Пояснительная записка и приложения А–В"
    doc.core_properties.subject = "Автоматизация технологического комплекса. Задание № 7"
    doc.core_properties.comments = ""
    file = D / "K1620F3_review.docx"
    doc.save(file)
    print(file)


if __name__ == "__main__":
    main()
