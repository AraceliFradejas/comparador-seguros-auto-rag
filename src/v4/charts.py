"""Creo gráficos del snapshot; los desconocidos conservan huecos o intervalos, nunca ceros implícitos."""
from collections import Counter
import plotly.graph_objects as go
from .schemas import Status
from .comparison import rows,LABELS
from .scoring import recommend,sensitivity,utility,pareto

COLORS=['#087E82','#E4B247','#7274C4','#C45D5D','#ABB8C5','#AD6AAB','#3F5877','#D3BBA0']

def finish(fig,title,y=None):
    fig.update_layout(title=title,template='plotly_white',font_color='#142C46',paper_bgcolor='white',margin=dict(l=25,r=25,t=65,b=40),legend_title_text='')
    if y:fig.update_yaxes(title=y)
    return fig

def build_heatmap_figure(result,preferences=None,family=None):
    criteria=[c for c in result.criteria if not family or c.family==family]
    cells={(c.product_id,c.criterion_id):c for c in result.cells};states=list(Status)
    z=[];hover=[]
    registry={e.source_id:e for e in result.evidence_registry}
    for criterion in criteria:
        z.append([states.index(cells[p.product_id,criterion.criterion_id].status) for p in result.products])
        hover.append([LABELS[(c:=cells[p.product_id,criterion.criterion_id]).status]+'<br>'+str(c.value)+' '+str(c.unit or '')+'<br>'+ '; '.join(c.conditions)+'<br>'+', '.join('PDF '+str(registry[i].page_pdf) for i in c.evidence_ids) for p in result.products])
    scale=[]
    for i,color in enumerate(COLORS):scale.extend([(i/8,color),((i+1)/8,color)])
    fig=go.Figure(go.Heatmap(z=z,x=[p.label for p in result.products],y=[c.label for c in criteria],zmin=-.5,zmax=7.5,colorscale=scale,
        text=hover,hovertemplate='%{x}<br>%{y}<br>%{text}<extra></extra>',colorbar=dict(tickvals=list(range(8)),ticktext=[LABELS[s] for s in states])))
    return finish(fig,'Estados documentales por producto; no es una escala de calidad')

def build_quantitative_figure(result,preferences=None,criterion_id=None,dot=False):
    criterion=next((c for c in result.criteria if c.criterion_id==criterion_id),None)
    if not criterion or criterion.kind not in {'money','distance','duration'}:return None
    cells={c.product_id:c for c in result.cells if c.criterion_id==criterion_id}
    vals=[c.value if (c:=cells[p.product_id]).status in {Status.INCLUDED,Status.CONDITIONAL,Status.OPTIONAL} and type(c.value) in (float,int) and c.unit==criterion.unit else None for p in result.products]
    cls=go.Scatter(x=[p.label for p in result.products],y=vals,mode='markers+text',text=vals) if dot else go.Bar(x=[p.label for p in result.products],y=vals)
    return finish(go.Figure(cls),criterion.label+'; preferencia: '+criterion.direction,criterion.unit)

def build_states_figure(result,preferences=None):
    fig=go.Figure()
    for state,color in zip(Status,COLORS):
        fig.add_bar(name=LABELS[state],x=[p.label for p in result.products],y=[sum(c.product_id==p.product_id and c.status==state for c in result.cells) for p in result.products],marker_color=color)
    fig.update_layout(barmode='stack')
    return finish(fig,'Conteo de estados sobre los mismos criterios; no mide calidad','Celdas')

def build_ranking_figure(result,preferences):
    rec=recommend(result,preferences)
    if not rec.ranking:return None
    labels={p.product_id:p.label for p in result.products}
    fig=go.Figure(go.Scatter(x=[(r.lower_score+r.upper_score)/2 for r in rec.ranking],y=[labels[r.product_id]+' — '+r.eligibility for r in rec.ranking],mode='markers',
        error_x=dict(type='data',array=[(r.upper_score-r.lower_score)/2 for r in rec.ranking]),
        customdata=[[r.lower_score,r.upper_score,r.evidence_coverage] for r in rec.ranking],hovertemplate='Intervalo %{customdata[0]:.2f}–%{customdata[1]:.2f}<br>Cobertura ponderada %{customdata[2]:.1f}%<extra></extra>'))
    fig.update_xaxes(range=[0,100],title='Puntos bajo mis prioridades; no probabilidad')
    return finish(fig,rec.explanation)

def build_contributions_figure(result,preferences):
    rec=recommend(result,preferences)
    if not rec.ranking:return None
    labels={p.product_id:p.label for p in result.products};fig=go.Figure()
    for criterion in result.criteria:
        cs=[next(c for c in r.contributions if c.criterion_id==criterion.criterion_id) for r in rec.ranking]
        fig.add_bar(name=criterion.label,x=[labels[r.product_id] for r in rec.ranking],y=[c.lower for c in cs])
    fig.add_bar(name='Incertidumbre adicional',x=[labels[r.product_id] for r in rec.ranking],y=[r.upper_score-r.lower_score for r in rec.ranking],marker_pattern_shape='/')
    fig.update_layout(barmode='stack');fig.update_yaxes(range=[0,100])
    return finish(fig,'Contribuciones acreditadas e incertidumbre separada','Puntos')

