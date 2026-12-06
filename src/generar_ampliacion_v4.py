"""Añado mi fase V4 a las 46 páginas históricas de mi memoria canónica."""
import io,re,json,hashlib
from pathlib import Path
from html import escape
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Image,Table,TableStyle,PageBreak
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from pypdf import PdfReader,PdfWriter
ROOT=Path(__file__).resolve().parents[1]
PDF=ROOT/'docs/Memoria_Comparador_documental_seguros_auto_RAG_Araceli_Fradejas.pdf'

def build():
    styles=getSampleStyleSheet();styles.add(ParagraphStyle(name='BodyV4',fontName='Helvetica',fontSize=10.5,leading=15,spaceAfter=9))
    styles.add(ParagraphStyle(name='Caption',fontName='Helvetica-Oblique',fontSize=9,leading=12,spaceAfter=12))
    styles['Heading1'].textColor=colors.HexColor('#142C46');styles['Heading2'].keepWithNext=True;styles['BodyV4'].allowWidows=0
    styles['Heading2'].textColor=colors.HexColor('#087E82')
    story=[];lines=(ROOT/'docs/memoria_comparador_rag.md').read_text().split('## Anexo G.',1)[1].splitlines();i=0
    story.append(Paragraph('Anexo G. '+escape(lines[0]),styles['Heading1']));i=1
    def par(s):return Paragraph(escape(s).replace('`',''),styles['BodyV4'])
    while i<len(lines):
        line=lines[i].strip()
        if not line:i+=1;continue
        if line.startswith('### '):story.append(Paragraph(escape(line[4:]),styles['Heading2']))
        elif line.startswith('!['):
            m=re.match(r'!\[([^\]]+)\]\(([^)]+)\)',line);img=Image(str(ROOT/'docs'/m[2]));scale=min(475/img.imageWidth,345/img.imageHeight);img.drawWidth=img.imageWidth*scale;img.drawHeight=img.imageHeight*scale;story.extend([Spacer(1,8),img,Paragraph(escape(m[1]),styles['Caption']),Spacer(1,12)])
        elif line.startswith('|'):
            rows=[]
            while i<len(lines) and lines[i].strip().startswith('|'):
                cells=[x.strip() for x in lines[i].strip().strip('|').split('|')]
                if not all(re.fullmatch(r':?-+:?',x) for x in cells):rows.append([par(x) for x in cells])
                i+=1
            table=Table(rows,colWidths=[475/len(rows[0])]*len(rows[0]),repeatRows=1);table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#E6F3F4')),('VALIGN',(0,0),(-1,-1),'TOP'),('GRID',(0,0),(-1,-1),.5,colors.HexColor('#CBD5E1')),('LEFTPADDING',(0,0),(-1,-1),8),('RIGHTPADDING',(0,0),(-1,-1),8)]));story.extend([table,Spacer(1,12)]);continue
        elif line.startswith('- '):story.append(Paragraph('• '+escape(line[2:]),styles['BodyV4']))
        else:story.append(par(line))
        i+=1
    def footer(canvas,doc):
        canvas.setFont('Helvetica',9);canvas.setFillColor(colors.HexColor('#53677D'));canvas.drawRightString(530,30,'Araceli Fradejas Muñoz · '+str(46+doc.page))
    buf=io.BytesIO();SimpleDocTemplate(buf,pagesize=(612,792),leftMargin=68,rightMargin=68,topMargin=46,bottomMargin=50,title='Comparador documental de seguros de autos mediante RAG',author='Araceli Fradejas Muñoz').build(story,onFirstPage=footer,onLaterPages=footer)
    original=PdfReader(PDF);writer=PdfWriter()
    for page in original.pages[:46]:writer.add_page(page)
    for page in PdfReader(buf).pages:writer.add_page(page)
    writer.add_metadata({'/Author':'Araceli Fradejas Muñoz','/Title':'Comparador documental de seguros de autos mediante RAG','/Subject':'Memoria histórica y ampliación V4 de comparación visual - 6 de diciembre de 2026'})
    with PDF.open('wb') as f:writer.write(f)
    report={'author':'Araceli Fradejas Muñoz','date':'2026-12-06','pages':len(writer.pages),'historical_pages_preserved':46,'sha256':hashlib.sha256(PDF.read_bytes()).hexdigest(),'source':'docs/memoria_comparador_rag.md','note':'Mantengo una sola memoria PDF con Anexo G. Los guiones audiovisuales y Word quedan fuera del repositorio.'}
    (ROOT/'docs/publicacion_memoria.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print(report)
if __name__=='__main__':build()
