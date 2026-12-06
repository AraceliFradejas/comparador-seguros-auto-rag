"""Compruebo identidad y literalidad; el significado contractual requiere revisión documental."""
import re
from urllib.parse import urlparse
from validacion_citas import normalize
from .schemas import Evidence, CoverageCell, Status

def quantity_supported(value,criterion,registry):
    """Exijo cantidad y unidad juntas, y base explícita; no certifico el significado."""
    number=re.escape(format(float(value),'g')).replace(r'\.',r'[.,]')
    unit=(criterion.unit or '').partition('/')[0]
    units={('money','EUR'):r'(?:euros?|eur|€)',
           ('distance','km'):r'(?:km|kil[oó]metros?)',
           ('duration','dias'):r'd[ií]as?',('duration','noches'):r'noches?'}
    suffix=units.get((criterion.kind,unit))
    if not suffix:return False
    pattern=r'(?<![\d.,])'+number+r'\s*'+suffix+r'(?!\w)'
    base=(criterion.unit or '').partition('/')[2]
    if base:pattern+=r'\s*(?:por|cada|/)\s*'+re.escape(normalize(base))+r'(?!\w)'
    for ev in registry:
        text=normalize(ev.excerpt)
        if not re.search(pattern,text,re.I):continue
        return True
    return False

def safe_url(url,allowed):
    parsed=urlparse(url)
    if parsed.scheme!='https' or parsed.username or parsed.password or url not in allowed:
        raise ValueError('No admito una URL fuera del catálogo de fuentes')
    return url

def validate_fact(fact,product,criterion,hits,version,prefix):
    if fact['criterion_id']!=criterion.criterion_id:raise ValueError('Criterio cruzado')
    lookup={f'E{i}':h for i,h in enumerate(hits,1)}
    registry=[]
    seen=set();counts={}
    for support in fact.get('supports',[]):
        key=support['source_id'];quote=support['excerpt']
        pair=(key,quote)
        if pair in seen:raise ValueError('No duplico el mismo extracto')
        seen.add(pair);counts[key]=counts.get(key,0)+1
        if key not in lookup:raise ValueError('Cita inventada')
        hit=lookup[key]
        if not 20<=len(quote)<=1500 or normalize(quote) not in normalize(hit['text']):raise ValueError('Extracto no literal')
        if hit['document_id'] not in product.document_ids:raise ValueError('Documento cruzado')
        origin=(hit.get('provenance') or [{}])[0]
        url=hit.get('source_url',origin.get('source',''))
        safe_url(url,{h.get('source_url',(h.get('provenance') or [{}])[0].get('source','')) for h in hits})
        source_id=prefix+key+(':'+str(counts[key]) if counts[key]>1 else '')
        registry.append(Evidence(source_id=source_id,document_id=hit['document_id'],product_id=product.product_id,
            modality_id=product.modality_id,version=str(hit.get('reference',product.version)),page_pdf=hit['page_pdf'],
            excerpt=quote,source_url=url,chunk_id=hit.get('chunk_id',f"{hit['document_id']}:p{hit['page_pdf']}"),corpus_hash=version))
    value=fact.get('value')
    unit=fact.get('unit')
    if criterion.kind in {'money','distance','duration'} and value is not None:
        if type(value) not in (int,float) or unit!=criterion.unit:raise ValueError('Unidad o valor no comparable')
        # La unidad y el número deben aparecer, sin confundir los límites de prestaciones diferentes.
        if not quantity_supported(value,criterion,registry):
            raise ValueError('No acredito cantidad, unidad y base en un mismo extracto')
    status=Status(fact['status'])
    if status==Status.INCLUDED and fact.get('conditions'):
        status=Status.CONDITIONAL
    # Para presencia comparo la prestación, no un importe accesorio elegido por el modelo.
    if criterion.kind=='boolean':value,unit=None,None
    if status in {Status.UNKNOWN,Status.TECHNICAL_ERROR} and fact.get('value') is not None:
        raise ValueError('No invento un valor para una ausencia o un error')
    return CoverageCell(product_id=product.product_id,modality_id=product.modality_id,criterion_id=criterion.criterion_id,
        status=status,value=value,unit=unit,conditions=tuple(fact.get('conditions',[])),exclusions=tuple(fact.get('exclusions',[])),
        evidence_ids=tuple(e.source_id for e in registry),explanation=fact.get('explanation',''),
        validation_status='literal_checked' if registry else 'unverified'),registry
