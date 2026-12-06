"""Calculo utilidad, restricciones e incertidumbre con la misma matriz validada."""
from .schemas import Status, Preference, Contribution, RankedProduct, RecommendationResult

UNCERTAIN={Status.UNKNOWN,Status.CONFLICTING,Status.TECHNICAL_ERROR,Status.NOT_COMPARABLE}
EPS=1e-8

def utility(cell, criterion, pref):
    if criterion.exploratory or cell.status in UNCERTAIN:
        return 0.,1.,'No dispongo de un hecho comparable acreditado'
    if cell.validation_status=='unverified':
        return 0.,1.,'La evidencia no ha superado validación literal'
    if cell.status==Status.EXCLUDED:return 0.,0.,'Exclusión explícita documentada'
    if cell.status==Status.CONDITIONAL or cell.conditions and cell.status!=Status.OPTIONAL:
        if pref.context_confirmed is False:return 0.,0.,'No se cumplen las condiciones confirmadas'
        if pref.context_confirmed is not True:return 0.,1.,'Falta confirmar las condiciones de la prestación'
    if cell.status==Status.OPTIONAL:
        if not pref.accept_optional:return 0.,1.,'Garantía opcional pendiente de aceptación; no conozco su precio'
        if cell.conditions and pref.context_confirmed is not True:return 0.,1.,'La opción tiene condiciones pendientes'
    if criterion.direction=='presence':return 1.,1.,'Prestación documentada bajo los supuestos indicados'
    if type(cell.value) not in (int,float) or cell.unit!=criterion.unit:return 0.,1.,'Valor o unidad no comparable'
    low,high=criterion.utility_min,criterion.utility_max
    score=max(0.,min(1.,(float(cell.value)-low)/(high-low)))
    if criterion.direction=='lower':score=1-score
    return score,score,'Utilidad lineal acotada con extremos explícitos; no depende del resto de marcas'

def requirement(cell, criterion, pref):
    l,u,reason=utility(cell,criterion,pref)
    if l!=u:return 'PENDING',reason
    if cell.status==Status.EXCLUDED or l==u==0 and criterion.direction=='presence':return 'INELIGIBLE',reason
    if pref.target is not None:
        if type(pref.target) in (float,int):
            if type(cell.value) not in (float,int) or cell.unit!=criterion.unit:return 'PENDING','Falta un valor comparable para el requisito'
            meets=cell.value>=pref.target if criterion.direction=='higher' else cell.value<=pref.target
        else:meets=cell.value==pref.target
        if not meets:return 'INELIGIBLE','No alcanza el requisito obligatorio'
    return 'ELIGIBLE','Requisito obligatorio acreditado'

def recommend(result, preferences):
    prefs=tuple(preferences)
    criteria={c.criterion_id:c for c in result.criteria}
    by_id={p.criterion_id:p for p in prefs}
    if len(by_id)!=len(prefs) or set(by_id)!=set(criteria):raise ValueError('Defino una preferencia por criterio')
    total=sum(p.weight for p in prefs)
    if not total:return RecommendationResult(query_id=result.query_id,preferences=prefs,ranking=(),winner=None,shortlist=(),explanation='No recomiendo con todos los pesos a cero')
    if any(c.status==Status.NOT_COMPARABLE and (by_id[c.criterion_id].weight or by_id[c.criterion_id].mandatory) for c in result.cells):
        return RecommendationResult(query_id=result.query_id,preferences=prefs,ranking=(),winner=None,shortlist=(),explanation='No produzco un ranking conjunto con criterios no equivalentes')
    rows=[]
    for product in result.products:
        cells={c.criterion_id:c for c in result.cells if c.product_id==product.product_id}
        contributions=[];states=[];reasons=[];covered=0
        for cid,criterion in criteria.items():
            cell,pref=cells[cid],by_id[cid]
            l,u,reason=utility(cell,criterion,pref)
            factor=100*pref.weight/total
            contributions.append(Contribution(criterion_id=cid,lower=l*factor,upper=u*factor,reason=reason,evidence_ids=cell.evidence_ids))
            if l==u:covered+=pref.weight
            if pref.mandatory:
                state,why=requirement(cell,criterion,pref);states.append(state)
                reasons.append(criterion.label+': '+why)
        eligible='INELIGIBLE' if 'INELIGIBLE' in states else 'PENDING' if 'PENDING' in states else 'ELIGIBLE'
        rows.append(RankedProduct(product_id=product.product_id,eligibility=eligible,
            lower_score=min(100,max(0,sum(c.lower for c in contributions))),upper_score=min(100,max(0,sum(c.upper for c in contributions))),
            evidence_coverage=100*covered/total,reasons=tuple(reasons),contributions=tuple(contributions)))
    rows.sort(key=lambda r:(-r.lower_score,r.product_id))
    eligible=[r for r in rows if r.eligibility=='ELIGIBLE']
    competitors=[r for r in rows if r.eligibility!='INELIGIBLE']
    winners=[r for r in eligible if all(r.product_id==k.product_id or r.lower_score>k.upper_score+EPS for k in competitors)]
    # Un único acreditado se identifica como tal; no lo declaro superior a lo que falta verificar.
    winner=winners[0].product_id if winners and len(competitors)>1 else None
    best=max((r.lower_score for r in eligible),default=None)
    shortlist=tuple(r.product_id for r in eligible if best is not None and r.upper_score+EPS>=best)
    explanation=('Identifico un ganador robusto bajo estas prioridades y hechos documentados' if winner else
        'No encuentro opciones con todos los requisitos acreditados' if not eligible else
        'Solo hay una opción acreditada; no demuestra superioridad frente a pendientes' if len(eligible)==1 else
        'Los intervalos se solapan o empatan: muestro alternativas sin declarar ganador')
    return RecommendationResult(query_id=result.query_id,preferences=prefs,ranking=tuple(rows),winner=winner,shortlist=shortlist,explanation=explanation)

def sensitivity(result, preferences, criterion_id):
    if criterion_id not in {p.criterion_id for p in preferences}:raise ValueError('Criterio desconocido')
    rows=[]
    for weight in range(6):
        prefs=[p.model_copy(update={'weight':weight}) if p.criterion_id==criterion_id else p for p in preferences]
        rec=recommend(result,prefs)
        for r in rec.ranking:rows.append({'weight':weight,**r.model_dump(mode='json'),'winner':rec.winner})
    return rows

def pareto(result, preferences, x, y):
    if x==y:raise ValueError('Selecciono dos criterios distintos')
    rec=recommend(result,preferences);eligible={r.product_id for r in rec.ranking if r.eligibility=='ELIGIBLE'}
    criteria={c.criterion_id:c for c in result.criteria};prefs={p.criterion_id:p for p in preferences}
    if x not in criteria or y not in criteria:raise ValueError('Criterio desconocido')
    points=[]
    for pid in eligible:
        cells={c.criterion_id:c for c in result.cells if c.product_id==pid}
        a,b=cells[x],cells[y]
        lx,ux,_=utility(a,criteria[x],prefs[x]);ly,uy,_=utility(b,criteria[y],prefs[y])
        if lx==ux and ly==uy and type(a.value) in (float,int) and type(b.value) in (float,int):
            points.append({'product_id':pid,'x':a.value,'y':b.value,'ux':lx,'uy':ly})
    return [dict(p,frontier=not any(q['ux']>=p['ux'] and q['uy']>=p['uy'] and (q['ux']>p['ux'] or q['uy']>p['uy']) for q in points)) for p in points]
