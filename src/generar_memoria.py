"""Compongo mi memoria RAG. Adapto mi generador del primer TFM, de Araceli Fradejas Muñoz.

Necesito python-docx y Pillow. Verifico el documento renderizado antes de entregarlo.
"""
import argparse
import json
from pathlib import Path
import re

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


def clean(text):
    return re.sub(r'`([^`]+)`', r'\1', re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text))


def table(doc, rows, widths=None, size=10):
    tab = doc.add_table(rows=0, cols=len(rows[0]))
    tab.alignment = WD_TABLE_ALIGNMENT.CENTER
    tab.autofit = False
    if widths is None:
        widths = [6.9 / len(rows[0])] * len(rows[0])
    for column, width in zip(tab.columns, widths):
        column.width = Inches(width)
    for i, values in enumerate(rows):
        row = tab.add_row()
        props = row._tr.get_or_add_trPr()
        no_split = OxmlElement('w:cantSplit')
        props.append(no_split)
        if i == 0:
            props.append(OxmlElement('w:tblHeader'))
        for j, (cell, value) in enumerate(zip(row.cells, values)):
            cell.width = Inches(widths[j])
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            tcpr = cell._tc.get_or_add_tcPr()
            borders = OxmlElement('w:tcBorders')
            for edge in ['top', 'left', 'bottom', 'right']:
                border = OxmlElement('w:' + edge)
                for key, val in [('val', 'single'), ('sz', '5'), ('color', 'D9D9D9')]:
                    border.set(qn('w:' + key), val)
                borders.append(border)
            tcpr.append(borders)
            margins = OxmlElement('w:tcMar')
            for side in ['top', 'left', 'bottom', 'right']:
                item = OxmlElement('w:' + side)
                item.set(qn('w:w'), '55' if side in ['top', 'bottom'] else '85')
                item.set(qn('w:type'), 'dxa')
                margins.append(item)
            tcpr.append(margins)
            fill = OxmlElement('w:shd')
            fill.set(qn('w:fill'), '24476A' if i == 0 else ('F0F4F7' if i % 2 == 0 else 'FFFFFF'))
            tcpr.append(fill)
            para = cell.paragraphs[0]
            para.paragraph_format.space_after = Pt(2)
            para.paragraph_format.space_before = Pt(2)
            para.paragraph_format.line_spacing = 1.05
            para.alignment = WD_ALIGN_PARAGRAPH.LEFT if j == 0 else WD_ALIGN_PARAGRAPH.CENTER
            run = para.add_run(clean(str(value)))
            run.font.size = Pt(size)
            run.font.bold = i == 0
            run.font.color.rgb = RGBColor.from_string('FFFFFF' if i == 0 else '000000')
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return tab


def number(value, decimals=3):
    return f'{value:,.{decimals}f}'.replace(',', 'X').replace('.', ',').replace('X', '.')


def picture(doc, path, caption):
    width, height = Image.open(path).size
    physical_width = min(6.9, 5.7 * width / height)
    if path.name in ['linea_directa_complementarias_p06_detalle.png', 'linea_directa_complementarias_p07_detalle.png']:
        physical_width = min(physical_width, 3.2)
    para = doc.add_paragraph()
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    para.paragraph_format.keep_with_next = True
    run = para.add_run()
    inline = run.add_picture(str(path), width=Inches(physical_width))
    inline._inline.docPr.set('descr', caption)
    cap = doc.add_paragraph(caption, style='Caption')
    cap.paragraph_format.space_after = Pt(10)


def colab_detail(doc, name):
    """Amplío un área mediante recorte nativo de Word; conservo el PNG original."""
    choices = {
        'evaluacion': ('colab_evaluacion_registrada.png', (280, 1430, 2010, 2010), 'Detalle de Colab: 15/16 páginas de referencia y 4/4 abstenciones en el test registrado, sin nuevas llamadas API.'),
        'corpus': ('colab_portabilidad_corpus.png', (300, 1140, 1820, 1320), 'Detalle de Colab: 812 fragmentos con Poppler 24.02.0; el control de identidad del corpus devuelve False.'),
    }
    filename, bounds, caption = choices[name]
    path = ROOT / 'docs/evidencias/cierre_2026_12_05' / filename
    width, height = Image.open(path).size
    left, top, right, bottom = bounds
    visible_width, visible_height = right-left, bottom-top
    para = doc.add_paragraph()
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    para.paragraph_format.keep_with_next = True
    shape = para.add_run().add_picture(str(path), width=Inches(6.9), height=Inches(6.9*visible_height/visible_width))
    fill = shape._inline.xpath('.//pic:blipFill')[0]
    crop = OxmlElement('a:srcRect')
    for key, value in [('l',left/width),('t',top/height),('r',1-right/width),('b',1-bottom/height)]:
        crop.set(key,str(round(value*100000)))
    fill.insert(1,crop)
    shape._inline.docPr.set('descr',caption)
    doc.add_paragraph(caption,style='Caption')


