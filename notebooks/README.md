# Cómo estudio y demuestro mi RAG

Soy Araceli Fradejas Muñoz. Abro `01_rag_guiado_y_demostracion.ipynb` y ejecuto de arriba abajo para explicar fuentes, fragmentación, recuperación, embeddings, generación y evaluación.

Preparo mi entorno local Python 3.12 con `python -m pip install -r requirements-notebooks.txt`. Necesito el corpus público preparado para la búsqueda. La opción de preparación descarga siete PDF desde sus URL registradas, comprueba hashes y utiliza Poppler. En Colab activo esa rama por defecto; si una fuente cambia de versión, detengo la preparación. He comprobado el recorrido con mi corpus local, no las descargas desde Colab.

En el recorrido principal no consumo API ni reconstruyo embeddings: ejecuto BM25 y examino respuestas registradas, claramente identificadas. Para generar una respuesta nueva activo `CONSULTAR_API`; para reconstruir embeddings activo `RECONSTRUIR_VECTORIAL`. No doy esos bloques por ejecutados en las salidas guardadas.

He ejecutado el recorrido principal en un kernel local nuevo y he guardado sus salidas. No afirmo haber comprobado una instalación desde cero ni la rama Colab. `ipykernel` instala el kernel; utilizo Jupyter o un editor de notebooks por separado.

Conecto este cuaderno con mi [demo Streamlit y guion de defensa](../docs/demo_y_guion_defensa.md). No redistribuyo PDF completos ni texto contractual completo en las salidas. Mantengo mis claves fuera de Git y utilizo exclusivamente información pública.