def build_evidence_figure(result,preferences=None):
    fig=go.Figure()
    for p in result.products:
        fig.add_bar(name=p.label,x=[c.label for c in result.criteria],y=[len(next(x for x in result.cells if x.product_id==p.product_id and x.criterion_id==c.criterion_id).evidence_ids) for c in result.criteria])
    return finish(fig,'Citas verificadas por celda; no confianza probabilística','Citas')

def build_radar_figure(result,preferences):
    if not 3<=len(result.criteria)<=8 or len(result.products)>3:return None
    prefs={p.criterion_id:p for p in preferences};fig=go.Figure()
    for product in result.products:
        vals=[]
        for criterion in result.criteria:
            cell=next(c for c in result.cells if c.product_id==product.product_id and c.criterion_id==criterion.criterion_id)
            l,u,_=utility(cell,criterion,prefs[criterion.criterion_id])
            if l!=u:return None
            vals.append(l)
        theta=[c.label for c in result.criteria]
        fig.add_trace(go.Scatterpolar(r=vals+vals[:1],theta=theta+theta[:1],name=product.label,fill='toself'))
    fig.update_layout(polar=dict(radialaxis=dict(range=[0,1])))
    return finish(fig,'Utilidades completas bajo mis supuestos explícitos')

def build_sensitivity_figure(result,preferences,criterion_id):
    data=sensitivity(result,preferences,criterion_id);fig=go.Figure()
    for product in result.products:
        vals=[r for r in data if r['product_id']==product.product_id]
        fig.add_trace(go.Scatter(x=[r['weight'] for r in vals],y=[r['upper_score'] for r in vals],name=product.label+' superior',mode='lines'))
        fig.add_trace(go.Scatter(x=[r['weight'] for r in vals],y=[r['lower_score'] for r in vals],name=product.label+' inferior',fill='tonexty',mode='lines'))
    fig.update_xaxes(title='Peso del criterio seleccionado; resto constante',dtick=1);fig.update_yaxes(range=[0,100])
    return finish(fig,'Sensibilidad e intervalos; recalculo sin API','Puntos')

def build_tornado_figure(result,preferences,product_id):
    rec=recommend(result,preferences);base=next((r for r in rec.ranking if r.product_id==product_id),None)
    if base is None:return None
    labels=[];mins=[];maxs=[]
    for p in preferences:
        vals=[]
        for weight in {max(0,p.weight-1),min(5,p.weight+1)}:
            changed=[q.model_copy(update={'weight':weight}) if q.criterion_id==p.criterion_id else q for q in preferences]
            row=next((r for r in recommend(result,changed).ranking if r.product_id==product_id),None)
            if row:vals.append(row.lower_score-base.lower_score)
        labels.append(p.criterion_id);mins.append(min(vals,default=0));maxs.append(max(vals,default=0))
    fig=go.Figure();fig.add_bar(y=labels,x=mins,orientation='h',name='Menor variación');fig.add_bar(y=labels,x=maxs,orientation='h',name='Mayor variación')
    return finish(fig,'Cambio del límite inferior con un peso ±1; resto fijo','Criterio')

def build_pareto_figure(result,preferences,x,y):
    data=pareto(result,preferences,x,y)
    if not data:return None
    return finish(go.Figure(go.Scatter(x=[p['x'] for p in data],y=[p['y'] for p in data],mode='markers+text',text=[p['product_id'] for p in data],marker=dict(color=['#087E82' if p['frontier'] else '#ABB8C5' for p in data]))),'Frontera de Pareto; solo elegibles y valores completos',y)

def build_benchmark_figure(records):
    if not records:return None
    fig=go.Figure()
    for provider in sorted({r['provider'] for r in records}):fig.add_trace(go.Box(y=[r['latency_ms'] for r in records if r['provider']==provider and r.get('latency_ms') is not None],name=provider))
    return finish(fig,'Latencia de ejecuciones del mismo conjunto','Milisegundos')

def build_confusion_figure(records):
    if not records:return None
    states=list(Status);z=[[sum(r['gold']==g.value and r['predicted']==p.value for r in records) for p in states] for g in states]
    return finish(go.Figure(go.Heatmap(z=z,x=[p.value for p in states],y=[p.value for p in states],text=z,texttemplate='%{text}')),'Estado de referencia (filas) frente a predicción (columnas)','Referencia')

def build_retrieval_figure(records):
    if not records:return None
    return finish(go.Figure(go.Bar(x=[r['method'] for r in records],y=[r['recall_at_k'] for r in records])),'Recuperación sobre el mismo gold documentado','Recall@k')

def build_regression_figure(records):
    if not records:return None
    if len({r['dataset_hash'] for r in records})!=1:raise ValueError('No comparo versiones sobre conjuntos distintos')
    return finish(go.Figure(go.Bar(x=[r['version'] for r in records],y=[r['passed']/r['total'] for r in records])),'Regresión sobre el mismo conjunto congelado','Proporción')
