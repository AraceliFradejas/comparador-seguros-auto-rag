"""Uso datos sintéticos rotulados para comprobar el motor, nunca como métricas del corpus real."""
from .schemas import Product,Criterion,Evidence,CoverageCell,ComparisonResult,Status

def example():
    criteria=tuple(Criterion(criterion_id=c,family='Ejemplo sintético',label=l,definition=l) for c,l in [('movilidad','Movilidad'),('asistencia','Asistencia'),('comodidad','Comodidad')])
    products=tuple(Product(product_id=p,label='Ejemplo '+p,version='Sintético v1',document_ids=(p,)) for p in ['A','B','C'])
    values={'A':[0,1,1],'B':[1,1,None],'C':[1,0,1]};cells=[];ev=[]
    for product in products:
        for criterion,value in zip(criteria,values[product.product_id]):
            key=product.product_id+criterion.criterion_id
            if value is not None:ev.append(Evidence(source_id=key,document_id=product.product_id,product_id=product.product_id,modality_id=product.modality_id,
                version='Sintético v1',page_pdf=1,excerpt='Texto sintético para comprobar únicamente las reglas del motor.',source_url='https://example.org/fixture',chunk_id=key,corpus_hash='synthetic-v1'))
            cells.append(CoverageCell(product_id=product.product_id,modality_id=product.modality_id,criterion_id=criterion.criterion_id,
                status=Status.UNKNOWN if value is None else Status.INCLUDED if value else Status.EXCLUDED,
                evidence_ids=() if value is None else (key,),validation_status='unverified' if value is None else 'literal_checked'))
    return ComparisonResult(query_id='synthetic-v1',question='Comparo un ejemplo sintético de seguros',criteria=criteria,products=products,cells=tuple(cells),evidence_registry=tuple(ev),corpus_version='synthetic-v1',created_at='2026-12-06T00:00:00Z',mode='SINTÉTICO — no representa aseguradoras')
