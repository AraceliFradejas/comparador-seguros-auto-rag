"""Conservo intentos rechazados y permito una sola reparación con las mismas evidencias."""
from .llm_adapter import extract
from .evidence_validator import validate_fact

def extract_validated(task,evidence,config,product,criterion,hits,version,prefix,**kwargs):
    logs=[];rejections=[]
    for attempt in range(2):
        request=dict(task)
        if rejections:
            request['repair']={'reason':'La salida anterior no supera mi validación de identidad, literalidad o unidad. Devuelvo una sola corrección con las mismas fuentes; no invento respaldo. Si no puedo, uso UNKNOWN.',
                               'previous':rejections[-1]}
        fact,telemetry=extract(request,evidence,config,**kwargs)
        logs.extend(telemetry)
        if fact is None:return None,(),logs,rejections
        try:
            cell,registry=validate_fact(fact,product,criterion,hits,version,prefix)
            return cell,registry,logs,rejections
        except (ValueError,TypeError,KeyError):
            rejections.append(fact)
    return None,(),logs,rejections
