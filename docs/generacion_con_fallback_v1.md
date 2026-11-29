# Cómo genero respuestas con evidencias y una alternativa de proveedor

He conectado recuperación y generación con OpenAI y Gemini. He comprobado cinco llamadas reales: dos casos por proveedor por separado y una consulta completa con recuperación híbrida del índice multiformato. Son pruebas pequeñas de integración de desarrollo, no una evaluación representativa de calidad.

Utilizo únicamente preguntas y fragmentos de documentación pública. Mantengo las claves en `.env` local, excluido de Git, y no las incluyo en código, resultados ni mensajes de error.

## Qué modelos he configurado

Utilizo `gpt-5.4-mini-2026-03-17` como principal y `gemini-3.5-flash-lite` como alternativa. He comprobado que ambos aparecen entre los modelos accesibles con mis cuentas. Registro el modelo devuelto por cada respuesta, porque un alias de proveedor puede evolucionar.

He elegido modelos de tamaño y coste adecuados para una primera integración. No he demostrado que sean los mejores para seguros ni los he comparado con una batería de calidad. Consulto [la documentación de OpenAI](https://developers.openai.com/api/docs/models/gpt-5.4-mini) y [la ficha de Gemini](https://aistudio.google.com/docs/models/gemini-3.5-flash-lite).

## Cómo construyo cada consulta

Recupero hasta cinco fragmentos y asigno identificadores E1 a E5. Adjunto texto, documento, página PDF si existe, referencia de edición, tipo de fuente y origen. El mensaje de sistema exige utilizar solo esas evidencias, ignorar instrucciones contenidas en los documentos y reconocer cuando faltan datos.

Devuelvo JSON con tres campos: `abstencion`, `motivo` y `afirmaciones`. Cada afirmación contiene un texto y sus identificadores de evidencia. Rechazo respuestas sin estructura válida, afirmaciones sin cita e identificadores inexistentes. La abstención exige un motivo y una lista de afirmaciones vacía.

Esta validación comprueba estructura y referencias, no la relación semántica entre una afirmación y su cita. Una cita existente puede acompañar una conclusión incorrecta o demasiado amplia. Distingo metadatos y guía metodológica de cláusulas contractuales y no deduzco contratación de la aparición de una garantía.

En OpenAI utilizo Responses API con salida estructurada y `store=false`; en Gemini utilizo generateContent con JSON Schema. No activo búsqueda web ni herramientas externas del modelo. Consulto las referencias de [salidas estructuradas de OpenAI](https://developers.openai.com/api/docs/guides/structured-outputs) y [generación de Gemini](https://aistudio.google.com/api-reference/generate-content).

## Cuándo cambio de proveedor

Intento primero el proveedor principal. Solo pruebo el alternativo ante HTTP 429, errores HTTP 5xx, timeout o fallo de conexión. Realizo como máximo una llamada por proveedor y dos en total por consulta. Registro la secuencia de intentos y el motivo.

No cambio ante una abstención válida, una negativa de seguridad, JSON o citas inválidas, ni errores HTTP 400, 401 o 403. Así no utilizo el fallback para buscar otra respuesta que contradiga una abstención o el rechazo del primer proveedor. Si no obtengo una respuesta validada, devuelvo un error controlado.

He comprobado el cambio ante un HTTP 503 mediante una prueba simulada. Las llamadas reales a ambos proveedores funcionaron, por lo que no afirmo haber observado un failover real en producción. Tampoco he medido disponibilidad o resiliencia operacional.

## Qué he observado en las pruebas reales

| Mi prueba | OpenAI | Gemini |
| --- | --- | --- |
| Condiciones de recarga in situ en el documento Allianz Auto | Responde con evidencias existentes | Responde con evidencias existentes |
| Precio final exacto de un seguro anual no incluido en los documentos | Se abstiene | Se abstiene |

He contrastado la respuesta de cobertura con la página PDF 10 que había revisado visualmente. Ambos proveedores recogen las condiciones esenciales. En la primera respuesta de OpenAI aparece además una afirmación sobre la ausencia de otras condiciones en los extractos; la marco como necesitada de matiz y no la presento como garantía de exhaustividad contractual. Revisaré el prompt y evaluaré esa modificación en una fase nueva, sin alterar el registro de esta prueba.

El prompt solicita primera persona, pero los modelos no la mantienen en todas sus afirmaciones. Conservo los resultados originales como evidencia de ejecución y lo registraré como un criterio adicional al preparar ejemplos públicos y materiales de defensa.

También he probado el recorrido completo E5 multiformato más BM25 multiformato, fusión RRF, filtro de producto y generación con OpenAI. La consulta devuelve una respuesta estructurada con referencias de la página pertinente. Este único ejemplo comprueba integración; no demuestra calidad global del asistente multiformato.

Registro uso de tokens y latencia de cada llamada en `docs/pruebas_generacion_v1.json`. Las respuestas completas se conservan localmente en `results/`. No comparo proveedores por unas pocas latencias ni convierto estas dos abstenciones en una tasa de calidad general.

## Cómo ejecuto una consulta

Después de preparar los índices y configurar mis claves y modelos en `.env`, puedo utilizar BM25 sin dependencias adicionales de generación:

```bash
python src/generacion.py "Qué condiciones tiene la recarga in situ" --documento allianz_auto
```

Para probar un proveedor por separado:

```bash
python src/generacion.py "Cuál es el precio final exacto de mi seguro anual" --documento allianz_auto --proveedor gemini --sin-fallback
```

Para conectar recuperación híbrida y el índice multiformato utilizo las dependencias de `requirements-rag.txt` y la ruta del modelo local:

```bash
python src/generacion.py "Qué condiciones tiene la recarga in situ" --documento allianz_auto --recuperacion hibrida --corpus multiformato --modelo-local /ruta/al/snapshot
```

El comando `python src/probar_generacion.py` repite cuatro llamadas reales y consume las API configuradas. Las pruebas `python -m unittest discover -s tests -v` simulan proveedores y no consumen API. He comprobado dieciocho pruebas, incluyendo citas, abstención, errores no recuperables y fallback.

## Qué falta para evaluar mi asistente

Ampliaré preguntas, productos, comparaciones, exclusiones y casos sin respuesta. Separaré un test final antes de optimizar y evaluaré fidelidad afirmación por afirmación, citas, abstención, tiempos y coste. Mantengo pendientes la revisión exhaustiva de versiones y cláusulas y una mejora respaldada por evaluación más amplia.

```mermaid
flowchart TD
  A["Recupero fragmentos trazables"] --> B["Asigno evidencias y pido JSON"]
  B --> C["Consulto OpenAI principal"]
  C --> D{"¿Hay fallo transitorio?"}
  D -->|Sí| E["Consulto Gemini alternativo"]
  D -->|No| F["Valido estructura citas o abstención"]
  E --> F
  F --> G["Registro proveedor modelo uso y límites"]
```
