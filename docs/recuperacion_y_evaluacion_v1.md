# Cómo preparo y evalúo mi primera recuperación documental

Conservo este documento como registro de su fase y configuración originales. Consulto el alcance actual, la generación conectada y la prueba reservada en [mi estado de validación](estado_validacion.md) y [mi memoria](memoria_comparador_rag.md); no interpreto sus tareas futuras históricas como el estado actual.

He implementado la extracción por páginas, la fragmentación y una búsqueda léxica BM25 local. Esta es mi referencia inicial para comparar después la recuperación vectorial y la generación de respuestas. Todavía no he conectado un modelo generativo ni medido la fidelidad de respuestas automáticas.

## Qué documentos utilizo en esta primera versión

He seleccionado técnicamente siete PDF candidatos: Mutua Todo Riesgo, Allianz Auto, generales y complementarias de Línea Directa, MAPFRE ME000Q, Mi Coche Direct y Génesis Auto. Cubren una muestra de productos de seis ámbitos de grupo o marca; no representan modalidades homogéneas ni un ranking primario ICEA confirmado. Direct no es Línea Directa y Génesis no representa todos los productos Generali.

Conservo 311 páginas físicas de PDF y genero 811 fragmentos. Ocho páginas presentan menos de diez tokens extraídos y no las indexo; mantengo su número en el inventario. No he aplicado OCR ni puedo descartar contenido gráfico no extraído por ese criterio. La revisión visual completa de los siete PDF sigue pendiente.

He revisado visualmente las siete páginas utilizadas como referencia de desarrollo. Distingo página PDF de numeración impresa: por ejemplo, la página PDF 17 de Mutua presenta las páginas impresas 32 y 33. No aplico un desplazamiento universal al convertir una numeración en otra.

## Cómo extraigo y fragmento

Compruebo el hash del original antes de extraer. Utilizo `pdftotext` en su orden de lectura predeterminado, conservando los saltos de página. Verifico el número de páginas contra el manifiesto, uno las palabras partidas por guion al final de línea y normalizo espacios. No utilizo la salida con columnas alineadas mediante espacios como si fuera una secuencia de lectura fiable.

Divido cada página en ventanas de 220 palabras y un solapamiento de 40. Ningún fragmento cruza páginas ni documentos. Cada uno conserva un identificador estable, página PDF, URL, referencia de edición y SHA256 del original. La fragmentación fija es una referencia sencilla: puede cortar una cláusula o separar una exclusión de la garantía y no resuelve por sí sola la estructura contractual.

Conservo el texto y los fragmentos en `data/processed/`, fuera del control de versiones. En el repositorio publico código, metadatos, preguntas propias y resultados agregados, no los PDF ni el texto íntegro de los condicionados.

## Cómo calculo la puntuación BM25

Convierto texto y consulta a minúsculas, retiro acentos y separo secuencias alfanuméricas. No aplico stemming ni elimino palabras frecuentes. Cada término distinto de la consulta contribuye una vez a la suma; repetirlo en la pregunta no multiplica su peso.

Para un término calculo `idf = ln(1 + (N - df + 0,5) / (df + 0,5))`, donde N es el número de fragmentos y df el número de fragmentos que contienen ese término. Así un término raro puede aportar más que uno frecuente. Para su contribución utilizo `idf × tf × (k1 + 1) / (tf + k1 × (1 - b + b × longitud / longitud_media))`. Sumo las contribuciones de los términos de la consulta.

