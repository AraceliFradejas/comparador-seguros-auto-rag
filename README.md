# Comparador de seguros de autos mediante RAG

**Araceli Fradejas Muñoz · Trabajo Fin de Máster · Máster de Data Science con IA, BIG school**

He construido un comparador que permite preguntar qué dicen los condicionados públicos de varios seguros de Autos. La respuesta se presenta por producto, con enlaces a las páginas utilizadas y abstención cuando falta información.

[Versión en castellano](#versión-en-castellano) · [English version](#english-version)

**Actualización V4 - 6 de diciembre de 2026.** He simplificado la aplicación a dos pestañas: consulta por compañía y comparativa visual con tabla semáforo, logos oficiales, mapa de calor y barras. He retirado recomendación y radar de la interfaz. Conservo 315 pruebas offline correctas (97,53 % de cobertura de líneas en src/v4), cuatro notebooks ejecutados localmente y los resultados de extracción de proveedores con sus fallos. Estos recuentos no certifican fidelidad contractual; documento el contraste posterior asistido y los límites de la revisión humana independiente.

[Mi catálogo público](docs/catalogo_documental.md) · [Mi evaluación de recuperación](docs/memoria_comparador_rag.md#6-embeddings-y-recuperación-híbrida) · [Mi piloto de modelos](docs/memoria_comparador_rag.md#luna-sol-y-gemini) · [Mi generación y fallback](docs/memoria_comparador_rag.md#8-modelos-generativos-y-diseño-de-la-aplicación)

[Memoria completa en PDF](docs/Memoria_Comparador_documental_seguros_auto_RAG_Araceli_Fradejas.pdf) · [Fuente de la memoria](docs/memoria_comparador_rag.md) · [Mis flujos Mermaid](docs/arquitectura_rag.md) · [Mi corrección de asistencia V2](docs/memoria_comparador_rag.md#anexo-e-corrección-v2-y-comprobación-pública)

[Mi documentación técnica](docs/README.md) · [Mi estado de validación](docs/memoria_comparador_rag.md#16-conclusiones-y-líneas-de-mejora)

## Versión en castellano



### Mi nueva comparativa visual V4

Mantengo mi consulta sencilla y añado una comparación por tema. La tabla distingue incluido, condicionado u opcional, exclusión expresa y pendiente de confirmar. Un dato desconocido no se convierte en «no cubierto» y no calculo un ganador.

![Mi consulta sencilla y los logos de las compañías](docs/evidencias/v4_2026_12_06/01_consulta_logos.png)

![Mi tabla semáforo sobre hotel, con fuentes registradas](docs/evidencias/v4_2026_12_06/02_tabla_semaforo_hotel.png)

![Mi mapa de calor de la misma comparación](docs/evidencias/v4_2026_12_06/03_mapa_calor_hotel.png)

Las capturas iniciales proceden de Safari local y muestran una ejecución real guardada de hotel, cargada sin repetir API. Después del push he comprobado la misma vista registrada en la URL pública, sin nuevas llamadas API.

![Mi comparativa V4 comprobada en Streamlit Cloud](docs/evidencias/v4_2026_12_06/08_semaforo_publico_registrado.png) El [clip de evidencias](docs/evidencias/v4_2026_12_06/recorrido_comparativa_registrada.mp4) es un montaje de capturas, no una ejecución continua. Registro la procedencia en [el manifiesto](docs/evidencias/v4_2026_12_06/manifest.json).

He preparado cuatro recorridos sin claves para leer resultados y entender el cálculo:

- [Comparación y semáforo](https://colab.research.google.com/github/AraceliFradejas/comparador-seguros-auto-rag/blob/main/notebooks/V4_01_Comparacion.ipynb).
- [Visualización](https://colab.research.google.com/github/AraceliFradejas/comparador-seguros-auto-rag/blob/main/notebooks/V4_02_Visualizacion.ipynb).
- [Benchmark de proveedores](https://colab.research.google.com/github/AraceliFradejas/comparador-seguros-auto-rag/blob/main/notebooks/V4_03_Benchmark_LLM.ipynb).
- [Evaluación y límites](https://colab.research.google.com/github/AraceliFradejas/comparador-seguros-auto-rag/blob/main/notebooks/V4_04_Evaluacion.ipynb).

He ejecutado las 16 celdas de código localmente, sin errores y sin API. Incluyo preparación para Colab; no afirmo una nueva ejecución remota. La [documentación V4](docs/v4/README.md) y el [benchmark registrado](evaluation/v4/provider_benchmark.json) separan pruebas de código, coincidencia de estados y fidelidad semántica pendiente.

En reserva registro 49/60 coincidencias de estado con OpenAI y 23/60 con Gemini, con 4 y 37 incidencias técnicas respectivamente. Son doce grupos de cláusulas con cinco reformulaciones, no sesenta casos independientes. No alcanzo el objetivo previo del 95 %; no corrijo las etiquetas después de mirar los resultados.

Para ejecutar la interfaz actual: `python -m pip install -r requirements.txt` y `python -m streamlit run streamlit_app_v4.py`. En Streamlit Cloud mantengo `main` y `cloud_app.py`; actualizo dependencias y conservo Secrets fuera de Git.

### Memoria completa y evidencias

He reunido el análisis en la memoria completa, con sus resultados históricos y la ampliación V4 en [PDF para lectura](docs/Memoria_Comparador_documental_seguros_auto_RAG_Araceli_Fradejas.pdf) y conservo su [fuente de texto](docs/memoria_comparador_rag.md). Registro la identidad del PDF en [mi comprobación de publicación](docs/publicacion_memoria.json).

La [demostración pública en Streamlit](https://comparador-seguros-auto-araceli.streamlit.app) permite consultar los productos. Conservo capturas reales de la comparación posterior a la corrección. Documento [los seis productos, el antes y el después y los límites](docs/memoria_comparador_rag.md#anexo-e-corrección-v2-y-comprobación-pública), con los originales públicos de contraste. Esta regresión conocida no sustituye una nueva evaluación reservada ni certifica exactitud contractual universal.

**Mutua: asistencia al vehículo y a ocupantes, incluida la condición del hotel.**

<a href="docs/evidencias/correccion_distancias_v2_2026_12_05/01_mutua_v2.png"><img src="docs/evidencias/correccion_distancias_v2_2026_12_05/01_mutua_v2.png" alt="Mutua: asistencia al vehículo y a ocupantes, incluida la condición del hotel" width="800"></a>

**Direct: modalidades y umbrales de robo y hotel.**

<a href="docs/evidencias/correccion_distancias_v2_2026_12_05/04_direct_v2.png"><img src="docs/evidencias/correccion_distancias_v2_2026_12_05/04_direct_v2.png" alt="Direct: modalidades y umbrales de robo y hotel" width="800"></a>

**Línea Directa: umbrales de asistencia a personas.**

<a href="docs/evidencias/correccion_distancias_v2_2026_12_05/06_linea_directa_v2.png"><img src="docs/evidencias/correccion_distancias_v2_2026_12_05/06_linea_directa_v2.png" alt="Línea Directa: umbrales de asistencia a personas" width="800"></a>

Las capturas se pueden ampliar pulsando sobre ellas. Conservo las imágenes originales y su procedencia.



### Notebook y ejecución paso a paso

He preparado [mi notebook guiado](notebooks/01_rag_guiado_y_demostracion.ipynb), con explicaciones en primera persona, código y lectura de resultados reales registrados. Mantengo vacías las salidas en la versión compartida y ejecuto el código para mostrarlas. Ejecuto mis módulos y añado preguntas para practicar la defensa. Documento [cómo preparo el entorno y qué he comprobado](notebooks/README.md).

[![Abrir en Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/AraceliFradejas/comparador-seguros-auto-rag/blob/main/notebooks/01_rag_guiado_y_demostracion.ipynb)

He comprobado quince celdas de código del cuaderno actualizado localmente; las capturas de Colab corresponden a las trece celdas de la versión base. En remoto he necesitado cargar la copia pública verificada de MAPFRE ante HTTP 403. Poppler 24.02.0 genera 812 fragmentos frente a los 811 de mi evaluación local con Poppler 26.10.0; mi notebook muestra si coinciden sus hashes. No atribuyo las métricas históricas a un corpus diferente. Registro [mis evidencias y límites](docs/evidencias/cierre_2026_12_05/manifest.json).

He añadido una **consulta Streamlit original**: escribo una pregunta y consulto los productos por separado, con respuestas y fuentes por compañía. Al pulsar el botón genero consultas nuevas y consumo API; conservo ejemplos y evaluación en `demo_detallada.py`. La arranco con `python -m pip install -r requirements-demo.txt` y `python -m streamlit run streamlit_app.py --server.address 127.0.0.1 --browser.gatherUsageStats false`. Documento [el funcionamiento y los límites de mi demo](docs/demo_streamlit.md). La he publicado y comprobado en [mi demo pública de Streamlit](https://comparador-seguros-auto-araceli.streamlit.app).

### Motivación y trayectoria profesional

Después de más de 27 años en Línea Directa, desde la venta de pólizas hasta el liderazgo de proyectos estratégicos, quería aplicar IA a una necesidad que conozco: explicar una cobertura sin perder sus condiciones.

Una pregunta como «¿desde qué kilómetro tengo asistencia?» puede cambiar según se refiera al coche, a las personas o al hotel. He construido el comparador para localizar esas diferencias y poder volver al documento. Es un proyecto académico personal con información pública, sin datos internos ni validación de mi empresa.

### Implementación

He preparado PDF, HTML, CSV, JSON y Markdown. Distingo documentación contractual, metadatos y guía metodológica: no trato las representaciones repetidas de JSON y CSV como fuentes independientes. Conservo 330 registros normalizados y separo mis índices PDF y multiformato.

Mi corpus técnico PDF contiene 7 documentos, 311 páginas y 811 fragmentos de Mutua Madrileña, Allianz, Línea Directa, MAPFRE, AXA Direct y Generali Génesis. Distingo grupo, entidad, marca y modalidad; AXA Direct no es Línea Directa. No afirmo que todos los productos sean equivalentes ni que esta selección confirme las cinco primeras posiciones de ICEA.

He registrado 17 referencias en el catálogo general y auditado 16 PDF locales. Esa auditoría incluye documentos excluidos o auxiliares y no equivale a revisar todas sus cláusulas. He revisado visualmente siete páginas de referencia para el desarrollo; mantengo ocho páginas con poco texto fuera del índice PDF, sin aplicar OCR.

### Qué muestran mis evaluaciones

<a href="docs/figures/recuperacion_desarrollo.png"><img src="docs/figures/recuperacion_desarrollo.png" alt="Comparo los aciertos entre los cinco primeros resultados de BM25, recuperación vectorial e híbrida en catorce preguntas de desarrollo" width="800"></a>

*Calculo este gráfico sobre 14 preguntas dirigidas de desarrollo. Sin filtro obtengo 13/14 con BM25, 11/14 con vectores y 13/14 con búsqueda híbrida; con documento indicado, 14/14, 12/14 y 14/14. Mido recuperación de la página de referencia, no calidad final de las respuestas.*

La recuperación vectorial sola empeora en esta muestra. La fusión híbrida mejora ligeramente el rango sin filtro, pero no con filtro. No presupongo que añadir embeddings mejore todos los casos.

<a href="docs/figures/modelos_coste_latencia.png"><img src="docs/figures/modelos_coste_latencia.png" alt="Comparo coste estimado y latencia media de mis tres perfiles OpenAI en ocho casos controlados por perfil" width="800"></a>

*Utilizo ocho casos y 24 llamadas, con páginas de referencia completas para aislar la generación. Comparo el perfil anterior, Luna y Sol; no presento este piloto como evaluación integral del RAG ni como evidencia de superioridad general.*

| Qué compruebo | Qué he observado | Qué límite mantengo |
| --- | --- | --- |
| Estructura y citas existentes | Obtengo 8/8 respuestas estructuralmente válidas por perfil | No demuestro fidelidad semántica con esa validación. |
| Abstenciones previstas | Obtengo 2/2 por perfil | No generalizo desde dos casos. |
| Coste estimado de ocho consultas | Calculo 0,013081 / 0,001315 / 0,031166 USD para anterior / Luna / Sol | Utilizo tarifas de mi registro del 29/11/2026, no una factura. |
| Revisión asistida de contenido | Registro matices problemáticos en Luna y Sol | No afirmo fidelidad del 100 % ni una revisión ciega independiente. |

Configuro `gpt-6-luna` para uso habitual, dejo `gpt-6.2-sol` como perfil explícito y `gemini-3.5-flash-lite` como alternativa ante fallos transitorios. Conservo el perfil anterior `gpt-5.4-mini-2026-03-17` para comparar. Registro modelos, uso y latencia en [mi piloto](docs/memoria_comparador_rag.md#luna-sol-y-gemini). La disponibilidad y los precios pueden cambiar.

Reúno los resultados y las capturas en la [memoria única](docs/memoria_comparador_rag.md). Conservo la [procedencia de las evidencias](docs/evidencias/README.md) para distinguir las ejecuciones y sus versiones.

### Cómo demuestro mi mejora en el notebook y Streamlit

He conectado [mi recuperación mejorada y sus resultados](docs/memoria_comparador_rag.md#9-diseño-de-la-evaluación) al notebook, a Streamlit y a la consola. En las mismas preguntas conocidas paso de recuperar todas las páginas en 13/17 a 16/17 casos y de responder 14/17 a 17/17 casos respondibles. No lo interpreto como 17 respuestas correctas: la comparación E16 sigue incompleta y registro omisiones de condiciones.

He comparado ambas versiones con cuarenta llamadas nuevas, sin cambiar el prompt ni inyectar páginas de referencia. El contexto mayor aumenta tokens. Conservo esta comparación histórica de desarrollo por separado de [mi prueba reservada de la ruta actual por producto](docs/memoria_comparador_rag.md#10-resultados-del-test-reservado-v1). Mantengo pendiente la revisión semántica exhaustiva. Documento por separado mi demostración remota y sus diferencias de extracción.

### Cómo evalúo el recorrido completo

He añadido una [evaluación de extremo a extremo de 20 consultas](docs/memoria_comparador_rag.md#9-diseño-de-la-evaluación): recupero cinco fragmentos con BM25 sin filtro y genero con Luna, sin proporcionar páginas de referencia. Obtengo estructuras válidas en 20/20, respondo 14 de 17 preguntas respondibles y me abstengo en las tres no respondibles. Registro además tres abstenciones por fallos de recuperación y una comparación incompleta que cita otra cláusula. No interpreto estos recuentos como fidelidad semántica.

He fijado protocolo y casos antes de llamar, conservado los resultados originales y realizado una revisión asistida. Reutilizo preguntas conocidas en esa evaluación inicial. Después he fijado y ejecutado [una prueba reservada](docs/memoria_comparador_rag.md#10-resultados-del-test-reservado-v1), con páginas de referencia distintas y el código congelado; no la presento como una revisión externa o ciega.

### Qué muestra mi prueba reservada de la interfaz actual

Congelo el código y veinte casos antes de ejecutarlos. Utilizo las mismas funciones por producto que Streamlit, sin proporcionarles páginas de referencia. Registro 24 llamadas reales, 15/16 preguntas respondibles con todas sus páginas y 4/4 abstenciones esperadas. En mi revisión asistida de criterios obtengo 17/20: conservo la omisión de opcionalidad de T02, la ambigüedad de sujeto de T08 y el fallo de recuperación de T11. No ajusto el código con esos resultados y sigo presentando la misma ejecución como test final.

Consulto [el método, las respuestas originales y los límites](docs/memoria_comparador_rag.md#10-resultados-del-test-reservado-v1). Distingo cumplimiento de rúbrica, estructura válida y fidelidad contractual exhaustiva. La selección técnica no equivale a productos idénticos ni a una clasificación definitiva de aseguradoras.

### Cómo organizo mi RAG

```mermaid
flowchart TD
  A["Registro documentos públicos y versiones"] --> B["Extraigo páginas y normalizo formatos"]
  B --> C["Fragmento y conservo procedencia"]
  C --> D["Comparo BM25, vectores y fusión RRF"]
  D --> E["Recupero evidencias para mi pregunta"]
  E --> F["Genero respuesta o abstención"]
  F --> G["Valido estructura y citas existentes"]
  G --> H["Reviso fidelidad, coste y latencia"]
  F --> I["Uso Gemini solo ante fallo transitorio"]
```

Utilizo embeddings locales multilingües E5 de 384 dimensiones y Qdrant local. Conservo la revisión ONNX cuantizada, hashes y protocolo en [mi documentación vectorial](docs/memoria_comparador_rag.md#6-embeddings-y-recuperación-híbrida). Separo 811 fragmentos PDF de los 837 del índice multiformato.

Valido el JSON y la existencia de las evidencias citadas, pero esa comprobación no garantiza que una afirmación esté justificada. Limito el fallback a fallos transitorios, como timeout, 429 o 5xx; no lo uso para esconder errores de credenciales, respuestas inválidas o una abstención válida. He probado ambos proveedores con llamadas reales y el cambio por error 503 mediante simulación, no durante una caída real del servicio.

### Cómo reproduzco la preparación y la recuperación

Utilizo Python 3.12. Necesito descargar los originales públicos desde [mi catálogo](docs/catalogo_documental.md), conservar sus versiones y disponer de Poppler (`pdfinfo` y `pdftotext`). No incluyo los PDF completos ni las claves en Git. Desde la raíz del repositorio ejecuto:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-rag.txt
python src/auditar_catalogo.py --directorio-originales /ruta/a/mis/pdf
python src/recuperacion.py preparar --directorio-originales /ruta/a/mis/pdf
python src/preparar_lectura_columnas.py --directorio-originales /ruta/a/mis/pdf
python src/evaluar_recuperacion.py
python -m unittest discover -s tests -v
```

Para el corpus multiformato necesito también mi copia HTML pública identificada en [mi registro de fuente HTML](docs/fuente_html_v1.json). Si cambia su contenido reviso la versión antes de sustituirla. Ejecuto:

```bash
python src/ingesta_multiformato.py --html data/raw/linea_directa_condiciones.html
python src/descargar_embeddings.py --destino data/index/modelos
python src/vectorial.py --modelo-local /ruta/al/snapshot/descargado
python src/evaluar_vectorial.py --modelo-local /ruta/al/snapshot/descargado
```

Sustituyo la ruta del modelo por la que devuelve la descarga. Descargo aproximadamente 136 MB una vez y calculo los embeddings localmente, sin tokens de una API. Mantengo originales, índices y salidas detalladas fuera de Git en `data/` y `results/`.

### Cómo consulto con generación

En una instalación nueva copio `.env.example` a `.env` y completo mis claves; no sobrescribo una configuración existente. Mantengo `.env` local e ignorado. Las siguientes consultas consumen mi cuota API:

```bash
python src/generacion.py "Qué condiciones tiene la recarga in situ" --documento allianz_auto --perfil luna
python src/generacion.py "Qué condiciones tiene la recarga in situ" --documento allianz_auto --perfil sol
python src/generacion.py "Qué condiciones tiene la recarga in situ" --documento allianz_auto --perfil luna --recuperacion hibrida --corpus multiformato --modelo-local /ruta/al/snapshot/descargado
```

Conservo las instrucciones y límites del fallback en [mi documentación generativa](docs/memoria_comparador_rag.md#8-modelos-generativos-y-diseño-de-la-aplicación). Mis primeras 46 pruebas de código, ampliadas después a 82, no realizan llamadas de pago: simulo los proveedores en las pruebas. No confundo esas verificaciones con mis llamadas reales ni con la revisión documental de cada batería.

Regenero estos gráficos con `python src/graficos_readme.py` después de instalar `matplotlib==3.11.2`,. Utilizo los JSON versionados; no necesito repetir las llamadas API para reconstruir estas evidencias.

### Alcance y documentación de la entrega

| Documento o carpeta | Cómo lo utilizo |
| --- | --- |
| [Catálogo y auditoría](docs/catalogo_documental.md) | Identifico URL, referencia, versiones, inclusión y exclusión. |
| [Ingesta multiformato](docs/memoria_comparador_rag.md#3-fuentes-y-preparación-documental) | Explico formatos, deduplicación y procedencia. |
| [Recuperación inicial](docs/memoria_comparador_rag.md#5-recuperación-léxica-con-bm25) | Conservo mis decisiones de fragmentación y BM25. |
| [Comparación vectorial](docs/memoria_comparador_rag.md#6-embeddings-y-recuperación-híbrida) | Comparo métodos sobre las mismas preguntas. |
| [Evaluación completa](docs/memoria_comparador_rag.md#9-diseño-de-la-evaluación) | Distingo fallos de recuperación, abstención y alcance semántico. |
| [Piloto generativo](docs/memoria_comparador_rag.md#luna-sol-y-gemini) | Registro coste, latencia y revisión asistida. |
| `evaluation/`, `src/` y `tests/` | Mantengo preguntas, implementación y verificaciones. |

He preparado mi memoria técnica. Antes de entregar completaré mi revisión personal y las comprobaciones pendientes que detallo en mi estado de validación. He evaluado la ruta actual sobre veinte preguntas reservadas, conservando fallos de recuperación, omisión y ambigüedad; no convierto mi revisión asistida de criterios en una certificación exhaustiva de todas las afirmaciones. No afirmo haber revisado íntegramente las 311 páginas ni haber localizado la versión más reciente de todo el mercado.

### Autoría, fuentes y continuidad

Soy **Araceli Fradejas Muñoz**, autora de este TFM. Utilizo asistencia de IA para desarrollar y documentar el trabajo y asumo la revisión de mis decisiones y conclusiones. Cito fuentes, modelos, bibliotecas y adaptaciones; documento esa asistencia conforme a los requisitos académicos aplicables. Utilizo exclusivamente información pública y respeto los derechos de documentos y marcas de terceros. No incorporo datos internos de aseguradoras ni materiales privados del campus. No presento mis respuestas como asesoramiento contractual o una recomendación comercial.

Conecto este trabajo con [mi previsión del mercado de autos para 2027](https://github.com/AraceliFradejas/prevision-auto-espana-2027).

**Comparto mi trayectoria y mis proyectos en:**
[GitHub](https://github.com/AraceliFradejas) · [LinkedIn](https://www.linkedin.com/in/araceli-fradejas-munoz-transformaciondigital/) · [X](https://x.com/AraceliFradejas) · [Medium](https://medium.com/@araceli.fradejas) · [YouTube](https://www.youtube.com/@aracelifradejasmunoz2758)

*Araceli Fradejas Muñoz · Proyecto académico personal · BIG school · 2026*

## English version

**V4 update - 6 December 2026.** I now provide two views: company-by-company questions and a visual comparison with a traffic-light table, official logos, heatmap and bars. I removed the recommendation and radar from the interface. I ran 309 offline tests and four notebooks locally. My reserved state agreement is 49/60 for OpenAI and 23/60 for Gemini, including technical failures; this is not semantic fidelity or an independently certified insurance comparison. The new notebooks include Colab setup, but this phase was executed locally.



### Complete report

I provide my complete report in Spanish as [PDF](docs/Memoria_Comparador_documental_seguros_auto_RAG_Araceli_Fradejas.pdf). I retain the [source narrative](docs/memoria_comparador_rag.md), the generator and the numerical records used to compose it. I show original execution screenshots in [my evidence gallery](#memoria-completa-y-evidencias) and retain their provenance. I keep measured results separate from assumptions and outstanding checks.



### How I demonstrate and learn the process

I provide a [guided executable notebook](notebooks/01_rag_guiado_y_demostracion.ipynb) with Spanish explanations and executable code. I leave shared cell outputs empty; I execute the notebook to display the actual registered results and live lexical retrieval. I run the existing project modules rather than duplicating their calculations. I document setup and verification in [my notebook guide](notebooks/README.md). I have completed the thirteen code cells locally and in Colab, after loading the verified historical public MAPFRE PDF because its download returned HTTP 403. Remote Poppler 24.02.0 produces 812 chunks versus 811 with local Poppler 26.10.0. I explicitly distinguish this demo corpus from the original evaluated corpus; I have not rebuilt all vector dependencies in a completely new environment during this closing check.

I provide a simple local Streamlit demo: I ask one question and receive separate answers and sources for each available insurance product. Submitting calls the configured API. I retain the detailed recorded examples and evaluation in `demo_detallada.py`. I install `requirements-demo.txt` and run `python -m streamlit run streamlit_app.py --server.address 127.0.0.1 --browser.gatherUsageStats false`. I document my [demo usage and limitations](docs/demo_streamlit.md) in Spanish. I have deployed and checked my [public Streamlit demo](https://comparador-seguros-auto-araceli.streamlit.app).

### My project and personal motivation

I develop a retrieval-augmented generation system for consulting public motor-insurance documents in Spain. I aim to answer with traceable evidence and abstain when my corpus cannot support an answer.

After more than 27 years at Línea Directa, from selling policies to leading strategic projects, I want to apply AI to explaining coverage, exclusions and limits. I bring a commercial perspective to the questions and a project-management perspective to provenance and evaluation. I undertake this project personally, apply the same protocol to each entity and do not claim employer endorsement or validation.

I have implemented a public Streamlit prototype with five input formats, BM25, vector and hybrid retrieval, OpenAI generation and a technical Gemini fallback. I have passed 82 code tests. For distance questions, my V2 route uses column-aware reading, up to twelve related pages, literal anchors and a Sol review of the Luna draft. My public six-product regression returns six answers without visible errors or abstentions in that run. I preserve the frozen V1 test of 20 questions and its assisted 17/20 review; I do not transfer that metric to V2. I have subsequently completed a clean dependency installation and identical corpus/vector-index rebuild. My additional V2 reserve met 12/13 criteria; after correcting its specific-prestation retrieval failure, I froze a new V3 reserve: six correct documentary answers, one correct abstention and one provider-availability failure (7/8 overall). These are different samples with assisted review, not external or blind validation. My personal review and audiovisual materials remain pending.

### What I built

I ingest PDF, HTML, CSV, JSON and Markdown. I distinguish contractual pages, metadata and my methodological guide. I deduplicate repeated JSON/CSV representations rather than counting them as independent sources, retaining 330 normalised records.

I use a technical PDF corpus of seven documents, 311 pages and 811 chunks covering Mutua Madrileña, Allianz, Línea Directa, MAPFRE, AXA Direct and Generali Génesis. I distinguish group, entity, brand and product: I do not confuse AXA Direct with Línea Directa or claim equivalent products and a confirmed ICEA ranking.

My wider catalogue contains 17 references and 16 audited local PDFs, including excluded and auxiliary material. I have visually reviewed seven reference pages, not every clause. I leave eight low-text pages outside the PDF index without OCR.

I use local multilingual E5 embeddings with 384 dimensions, a recorded quantised ONNX revision and local Qdrant collections. I keep the 811-chunk PDF index separate from my 837-chunk multiformat index.

### What I measured

![Retrieval hits across fourteen development questions](docs/figures/recuperacion_desarrollo.png)

*I measure reference-page retrieval among the first five results on 14 directed development questions. Without a document filter I obtain 13/14 for BM25, 11/14 for vectors and 13/14 for hybrid retrieval; with the document specified I obtain 14/14, 12/14 and 14/14. I do not interpret these results as answer-quality scores or independent test performance.*

I find that vector retrieval alone performs worse on this sample. Hybrid fusion slightly improves ranking without a filter, but not with one. I preserve both outcomes rather than assuming that embeddings always improve retrieval.

![Estimated cost and average latency in the controlled model pilot](docs/figures/modelos_coste_latencia.png)

*I compare my previous OpenAI profile, Luna and Sol using eight cases per model and 24 calls. I supply full reference pages to isolate generation; I do not present this as an end-to-end RAG evaluation.*

I obtain eight structurally valid answers and two expected abstentions per profile. My assisted, non-blind content review records problematic scope nuances in Luna and Sol; I do not claim perfect semantic fidelity. I estimate eight-query costs of USD 0.013081, 0.001315 and 0.031166 respectively, using my recorded 29 November 2026 tariffs rather than an invoice.

I configure `gpt-6-luna` for regular use, retain `gpt-6.2-sol` as an explicit profile and use `gemini-3.5-flash-lite` as a transient-failure fallback. I preserve `gpt-5.4-mini-2026-03-17` as the previous comparison profile. I record versions, usage and latency in [my pilot report](docs/memoria_comparador_rag.md#luna-sol-y-gemini); availability and pricing may change.

I validate JSON structure and cited-evidence identifiers, not semantic truth. I allow fallback for transient failures such as timeouts, 429 and 5xx, rather than credential errors, invalid answers or a valid abstention. I have called both providers successfully; I tested the 503 switch with a simulated failure, not a real outage.

I consolidate results and screenshots in [one report](docs/memoria_comparador_rag.md). I retain [evidence provenance](docs/evidencias/README.md) to identify each execution and version.

### How I demonstrate my retrieval improvement

I connect [my improved retrieval](docs/memoria_comparador_rag.md#9-diseño-de-la-evaluación) to the notebook, Streamlit and CLI. On known development questions I increase full reference-page retrieval from 13/17 to 16/17 and answerable-case responses from 14/17 to 17/17. I do not interpret those counts as semantic correctness: E16 remains an incomplete comparison and I record omitted conditions.

I compare both versions with forty new calls, using the same prompt and no injected reference pages. The larger context increases input tokens. I retain this historical development comparison separately from [my reserved evaluation of my V1 per-product route](docs/memoria_comparador_rag.md#10-resultados-del-test-reservado-v1). Exhaustive semantic review remains pending. I document the remote notebook run and its extraction differences separately.

### How I evaluate the full pipeline

I have added a [20-query end-to-end development evaluation](docs/memoria_comparador_rag.md#9-diseño-de-la-evaluación). I retrieve five BM25 chunks without document filters and generate with Luna, without supplying reference pages. I obtain 20 structurally valid responses, answer 14 of 17 answerable questions and abstain on all three unanswerable cases. I also record three retrieval-related abstentions and an incomplete comparison supported by a different clause. I do not equate these counts with semantic fidelity.

I committed my protocol and cases before calling the model and preserved the original outputs with an assisted review. I reuse known questions in that development evaluation. I subsequently froze code and a reserved set of 20 questions before running it; I do not describe the assisted design and review as external or blind. I can run `python src/evaluar_e2e.py` without API calls; `--ejecutar-api` explicitly enables up to twenty paid calls.

### How I reproduce the pipeline

I follow the Mermaid flow above: public-document registration → extraction and normalisation → chunking → retrieval comparison → evidence retrieval → generation or abstention → citation validation → semantic review.

I use Python 3.12 and Poppler (`pdfinfo` and `pdftotext`). I first download the public originals listed in [my catalogue](docs/catalogo_documental.md), preserving the recorded versions and hashes. I do not commit full PDFs or credentials. From the repository root I run:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-rag.txt
python src/auditar_catalogo.py --directorio-originales /path/to/my/pdfs
python src/recuperacion.py preparar --directorio-originales /path/to/my/pdfs
python src/preparar_lectura_columnas.py --directorio-originales /path/to/my/pdfs
python src/evaluar_recuperacion.py
python -m unittest discover -s tests -v
```

I also need the public HTML snapshot recorded in [my HTML-source record](docs/fuente_html_v1.json). I review any changed version before replacing it. I prepare the multiformat index and embeddings with:

```bash
python src/ingesta_multiformato.py --html data/raw/linea_directa_condiciones.html
python src/descargar_embeddings.py --destino data/index/modelos
python src/vectorial.py --modelo-local /path/to/downloaded/snapshot
python src/evaluar_vectorial.py --modelo-local /path/to/downloaded/snapshot
```

I replace the model path with the downloader's returned snapshot path. I download approximately 136 MB once and compute embeddings locally without API tokens. I exclude originals, indexes and detailed outputs in `data/` and `results/` from Git.

For a new installation I copy `.env.example` to `.env` and enter my API keys, preserving any existing configuration. I keep `.env` local and ignored. The following command uses my API quota:

```bash
python src/generacion.py "Qué condiciones tiene la recarga in situ" --documento allianz_auto --perfil luna
```

I select `--perfil sol` for the alternative profile. For hybrid multiformat retrieval I add `--recuperacion hibrida --corpus multiformato --modelo-local /path/to/downloaded/snapshot`. I explain provider behaviour in [my generation documentation](docs/memoria_comparador_rag.md#8-modelos-generativos-y-diseño-de-la-aplicación). My initial 46 code tests, subsequently expanded to 80, mock providers and do not make paid API calls.

I regenerate the README figures with `python src/graficos_readme.py` after installing `matplotlib==3.11.2`. I use versioned result JSON files without repeating paid model calls.

### My remaining work and documentation

I evaluated my V1 per-product route on a frozen reserved set and retain its retrieval, omission and ambiguity failures. I have completed the clean vector rebuild and the additional reserves documented in Annex F; my personal review remains pending. I do not equate assisted criteria review with exhaustive contractual validation. I do not claim to have reviewed all 311 pages or located the latest version of every product on the market.

I keep my detailed technical documentation in Spanish: [catalogue](docs/catalogo_documental.md), [multiformat ingestion](docs/memoria_comparador_rag.md#3-fuentes-y-preparación-documental), [initial retrieval](docs/memoria_comparador_rag.md#5-recuperación-léxica-con-bm25), [vector comparison](docs/memoria_comparador_rag.md#6-embeddings-y-recuperación-híbrida), [generation and fallback](docs/memoria_comparador_rag.md#8-modelos-generativos-y-diseño-de-la-aplicación), [controlled model pilot](docs/memoria_comparador_rag.md#luna-sol-y-gemini), [professional background](docs/memoria_comparador_rag.md#1-motivación-y-objetivo). I maintain evaluation cases in `evaluation/`, scripts in `src/` and checks in `tests/`.

### My authorship and links

I am **Araceli Fradejas Muñoz**, the author of this academic project. I use AI assistance in development and documentation and take responsibility for reviewing my decisions and conclusions. I cite public sources, models, libraries and adaptations and document assistance according to applicable academic requirements. I do not include internal insurer information or private course materials, and I respect third-party document and trademark rights. I do not offer contractual advice or commercial recommendations through this prototype.

I connect this work with [my 2027 vehicle-market forecast](https://github.com/AraceliFradejas/prevision-auto-espana-2027).

**I share my professional journey and projects on:**
[GitHub](https://github.com/AraceliFradejas) · [LinkedIn](https://www.linkedin.com/in/araceli-fradejas-munoz-transformaciondigital/) · [X](https://x.com/AraceliFradejas) · [Medium](https://medium.com/@araceli.fradejas) · [YouTube](https://www.youtube.com/@aracelifradejasmunoz2758)

*Araceli Fradejas Muñoz · Personal academic project · BIG school · 2026*

### Arquitectura y demostración pública

Documento mi [arquitectura con Mermaid](docs/arquitectura_rag.md), incluidas las condiciones exactas de la alternativa OpenAI/Gemini. Conservo capturas reales de respuesta y abstención en las secciones 13 y 14 de mi memoria. Preparo el [despliegue en Streamlit Community Cloud](docs/publicacion_streamlit.md) con corpus verificado y secretos fuera de GitHub; he comprobado la publicación remota y conservo sus evidencias.

### Diagnóstico de asistencia en viaje

Ejecuto una pregunta sobre el kilometraje para los seis productos y conservo [resultados, capturas y cláusulas originales](docs/memoria_comparador_rag.md#anexo-d-diagnóstico-de-asistencia-en-viaje-en-seis-productos). Documento omisiones, dos abstenciones por recuperación y un error semántico de MAPFRE. No presento esta demostración posterior como un nuevo test reservado ni modifico sus respuestas para ocultar fallos. Integro el contraste en el Anexo D de mi memoria.

## Corrección de asistencia en viaje

Conservo [mi diagnóstico V1](docs/memoria_comparador_rag.md#anexo-d-diagnóstico-de-asistencia-en-viaje-en-seis-productos) y documento [mi corrección V2](docs/memoria_comparador_rag.md#anexo-e-corrección-v2-y-comprobación-pública). Para preguntas de kilometraje incorporo hasta doce páginas relacionadas, orden de lectura por columnas, anclas literales y revisión de Sol tras el borrador de Luna. He superado 82 pruebas de código. Mantengo las métricas históricas en su versión; esta regresión conocida no es un nuevo test reservado.

## How I correct my roadside-assistance case

I preserve my V1 results and document [my V2 correction](docs/memoria_comparador_rag.md#anexo-e-corrección-v2-y-comprobación-pública). For distance questions, I retrieve up to twelve related pages, preserve column reading order, validate literal anchors and review the Luna draft with Sol. I have passed 82 code tests. I keep historical metrics tied to their original version; this known regression is not a new held-out evaluation.

Registro [mi reproducción final](docs/comprobacion_reproducibilidad_final.json), [la reserva V2](docs/resultados_reserva_adicional_v2.json), [la reserva V3](docs/resultados_reserva_adicional_v3.json) y [la ejecución del notebook](docs/ejecucion_notebook_final.json).

### Mi cierre técnico de entrega

He cerrado la reproducción y las comprobaciones en [mi registro final](docs/entrega_final.json). Ejecuto `python src/verificar_entrega.py` para comprobar enlaces relativos, integridad de la memoria y limpieza de archivos. Mantengo los resultados históricos y documento por separado la [adjudicación posterior](evaluation/v4/adjudicacion_documental.json) y la [auditoría de citas](evaluation/v4/auditoria_citas_registradas.json). No interpreto estos controles como garantía de exactitud contractual universal.

Conservo dos vídeos de evidencia técnica de Safari: [consulta de hotel con respuestas y fuentes](docs/evidencias/v4_2026_12_06/Consulta_real_hotel_Linea_Directa_vs_Direct.mp4) y [recorrido por tabla y gráficos](docs/evidencias/v4_2026_12_06/Recorrido_tabla_graficos_condiciones.mp4). Los capturo con cadencia variable; el segundo reutiliza la comparación registrada. Los guiones y el montaje de mi defensa permanecen en local.
