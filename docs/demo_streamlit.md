# Cómo utilizo mi demo Streamlit

Soy Araceli Fradejas Muñoz. Mi interfaz principal permite escribir una pregunta y consultar por separado los productos documentados. Si nombro compañías concretas, consulto las reconocidas; si no, consulto los seis productos disponibles. Identifico producto y modalidad y despliego las fuentes de cada respuesta.

Cada producto tiene su propia búsqueda y proceso de generación, con un máximo de dos productos concurrentes. Para preguntas de kilometraje, V2 prepara un borrador de Luna, valida las citas literales y solicita la revisión de Sol cuando procede; puede reparar una vez cada fase ante un rechazo local. El fallback puede añadir un intento alternativo ante un fallo técnico transitorio. Mi selector de nombres está limitado a mi corpus; no presupongo una interpretación general de negaciones o formulaciones complejas.

## Cómo preparo y abro la interfaz

Desde la raíz del proyecto, con mi entorno Python y el corpus preparado según el README y el notebook:

```bash
python -m pip install -r requirements-demo.txt
python -m streamlit run streamlit_app.py --server.address 127.0.0.1 --server.port 8501 --browser.gatherUsageStats false
```

Abro `http://127.0.0.1:8501`. Configuro las claves en mi `.env` local, excluido de Git. Al pulsar «Consulto las compañías» genero respuestas nuevas y consumo API; no introduzco datos personales ni claves en la pregunta.

Conservo una interfaz detallada para examinar ejemplos registrados, buscar sin generación y comparar resultados:

```bash
python -m streamlit run demo_detallada.py --server.address 127.0.0.1 --server.port 8502 --browser.gatherUsageStats false
```

En la vista detallada puedo consultar ejemplos históricos sin corpus ni claves. Para búsquedas nuevas necesito los documentos preparados y para generación nueva necesito activar API. Distingo esa vista de la interfaz principal, cuyo botón sí genera.

## Cómo interpreto las respuestas

Consulto las fuentes y verifico la prestación, su ámbito, condiciones y límites. No interpreto una abstención como ausencia de cobertura ni un fallo técnico como una conclusión contractual. Las modalidades no son necesariamente equivalentes y no puedo confirmar garantías contratadas por una persona.

He publicado y comprobado [la demo pública](https://comparador-seguros-auto-araceli.streamlit.app). En la comparación de asistencia posterior a la corrección V2 obtengo seis respuestas sin abstenciones ni incidencias visibles en esa ejecución. Documento el método, las capturas y sus límites en el [Anexo E de la memoria](memoria_comparador_rag.md#anexo-e-corrección-v2-y-comprobación-pública). Las métricas del test reservado pertenecen a V1 y no las traslado a esta regresión conocida.
