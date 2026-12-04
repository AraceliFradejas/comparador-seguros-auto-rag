# Mi guion de presentación y vídeo — borrador de trabajo

He preparado mi [guion conjunto detallado de los dos proyectos](video_defensa_conjunta/guion_video_conjunto_detallado.md), con 36 escenas, narración para Synthesia, gráficos y plan de grabaciones. Mantengo este guion anterior como referencia histórica.

He creado mi primera versión editable en Canva, con notas de narración. Conservo el enlace y su estado en [mi presentación](presentacion_canva.md). Revisaré el contenido personalmente y ensayaré antes de grabar.


Soy Araceli Fradejas Muñoz. Prepararé presentación y vídeo, siguiendo el enfoque de mi anterior entrega de BIG school. Mi guion es provisional: completaré la revisión semántica y el test antes de fijar resultados y conclusiones de las diapositivas. No he grabado el vídeo ni terminado la presentación visual.

## Mi recorrido de presentación

| Mi diapositiva | Qué mostraré | Qué explicaré con mis palabras |
| --- | --- | --- |
| 1. Mi problema y mi autoría | Consulta trazable de seguros de Autos | Quiero responder sobre documentos públicos conservando condiciones, límites, referencias y páginas. |
| 2. Mi contexto profesional | Más de 27 años en seguros | Formulo preguntas de negocio sin incorporar información interna ni atribuir aprobación a mi empresa. |
| 3. Mis fuentes y sus límites | Productos, versiones y cinco formatos | Distingo condicionado, metadatos y guía; no confundo cobertura descrita con contratación personal. |
| 4. Mi preparación | Extracción, página y fragmento | Explico qué conservo al fragmentar, qué se puede perder y por qué las fuentes repetidas no son independientes. |
| 5. Mi RAG básico | Recuperación y generación | Muestro cómo selecciono evidencia, genero afirmaciones citadas o me abstengo. Distingo BM25 de embeddings y recuperación híbrida. |
| 6. Mis primeros fallos | Comparación E16 y abstenciones por búsqueda incompleta | Una cita existente no demuestra que haya elegido la prestación preguntada. No llamo correcta a una respuesta incompleta. |
| 7. Mi mejora | Selección por producto, equilibrio y contexto de página | Demuestro el mismo módulo desde el notebook y desde Streamlit, sin inyectar páginas de referencia. |
| 8. Mi comparación de desarrollo | Resultados básicos y mejorados | Recupero todas las páginas en 13/17 frente a 16/17 y respondo 14/17 frente a 17/17; no interpreto esos recuentos como fidelidad perfecta. |
| 9. Mi demostración | Pregunta, evidencias, respuesta y revisión | Distingo ejemplo registrado, búsqueda nueva sin API y generación nueva con API. Muestro también una abstención. |
| 10. Mi evaluación final | Mi test separado y mi rúbrica | Completaré esta diapositiva cuando haya congelado y ejecutado el test. No presento las preguntas conocidas como test independiente. |
| 11. Mis límites y coste de la mejora | Mayor contexto, tokens y selección de cláusula | Conservo E16 como fallo y señalo omisiones de condiciones. Distingo robustez técnica de validez contractual. |
| 12. Mis conclusiones | Aprendizajes, utilidad y siguientes mejoras | Resumiré únicamente resultados comprobados y explicaré cómo limitaría el uso del asistente. |

## Mi demostración central con Streamlit

En la pantalla principal sencilla escribo la pregunta y enseño las respuestas por producto, con sus fuentes desplegables. Utilizo `demo_detallada.py` cuando necesito las pestañas de ejemplos y evaluación de los pasos siguientes.

1. Abro «Examino ejemplos registrados» y aclaro que no ejecuto una consulta nueva en esa pestaña.
2. Muestro E17: no puedo calcular una prima individual desde el condicionado.
3. Abro «Hago una consulta nueva» y ejecuto una comparación con la versión básica, sin activar API.
4. Ejecuto la misma pregunta con «Mejorada: productos y páginas equilibradas» y comparo las fuentes recuperadas.
5. Si decido consumir API, marco la casilla de generación y envío una consulta nueva. Identifico proveedor, modelo y citas; no muestro claves.
6. Abro «Interpreto mi evaluación» y explico qué mide cada recuento y qué no demuestra.
7. Conservo el caso E16 para explicar por qué falta revisar la prestación exacta, incluso después de una mejora.

## Mi apoyo con el notebook

Abro `notebooks/01_rag_guiado_y_demostracion.ipynb` para explicar qué hay detrás de la interfaz: formatos, fragmentación, búsqueda, contexto y evaluación. Ejecuto el bloque que compara búsquedas. Distingo métricas registradas de cálculos nuevos y dejo los bloques opcionales claramente identificados.

Usaré Colab si verifico antes el recorrido remoto y sus descargas. Hasta entonces lo presentaré como un notebook ejecutado localmente, sin atribuir una comprobación que no he realizado. No necesito mantener dos interfaces de demo: utilizo Streamlit y conservo Gradio como una herramienta que conozco de mi trabajo anterior.

## Mi apertura para ensayar

«Soy Araceli Fradejas Muñoz. En seguros, una respuesta útil no consiste solo en localizar una palabra como asistencia o recambios. Necesito identificar el producto, la prestación y sus condiciones. He construido este RAG con documentación pública para investigar cómo recuperar evidencia y responder con citas, reconociendo también cuándo no puedo hacerlo.»

## Mi cierre provisional para ensayar

«He conectado preparación documental, recuperación, generación y evaluación, y he comparado una versión básica con una mejora. He comprobado que responder más preguntas no equivale a acertarlas todas. Mi prioridad es conservar el alcance de las cláusulas y medir con preguntas separadas antes de extraer una conclusión final.»

Reescribiré este cierre después del test y mi revisión personal. No lo convertiré en una afirmación de calidad demostrada mientras esa evaluación esté pendiente.

## Qué revisaré antes de grabar

Fijaré la versión de código y resultados; revisaré personalmente las citas, el alcance contractual y mis explicaciones. Prepararé diapositivas legibles con fuentes y límites, ensayaré transiciones entre presentación, notebook y demo y comprobaré que no aparezcan datos privados ni credenciales. Citaré bibliotecas, modelos y asistencia de IA conforme a los requisitos académicos.
