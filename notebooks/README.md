# Cómo estudio y demuestro mi RAG

Soy Araceli Fradejas Muñoz. Abro `01_rag_guiado_y_demostracion.ipynb` y ejecuto de arriba abajo para explicar fuentes, fragmentación, recuperación, embeddings, generación y evaluación.

Preparo mi entorno local Python 3.12 con `python -m pip install -r requirements-notebooks.txt`. Necesito el corpus público preparado para la búsqueda. La opción de preparación descarga siete PDF desde sus URL registradas, comprueba hashes y utiliza Poppler. En Colab activo esa rama por defecto; si una fuente cambia de versión, detengo la preparación. En el cierre base he comprobado el recorrido local y remoto con las incidencias de descarga y extracción que detallo a continuación.

En el recorrido principal no consumo API ni reconstruyo embeddings: ejecuto BM25 y examino respuestas registradas, claramente identificadas. Para generar una respuesta nueva activo `CONSULTAR_API`; para reconstruir embeddings activo `RECONSTRUIR_VECTORIAL`. No doy esos bloques por ejecutados en las salidas guardadas.

He ejecutado las trece celdas de código del recorrido principal en Python 3.12.16 sin errores, sin llamadas API ni reconstrucción vectorial. Conservo el cuaderno ejecutado como evidencia local y publico la versión sin salidas para que pueda ejecutarse de nuevo. Añado una comprobación de versiones ya cargadas que pide reiniciar Colab tras cambiar dependencias.

He reconstruido páginas y fragmentos en una copia aislada del repositorio: seis descargas nuevas coinciden con sus hashes. El enlace corporativo de MAPFRE devuelve HTTP 403 el 5 de diciembre; para ese documento verifico la copia pública histórica conservada, sin afirmar una nueva descarga. Obtengo exactamente los hashes de páginas y fragmentos utilizados en la evaluación y vuelvo a ejecutar las trece celdas. Registro el detalle en [mi reproducción](../docs/reproduccion_publica_v1.json). He ejecutado las trece celdas en Colab con Python 3.13.18, tras reiniciar bibliotecas y cargar únicamente la copia pública histórica verificada de MAPFRE. Poppler 24.02.0 produce 812 fragmentos y el corpus difiere del test local con Poppler 26.10.0: la página PDF 53 de MAPFRE pasa de dos a tres ventanas. Conservo el aviso explícito y no atribuyo a esta extracción las métricas registradas del test. En esa comprobación inicial no reinstalé las dependencias vectoriales; el cierre posterior descrito al final sí incluye su instalación en un entorno nuevo. `ipykernel` instala el kernel; utilizo Jupyter o un editor de notebooks por separado.

Conecto este cuaderno con mi [demo Streamlit y sus límites](../docs/demo_streamlit.md). No redistribuyo PDF completos ni texto contractual completo en las salidas. Mantengo mis claves fuera de Git y utilizo exclusivamente información pública.

Después incorporo la preparación de lectura por columnas de V2. He comprobado su sintaxis, pero no he vuelto a ejecutar esa rama modificada en Colab. La [memoria única](../docs/memoria_comparador_rag.md#15-ejecución-en-google-colab) conserva las dos capturas de la ejecución remota base y los límites de la comprobación.


En el cierre posterior he ejecutado localmente las quince celdas del cuaderno actualizado en un entorno nuevo. Incorporo una búsqueda real de prestación específica y la lectura de las reservas V2 y V3, sin repetir llamadas API dentro del cuaderno. Conservo el cuaderno con salidas en local y publico la versión sin salidas. La instalación vectorial y la reconstrucción de ambos índices ya se han completado por separado, con resultados idénticos. Registro el alcance en [la ejecución final](../docs/ejecucion_notebook_final.json) y [la reproducción final](../docs/comprobacion_reproducibilidad_final.json). Las capturas remotas anteriores siguen correspondiendo a V1.


## Mi fase V4

Ejecuto V4_01_Comparacion, V4_02_Visualizacion, V4_03_Benchmark_LLM y V4_04_Evaluacion para leer resultados registrados, construir el semáforo y revisar los gráficos. Completo cuatro celdas de código por notebook, sin API. Incluyo preparación de repositorio y dependencias para Colab; mi comprobación registrada es local. No necesito claves para estos recorridos. La recomendación deja de formar parte de la interfaz y del recorrido de entrega actual.
