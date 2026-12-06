"""Exporto exactamente snapshot y preferencias; no genero llamadas API."""
import csv,io,json,re
from html import escape
from .comparison import rows,pros_cons

def csv_safe(value):
    text='' if value is None else str(value)
    return "'"+text if text.lstrip().startswith(('=','+','-','@')) or text[:1] in '\t\r\n' and text else text

def csv_bytes(result):
    output=io.StringIO();data=rows(result)
    writer=csv.DictWriter(output,fieldnames=list(data[0]) if data else [])
    writer.writeheader();writer.writerows({k:csv_safe(v) for k,v in row.items()} for row in data)
    return output.getvalue().encode('utf-8-sig')

def json_bytes(result,recommendation=None):
    return json.dumps({'comparison':result.model_dump(mode='json'),'recommendation':recommendation.model_dump(mode='json') if recommendation else None},ensure_ascii=False,indent=2).encode()

def filename(value):return re.sub(r'[^\w.-]+','_',value,flags=re.UNICODE)[:90] or 'comparacion'

def pdf_bytes(result,recommendation=None):
    from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,PageBreak
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    stream=io.BytesIO();doc=SimpleDocTemplate(stream,pagesize=A4,rightMargin=38,leftMargin=38,topMargin=38,bottomMargin=38)
    styles=getSampleStyleSheet();body=styles['BodyText'];story=[]
    def p(text,style=body):return Paragraph(escape(str(text)),style)
    story+=[p('Mi comparación documental de seguros de Autos V4',styles['Title']),p('Araceli Fradejas Muñoz'),p(result.created_at),p(result.question),p('Modo: '+result.mode),p('Corpus: '+result.corpus_version),Spacer(1,14)]
    registry={e.source_id:e for e in result.evidence_registry}
    for product in result.products:
        story+=[p(product.label,styles['Heading2']),p('Modalidad: '+product.modality_id+'; versión: '+product.version)]
        data=[[p('Criterio'),p('Estado / valor'),p('Condiciones y fuentes')]]
        for row in rows(result):
            if row['product_id']==product.product_id:
                data.append([p(row['criterio']),p(row['estado_texto']+' / '+str(row['valor'])+' '+str(row['unidad'] or '')),p(row['condiciones']+'; '+row['exclusiones']+'; '+row['evidence_ids'])])
        table=Table(data,colWidths=[125,135,259],repeatRows=1,hAlign='LEFT');table.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'TOP'),('BACKGROUND',(0,0),(-1,0),colors.HexColor('#E5F6F8')),('GRID',(0,0),(-1,-1),.3,colors.HexColor('#CBD5E1')),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7)]));story.extend([table,Spacer(1,12)])
        for group,entries in pros_cons(result)[product.product_id].items():
            for entry in entries:story.append(p(group+': '+entry['text']+'; '+', '.join(entry['evidence_ids'])))
    if recommendation:
        story+=[p('Mis prioridades y resultados',styles['Heading1']),p(recommendation.explanation)]
        for pref in recommendation.preferences:story.append(p(f'{pref.criterion_id}: peso {pref.weight}, obligatorio {pref.mandatory}, objetivo {pref.target}, condiciones confirmadas {pref.context_confirmed}'))
        for row in recommendation.ranking:story.append(p(f'{row.product_id}: {row.lower_score:.2f}–{row.upper_score:.2f}; {row.eligibility}; cobertura de evidencia {row.evidence_coverage:.1f} %'))
        story.append(p('Los intervalos expresan incertidumbre documental; no son probabilidades ni precios.'))
    story+=[PageBreak(),p('Mis evidencias',styles['Heading1'])]
    for ev in registry.values():story.extend([p(ev.source_id+'; '+ev.document_id+'; '+ev.modality_id+'; PDF '+str(ev.page_pdf)),p(ev.version),p(ev.excerpt),p(ev.source_url),Spacer(1,10)])
    story.append(p('Proyecto académico independiente, basado en documentación pública. No confirmo contratación individual ni sustituyo condiciones particulares. La coincidencia literal no certifica por sí sola el significado contractual.'))
    doc.build(story)
    return stream.getvalue()
