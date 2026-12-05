"""Visualizo mis métricas registradas de desarrollo sin ejecutar nuevas llamadas de API."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]


def draw():
    target=ROOT/'docs/figures';target.mkdir(exist_ok=True)
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False})
    data=json.loads((ROOT/'docs/resultados_vectoriales_v1.json').read_text())['resultados']
    methods=['BM25','vectorial_coseno','hibrido_RRF'];labels=['BM25','Vectorial','Híbrido RRF']
    fig,ax=plt.subplots(figsize=(9,4.8),constrained_layout=True)
    for offset,mode,label,color in [(-.18,'sin_filtro','Sin filtro','#2b6077'),(.18,'con_filtro_documento','Documento indicado','#d8913c')]:
        values=[data[mode][m]['aciertos'] for m in methods]
        bars=ax.bar([i+offset for i in range(3)],values,width=.34,label=label,color=color)
        ax.bar_label(bars,labels=[f'{v}/14' for v in values],padding=4)
    ax.set_xticks(range(3),labels);ax.set_ylim(0,16);ax.set_ylabel('Preguntas con página de referencia en top 5')
    ax.set_title('Recuperación de páginas de referencia en desarrollo',loc='left',weight='bold');ax.legend(frameon=False,loc='upper right',fontsize=9,ncol=2)
    fig.supxlabel('14 preguntas dirigidas · No mide fidelidad de respuestas ni test independiente',fontsize=10)
    fig.savefig(target/'recuperacion_desarrollo.png',dpi=170);plt.close(fig)
    data=json.loads((ROOT/'docs/resultados_comparacion_llm_v1.json').read_text())['resultados']
    models=['gpt-5.4-mini-2026-03-17','gpt-6-luna','gpt-6.2-sol'];labels=['GPT-5.4 mini','GPT-6 Luna','GPT-6.2 Sol']
    fig,axes=plt.subplots(1,2,figsize=(10,4.5),constrained_layout=True)
    for ax,key,title,unit in [(axes[0],'coste_estimado_USD','Coste de las ocho consultas','USD estimados'),(axes[1],'latencia_media_segundos','Latencia media por llamada','Segundos')]:
        values=[data[m][key] for m in models];bars=ax.bar(labels,values,color=['#819198','#2b6077','#d8913c'])
        ax.bar_label(bars,labels=[f'{v:.4f}' if 'coste' in key else f'{v:.2f}' for v in values],padding=5)
        ax.set_ylim(0,max(values)*1.25);ax.set_title(title,loc='left',fontsize=12,weight='bold');ax.set_ylabel(unit);ax.tick_params(axis='x',labelsize=9)
    fig.supxlabel('Piloto: ocho casos × tres modelos · Una ejecución por caso · No prueba superioridad general',fontsize=10)
    fig.savefig(target/'modelos_coste_latencia.png',dpi=170);plt.close(fig)


if __name__=='__main__':draw()
