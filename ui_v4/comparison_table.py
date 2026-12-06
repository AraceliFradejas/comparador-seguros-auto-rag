"""Presento mi comparación con indicadores legibles y marcas de procedencia pública."""
import base64,json
from html import escape
from pathlib import Path
from v4.schemas import Status
ROOT=Path(__file__).resolve().parents[1]

def indicator(cell):
    if cell.status in {Status.CONFLICTING,Status.TECHNICAL_ERROR,Status.NOT_COMPARABLE,Status.UNKNOWN}:
        return 'neutral','● Por confirmar'
    if cell.validation_status=='unverified':return 'neutral','● Por confirmar'
    if cell.status==Status.EXCLUDED:return 'no','● No incluido'
    if cell.status==Status.OPTIONAL:return 'conditional','● Opcional'
    if cell.status==Status.CONDITIONAL or cell.conditions:return 'conditional','● Con condiciones'
    return 'yes','● Sí, incluido'

def logo_html(product_id):
    records=json.loads((ROOT/'assets/logos/sources.json').read_text())['logos']
    record=next((x for x in records if x['product_id']==product_id),None)
    if not record:return ''
    path=ROOT/'assets/logos'/record['file']
    mime='image/svg+xml' if path.suffix=='.svg' else 'image/png'
    src='data:'+mime+';base64,'+base64.b64encode(path.read_bytes()).decode()
    return '<img class="company-logo" src="'+src+'" alt="'+escape(record['label'],quote=True)+'">'

def brand_strip(products):
    return '<div class="company-strip">'+''.join('<div class="company-card">'+logo_html(p.product_id)+'<span>'+escape(p.label)+'</span></div>' for p in products)+'</div>'

def traffic_table(result):
    cells={(c.product_id,c.criterion_id):c for c in result.cells}
    heads='<th scope="col">Cobertura</th>'+''.join('<th scope="col">'+logo_html(p.product_id)+'<span>'+escape(p.label)+'</span></th>' for p in result.products)
    body=[]
    for criterion in result.criteria:
        row='<th scope="row">'+escape(criterion.label)+'</th>'
        for product in result.products:
            cell=cells[product.product_id,criterion.criterion_id]
            css,label=indicator(cell)
            title=' · '.join([cell.status.value,cell.explanation,*cell.conditions,*cell.exclusions])
            value=''
            if cell.value is not None and not isinstance(cell.value,bool) and cell.status not in {Status.UNKNOWN,Status.TECHNICAL_ERROR,Status.CONFLICTING,Status.NOT_COMPARABLE}:
                value='<small>'+escape(str(cell.value)+' '+str(cell.unit or ''))+'</small>'
            row+='<td title="'+escape(title,quote=True)+'"><span class="traffic '+css+'">'+label+'</span>'+value+'</td>'
        body.append('<tr>'+row+'</tr>')
    return '<div class="comparison-scroll"><table class="traffic-table"><caption>Mi comparación de coberturas documentadas</caption><thead><tr>'+heads+'</tr></thead><tbody>'+''.join(body)+'</tbody></table></div>'