def add_link(doc, label, url):
    para = doc.add_paragraph()
    para.paragraph_format.space_after = Pt(2)
    relation = doc.part.relate_to(url, 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink', is_external=True)
    link = OxmlElement('w:hyperlink')
    link.set(qn('r:id'), relation)
    run = OxmlElement('w:r')
    props = OxmlElement('w:rPr')
    color = OxmlElement('w:color')
    color.set(qn('w:val'), '24476A')
    props.append(color)
    run.append(props)
    text = OxmlElement('w:t')
    text.text = label
    run.append(text)
    link.append(run)
    para._p.append(link)


def prose(doc, text, bullet=False):
    """Compongo texto o una viñeta nativa y conservo el énfasis del Markdown."""
    para = doc.add_paragraph(style='List Bullet' if bullet else 'Normal')
    para.paragraph_format.keep_together = bullet
    para.paragraph_format.keep_with_next = text.rstrip().endswith(':')
    for part in re.split(r'(\*\*.*?\*\*)', text):
        if not part:
            continue
        bold = part.startswith('**') and part.endswith('**')
        run = para.add_run(clean(part[2:-2] if bold else part))
        run.bold = bold
    return para


def build(output):
    doc = Document()
    section = doc.sections[0]
    section.page_width, section.page_height = Inches(8.5), Inches(11)
    section.top_margin, section.bottom_margin = Inches(.72), Inches(.72)
    section.left_margin, section.right_margin = Inches(.8), Inches(.8)
    normal = doc.styles['Normal']
    normal.font.name = 'Arial'
    normal.font.size = Pt(11)
    normal.font.color.rgb = RGBColor(0, 0, 0)
    normal.paragraph_format.line_spacing = 1.12
    normal.paragraph_format.space_after = Pt(6)
    for name, size in [('Title', 22), ('Subtitle', 12), ('Heading 1', 15), ('Heading 2', 12), ('Caption', 10)]:
        style = doc.styles[name]
        style.font.name = 'Arial'
        style.font.size = Pt(size)
        style.font.color.rgb = RGBColor(0, 0, 0)
        style.paragraph_format.space_before = Pt(12 if 'Heading' in name else 0)
        style.paragraph_format.space_after = Pt(7)
        if name.startswith('Heading'):
            style.paragraph_format.keep_with_next = True
    bullet_style = doc.styles['List Bullet']
    bullet_style.font.name = 'Arial'
    bullet_style.font.size = Pt(11)
    bullet_style.paragraph_format.left_indent = Inches(.22)
    bullet_style.paragraph_format.first_line_indent = Inches(-.15)
    bullet_style.paragraph_format.line_spacing = 1.12
    bullet_style.paragraph_format.space_before = Pt(0)
    bullet_style.paragraph_format.space_after = Pt(4)
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = footer.add_run('Araceli Fradejas Muñoz, ')
    run.font.size = Pt(9)
    field = OxmlElement('w:fldSimple')
    field.set(qn('w:instr'), 'PAGE')
    footer._p.append(field)
    doc.core_properties.author = 'Araceli Fradejas Muñoz'
    doc.core_properties.last_modified_by = 'Araceli Fradejas Muñoz'
    doc.core_properties.title = 'Comparador documental de seguros de autos mediante RAG'
    lines = (ROOT / 'docs/memoria_comparador_rag.md').read_text().splitlines()
    i = 0
    while i < len(lines):
        line=lines[i].strip()
        if not line:
            i+=1
            continue
        if line.startswith('# '):
            doc.add_paragraph(line[2:],style='Title')
        elif line.startswith('## '):
            heading=doc.add_heading(line[3:],level=1)
            if line.startswith(("## Anexo B.", "## Anexo D.", "## Anexo E.", "## 13.", "## 15.", "## 16.")): heading.paragraph_format.page_break_before=True
        elif line.startswith('### '):
            heading=doc.add_heading(line[4:],level=2)
            if line in ["### Control del corpus extraído", "### Comprobación pública de la prestación corregida"]: heading.paragraph_format.page_break_before=True
        elif line.startswith('<!-- detalle-colab:'):
            colab_detail(doc,line.split(':')[1].split()[0])
        elif line=='<!-- pagebreak -->':
            doc.add_page_break()
        elif line.startswith('!['):
            match=re.match(r'!\[([^\]]+)\]\(([^)]+)\)',line)
            picture(doc,ROOT/'docs'/match[2],match[1])
        elif line.startswith('- '):
            para = prose(doc, line[2:], bullet=True)
            para.paragraph_format.keep_with_next = i + 1 < len(lines) and lines[i + 1].strip().startswith('- ')
        elif line.startswith('|'):
            rows=[]
            while i<len(lines) and lines[i].strip().startswith('|'):
                cells=[x.strip() for x in lines[i].strip().strip('|').split('|')]
                if not all(re.match(r'^:?-+:?$',x) for x in cells):rows.append(cells)
                i+=1
            widths=[2.5,2.4,2.0] if len(rows[0])==3 else None
            table(doc,rows,widths,size=10)
            continue
        elif line.startswith('['):
            match=re.match(r'\[([^\]]+)\]\(([^)]+)\)',line)
            if match:add_link(doc,match[1],match[2])
            else:prose(doc, line)
        else:
            prose(doc, line)
        i+=1
    for element in list(doc.styles.element.iter(qn('w:pBdr'))) + list(doc._element.iter(qn('w:pBdr'))):
        element.getparent().remove(element)
    output.parent.mkdir(parents=True,exist_ok=True)
    doc.save(output)
    print(output)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=ROOT.parent/'output/memorias_editables/Memoria_Comparador_documental_seguros_auto_RAG_Araceli_Fradejas.docx')
    args=parser.parse_args()
    build(args.output)
