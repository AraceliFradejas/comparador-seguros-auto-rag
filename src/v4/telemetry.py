"""Acoto mi benchmark a un presupuesto monetario con tarifas fechadas y reserva conservadora."""
import json,threading
from pathlib import Path
from .llm_adapter import SYSTEM,Failure,transport

TARIFFS={
 'gpt-6-luna':{'input':.10,'output':.50,'date':'2026-12-06','source':'https://developers.openai.com/api/docs/models/gpt-6-luna'},
 'gemini-3.5-flash-lite':{'input':.30,'output':2.50,'date':'2026-12-06','source':'https://ai.google.dev/gemini-api/docs/pricing'}
}

class PaidBudget:
    def __init__(self,path,limit=10.):
        self.path=Path(path);self.limit=limit;self.lock=threading.Lock()
        self.data=json.loads(self.path.read_text()) if self.path.exists() else {'limit_usd':limit,'reserved_usd':0.,'calls':0,'estimated_known_usd':0.,'unknown_usage_calls':0,'tariffs':TARIFFS}
    def call(self,provider,question,evidence,config,timeout,output_tokens):
        model=config.get('OPENAI_MODEL' if provider=='openai' else 'GEMINI_MODEL')
        if model not in TARIFFS:raise Failure('tarifa_no_verificada')
        tariff=TARIFFS[model]
        # Un token no supera el número de bytes UTF-8 de su entrada textual: reservo con margen.
        bound=len((SYSTEM+json.dumps({'tarea':question,'evidencias':evidence},ensure_ascii=False)).encode('utf-8'))+2048
        ceiling=(bound*tariff['input']+output_tokens*tariff['output'])/1e6*1.25
        with self.lock:
            if self.data['reserved_usd']+ceiling>self.limit:raise Failure('presupuesto_usd_agotado')
            self.data['reserved_usd']+=ceiling;self.data['calls']+=1
            self.path.parent.mkdir(parents=True,exist_ok=True);self.path.write_text(json.dumps(self.data,indent=2))
        try:result,meta=transport(provider,question,evidence,config,timeout,output_tokens)
        except Failure:
            with self.lock:
                self.data['unknown_usage_calls']+=1
                self.path.write_text(json.dumps(self.data,indent=2))
            raise
        known=None
        if meta.get('tokens_in') is not None and meta.get('tokens_out') is not None:
            known=(meta['tokens_in']*tariff['input']+meta['tokens_out']*tariff['output'])/1e6
        with self.lock:
            if known is None:self.data['unknown_usage_calls']+=1
            else:self.data['estimated_known_usd']+=known
            self.path.write_text(json.dumps(self.data,indent=2))
        return result,dict(meta,cost_estimated_usd=known,tariff_date=tariff['date'])
