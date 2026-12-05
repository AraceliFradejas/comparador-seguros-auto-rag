# Cómo comparo mi búsqueda léxica vectorial e híbrida

Conservo este documento como registro de su fase y configuración originales. Consulto el alcance actual, la generación conectada y la prueba reservada en [mi estado de validación](estado_validacion.md) y [mi memoria](memoria_comparador_rag.md); no interpreto sus tareas futuras históricas como el estado actual.

He incorporado embeddings multilingües y dos índices Qdrant persistentes en local. Uno contiene los 811 fragmentos PDF de mi referencia BM25 y permite una comparación con el mismo corpus. El otro contiene 837 fragmentos multiformato, incluyendo páginas, metadatos, texto HTML y mi guía. No mezclo la evaluación PDF con una búsqueda en el corpus ampliado.

## Qué modelo utilizo y por qué

Utilizo multilingual-e5-small de intfloat, mediante la exportación ONNX cuantizada publicada por Xenova. Identifico la revisión `761b726dd34fb83930e26aab4e9ac3899aa1fa78` y los hashes del modelo y el tokenizador. No he entrenado este modelo ni atribuyo su autoría al TFM.

He elegido una opción multilingüe compacta para procesar documentación en español con CPU local y sin una API de embeddings. El archivo ONNX ocupa aproximadamente 118 MB y el tokenizador unos 17 MB. Es una decisión de recursos, no una demostración de que sea el mejor modelo para lenguaje contractual. La cuantización puede afectar a la representación respecto al modelo original.

Sigo la distinción entre los prefijos `query: ` para preguntas y `passage: ` para documentos, incluso en español. Calculo 384 componentes por fragmento, agrupación media con máscara de atención y normalización L2. El límite es de 512 tokens. [Consulto la ficha del modelo original](https://huggingface.co/intfloat/multilingual-e5-small) y [la exportación concreta](https://huggingface.co/Xenova/multilingual-e5-small/tree/761b726dd34fb83930e26aab4e9ac3899aa1fa78).

He detectado tres fragmentos que superan ese límite, tanto en el corpus PDF como en el multiformato; el máximo es de 548 tokens sin truncar. Conservo el texto completo, pero el embedding solo representa su inicio. Al medir las longitudes descuento los tokens de relleno mediante la máscara de atención: contar el tamaño de una secuencia rellenada habría sobreestimado el número de fragmentos truncados.

## Cómo almaceno y recupero los vectores

Utilizo Qdrant en modo local con persistencia, sin servidor ni cuenta cloud. Cada punto conserva el fragmento y sus referencias; las colecciones están bajo `data/index/`, fuera de Git. Compruebo que los vectores sean finitos, tengan la dimensión esperada y estén normalizados. [Consulto la documentación del cliente local](https://github.com/qdrant/qdrant-client).

Comparo por similitud coseno. Con vectores normalizados, el producto escalar permite interpretar su cercanía geométrica, pero la puntuación no es una probabilidad de cobertura o de verdad. Mantengo disponible el filtro por documento; no lo presento como una identificación automática del producto de la pregunta.

En la colección multiformato conservo el tipo de registro y las procedencias. He comprobado una consulta de edición que recupera los metadatos de Mi Coche Direct. Son comprobaciones de integración, no una evaluación de respuestas ni evidencia suficiente de que el enrutamiento por tipo ya esté resuelto. No he conectado aún un generador LLM.

## Cómo combino BM25 y vectores

Recupero veinte candidatos por método y aplico una fusión por rangos, RRF, con pesos iguales. Para cada fragmento sumo `1 / (60 + rango)` por cada lista donde aparece. Los rangos empiezan en uno y desempato por identificador. Así combino posiciones sin sumar directamente magnitudes BM25 y coseno que tienen escalas diferentes. Implemento la fusión en Python; no utilizo el valor predeterminado de una fusión del servidor. [Consulto el principio de RRF en Qdrant](https://qdrant.tech/documentation/hybrid-queries/).

He fijado modelo, parámetros, candidatos y métricas en `docs/protocolo_vectorial_v1.json`, commit f1313cf, antes de calcular esta comparación. Ya conocía los resultados de desarrollo BM25 previos; esta fase sigue siendo desarrollo, no un test independiente.

## Qué resultados obtengo

| Mi condición | Mi método | Páginas acertadas entre los cinco primeros | MRR a cinco resultados |
| --- | --- | --- | --- |
| Sin filtro | BM25 | 13 de 14 | 0,7500 |
| Sin filtro | Vectorial coseno | 11 de 14 | 0,6250 |
| Sin filtro | Híbrido RRF | 13 de 14 | 0,7738 |
| Con documento indicado | BM25 | 14 de 14 | 0,8690 |
| Con documento indicado | Vectorial coseno | 12 de 14 | 0,8214 |
| Con documento indicado | Híbrido RRF | 14 de 14 | 0,8595 |

El vectorial solo empeora en esta muestra. El híbrido mejora ligeramente el rango medio sin filtro y mantiene los aciertos de BM25; con filtro mantiene los aciertos, pero empeora el rango medio. No puedo concluir que una alternativa gane en general ni que estos resultados demuestren más precisión de las respuestas.

La muestra contiene catorce preguntas dirigidas, con coincidencia léxica elevada y una página anotada por pregunta. Acierto de página no significa que recupere toda la cláusula, sus excepciones y sus dependencias. Necesito más preguntas, comparaciones y casos sin evidencia, además de un test separado antes de optimizar.

## Cómo reproduzco esta fase

Utilizo Python 3.12 y las versiones comprobadas en `requirements-rag.txt`. Después de preparar el corpus PDF y multiformato, instalo las dependencias y descargo la revisión fija:

```bash
python -m pip install -r requirements-rag.txt
python src/descargar_embeddings.py --destino data/index/modelos
```

Con la ruta local devuelta por la descarga ejecuto:

```bash
python src/vectorial.py --modelo-local /ruta/al/snapshot
python src/evaluar_vectorial.py --modelo-local /ruta/al/snapshot
python -m unittest discover -s tests -v
```

Para una consulta multiformato utilizo:

```bash
python src/vectorial.py --modelo-local /ruta/al/snapshot --corpus multiformato --pregunta "Cuál es la edición del documento Mi Coche Direct"
```

El primer comando de indexación reconstruye únicamente las dos colecciones de esta versión local; no modifica originales. Registro el hash de las entradas y del protocolo y rechazo consultar con un modelo o corpus distinto al indexado. Conservo matrices de embeddings para poder comprobar su dimensión y su identidad, sin publicarlas ni publicar texto íntegro de las aseguradoras.

## Cómo preparo la siguiente fase de generación

He dejado `.env.example` como plantilla y `.env` local excluido de Git para las claves OpenAI y Gemini. Configuraré mis claves localmente. Todavía no he realizado llamadas generativas ni validado el fallback. Prepararé OpenAI como proveedor principal y Gemini como alternativa ante un fallo de llamada, conservando proveedor, modelo y motivo del cambio en los resultados.

La comprobación de citas deberá distinguir una referencia existente de una afirmación respaldada: que el modelo cite un fragmento real no demuestra por sí solo que su conclusión sea correcta.

```mermaid
flowchart TD
  A["Conservo fragmentos y procedencias"] --> B["Calculo embeddings multilingües locales"]
  B --> C["Guardo índices PDF y multiformato separados"]
  C --> D["Comparo BM25 coseno y RRF en desarrollo"]
  D --> E["Documento mejoras y empeoramientos"]
  E --> F["Prepararé generación con citas y fallback"]
  F --> G["Evaluaré fidelidad abstención tiempo y coste"]
```