Fijo k1 en 1,5 y b en 0,75 antes de evaluar. k1 regula la saturación de frecuencia y b el ajuste por longitud. No he demostrado que sean óptimos ni los presento como los valores predeterminados de Lucene. Consulto su documentación para contrastar la definición de IDF y el significado de esos parámetros; mi implementación es propia en Python y no ejecuta Lucene. [Consulto la referencia BM25](https://lucene.apache.org/core/10_3_1/core/org/apache/lucene/search/similarities/BM25Similarity.html).

Ordeno los fragmentos por puntuación descendente, con un desempate estable por identificador. Devuelvo los cinco primeros con puntuación positiva. Una puntuación alta no es una probabilidad de verdad, de cobertura ni de contratación. Si no hay coincidencias léxicas devuelvo una lista vacía, pero eso no constituye una política de abstención semántica validada.

## Qué he fijado antes de evaluar

Conservo el protocolo, las preguntas de desarrollo, el código y las pruebas en el commit 295a1db, anterior a la ejecución de las métricas. He fijado 14 preguntas, dos por documento, centradas en una página revisada por PDF. Son preguntas dirigidas a partir de cláusulas leídas y con bastante coincidencia léxica; no constituyen una muestra representativa ni un conjunto de test.

He redactado respuestas de referencia breves y parafraseadas para orientar una futura evaluación de generación. En esta fase no las utilizo para puntuar respuestas: únicamente compruebo qué página recupero. Mantengo pendiente la revisión personal de la autora antes de la entrega.

Comparo dos condiciones: buscar en todo el corpus y filtrar por el documento identificado en la pregunta. El filtro utiliza un dato de alcance conocido por la pregunta; no he implementado un sistema que adivine automáticamente el producto. Mantengo las estadísticas BM25 del corpus completo en ambas condiciones.

## Qué resultados he obtenido

| Mi condición | Aciertos de página entre los cinco primeros | Tasa de acierto | Media del recíproco del primer rango relevante entre los cinco primeros |
| --- | --- | --- | --- |
| Sin filtro | 13 de 14 | 92,86 % | 0,7500 |
| Con documento indicado | 14 de 14 | 100,00 % | 0,8690 |

Una pregunta acierta si entre sus cinco fragmentos aparece al menos uno del documento y de la página de referencia. Para el recíproco asigno uno si el primer acierto está en posición uno, un medio si está en dos, y así sucesivamente; asigno cero si no aparece entre los cinco primeros. Promedio sobre las 14 preguntas. La cobertura de páginas coincide aquí con la tasa de acierto porque cada pregunta tiene una sola página anotada.

Estas métricas pueden considerar acertado un fragmento de la página correcta que no contenga toda la cláusula necesaria. No son precisión de respuesta, fidelidad, recuperación completa de evidencias ni evaluación de comparaciones entre productos. Los fragmentos solapados pueden repetir una misma página dentro de los cinco resultados.

La pregunta que falla sin filtro pide el ámbito territorial y el inicio de asistencia de Génesis. Los primeros resultados incluyen páginas de otras entidades y páginas de Génesis diferentes a la referencia 21. Con el filtro, la página relevante sí aparece. Registro este error para estudiar metadatos y recuperación semántica; no retoco ahora el método ni las preguntas para ocultarlo.

## Cómo compruebo y reproduzco el proceso

Necesito Python 3 y Poppler (`pdftotext` y `pdfinfo`). No necesito una clave API para esta fase. Desde la raíz del repositorio ejecuto:

```bash
python src/auditar_catalogo.py --directorio-originales /ruta/local/a/mis/originales
python src/recuperacion.py preparar --directorio-originales /ruta/local/a/mis/originales
python -m unittest discover -s tests -v
python src/evaluar_recuperacion.py
python src/recuperacion.py buscar "asistencia recarga vehículo eléctrico" --documento allianz_auto
```

La búsqueda muestra fragmentos del corpus local, sus páginas y enlaces. La evaluación guarda detalles sin texto en `results/` y un resumen versionado en `docs/resultados_recuperacion_v1.json`. Registro hashes de protocolo, preguntas y corpus. Si cambia el corpus o el protocolo, detengo la evaluación hasta preparar una versión coherente.

Compruebo con pruebas sintéticas la normalización de acentos, el solapamiento, los filtros, las citas, las consultas vacías de coincidencias, los parámetros inválidos y la repetición de palabras en la consulta. Estos controles no sustituyen la evaluación de documentos reales ni la revisión de extracción en columnas.

Al comprobar la reproducción entre procesos detecté diferencias mínimas de coma flotante por sumar los términos de un conjunto sin orden estable. He fijado el orden alfabético de esa suma, sin modificar parámetros ni preguntas. Después he reproducido sin diferencias los cinco archivos de extracción y evaluación en dos ejecuciones completas. Las seis pruebas pasan, incluyendo un ejemplo de puntuación calculado a mano.

## Cómo continuaré sin confundir fases

Construiré una evaluación más amplia con preguntas de comparación, exclusiones, límites, negaciones y casos sin respuesta. Separaré un test final antes de optimizar el RAG. Compararé recuperación vectorial e híbrida con esta referencia, manteniendo las versiones y anotaciones.

Después incorporaré generación con citas comprobables y evaluaré cada afirmación contra su evidencia, además de la abstención correcta, latencia y coste. No deduciré que una garantía está contratada por aparecer en un condicionado y no presentaré el resultado como una recomendación personalizada de seguro.

```mermaid
flowchart TD
  A["Compruebo originales y versiones"] --> B["Extraigo y conservo páginas PDF"]
  B --> C["Fragmento y guardo trazabilidad"]
  C --> D["Recupero con BM25 local"]
  D --> E["Mido páginas en desarrollo"]
  E --> F["Registro errores y limitaciones"]
  F --> G["Compararé recuperación vectorial e híbrida"]
  G --> H["Añadiré generación y evaluación de respuestas"]
```

He continuado con [mi comparación vectorial e híbrida](comparacion_vectorial_v1.md), manteniendo los mismos fragmentos y preguntas para esta fase de desarrollo.
