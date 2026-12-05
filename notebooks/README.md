# Cómo estudio y demuestro mi RAG

Soy Araceli Fradejas Muñoz. Abro `01_rag_guiado_y_demostracion.ipynb` y ejecuto de arriba abajo para explicar fuentes, fragmentación, recuperación, embeddings, generación y evaluación.

Preparo mi entorno local Python 3.12 con `python -m pip install -r requirements-notebooks.txt`. Necesito el corpus público preparado para la búsqueda. La opción de preparación descarga siete PDF desde sus URL registradas, comprueba hashes y utiliza Poppler. En Colab activo esa rama por defecto; si una fuente cambia de versión, detengo la preparación. He comprobado el recorrido con mi corpus local, no las descargas desde Colab.

En el recorrido principal no consumo API ni reconstruyo embeddings: ejecuto BM25 y examino respuestas registradas, claramente identificadas. Para generar una respuesta nueva activo `CONSULTAR_API`; para reconstruir embeddings activo `RECONSTRUIR_VECTORIAL`. No doy esos bloques por ejecutados en las salidas guardadas.

He ejecutado las trece celdas de código del recorrido principal en Python 3.12.16 sin errores, sin llamadas API ni reconstrucción vectorial. Conservo el cuaderno ejecutado como evidencia local y publico la versión sin salidas para que pueda ejecutarse de nuevo. Añado una comprobación de versiones ya cargadas que pide reiniciar Colab tras cambiar dependencias.

He reconstruido páginas y fragmentos en una copia aislada del repositorio: seis descargas nuevas coinciden con sus hashes. El enlace corporativo de MAPFRE devuelve HTTP 403 el 5 de diciembre; para ese documento verifico la copia pública histórica conservada, sin afirmar una nueva descarga. Obtengo exactamente los hashes de páginas y fragmentos utilizados en la evaluación y vuelvo a ejecutar las trece celdas. Registro el detalle en [mi reproducción](../docs/reproduccion_publica_v1.json). No afirmo haber ejecutado Colab ni reinstalado todas las dependencias vectoriales desde cero. `ipykernel` instala el kernel; utilizo Jupyter o un editor de notebooks por separado.

Conecto este cuaderno con mi [demo Streamlit y sus límites](../docs/demo_streamlit.md). No redistribuyo PDF completos ni texto contractual completo en las salidas. Mantengo mis claves fuera de Git y utilizo exclusivamente información pública.
