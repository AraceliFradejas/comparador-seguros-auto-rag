"""Obtengo una tabla y textos de pros/contras del snapshot; no pido otra interpretación al LLM."""
from .schemas import Status

LABELS={Status.INCLUDED:'Incluido',Status.CONDITIONAL:'Condicionado',Status.OPTIONAL:'Opcional',Status.EXCLUDED:'Excluido explícitamente',
        Status.UNKNOWN:'Sin evidencia suficiente',Status.CONFLICTING:'Fuentes en conflicto',Status.TECHNICAL_ERROR:'Incidencia técnica',Status.NOT_COMPARABLE:'No comparable'}

def rows(result):
    products={p.product_id:p for p in result.products};criteria={c.criterion_id:c for c in result.criteria}
    return [dict(product_id=c.product_id,producto=products[c.product_id].label,modalidad=c.modality_id,
        version=products[c.product_id].version,criterion_id=c.criterion_id,criterio=criteria[c.criterion_id].label,
        familia=criteria[c.criterion_id].family,estado=c.status.value,estado_texto=LABELS[c.status],valor=c.value,
        unidad=c.unit,condiciones='; '.join(c.conditions),exclusiones='; '.join(c.exclusions),
        evidence_ids=', '.join(c.evidence_ids),validacion=c.validation_status,explicacion=c.explanation) for c in result.cells]

def pros_cons(result):
    labels={c.criterion_id:c.label for c in result.criteria}
    output={p.product_id:{'ventajas':[],'limitaciones':[],'pendientes':[]} for p in result.products}
    for cell in result.cells:
        entry={'text':labels[cell.criterion_id]+': '+LABELS[cell.status], 'evidence_ids':cell.evidence_ids}
        group='ventajas' if cell.status==Status.INCLUDED else 'limitaciones' if cell.status in {Status.EXCLUDED,Status.CONDITIONAL,Status.OPTIONAL} else 'pendientes'
        output[cell.product_id][group].append(entry)
    return output
