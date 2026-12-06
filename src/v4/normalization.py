"""Conservo intentos rechazados y permito una sola reparación con las mismas evidencias."""
from .llm_adapter import extract
from .llm_adapter import Budget, Policy
import time
from .evidence_validator import validate_fact

def extract_validated(task,evidence,config,product,criterion,hits,version,prefix,**kwargs):
    # Comparto plazo y llamadas entre extracción y reparación también fuera de la UI.
    policy=kwargs.setdefault('policy',Policy())
    kwargs.setdefault('budget',Budget(policy.max_calls))
    kwargs.setdefault('start',kwargs.get('clock',time.monotonic)())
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
