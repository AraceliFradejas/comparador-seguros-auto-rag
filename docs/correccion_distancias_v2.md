# Cómo corrijo mi comparación de asistencia en viaje

Soy Araceli Fradejas Muñoz. Conservo la versión pública anterior en la etiqueta `rag-v1-publica-2026-12-05` (commit `6193b86`) y sus capturas originales. Mi corrección de desarrollo llega al código `f8fa500`. No sustituyo sus respuestas ni atribuyo a esta versión el resultado reservado de 17/20 de V1.

## Qué causas corrijo

Mi búsqueda anterior seleccionaba cinco páginas y dejaba fuera cláusulas de personas, excepciones y continuaciones. Para preguntas de distancia relacionadas con asistencia, recupero páginas mediante cuatro consultas BM25 y fusiono sus rangos con RRF: sumo 1/(60+rango). Priorizo cláusulas con unidades de distancia y asistencia, incorporo continuaciones y remisiones explícitas a artículos y excluyo encabezamientos de índice. Limito el contexto a doce páginas y 1.200 palabras por página. No codifico números de página ni kilometrajes por aseguradora. Las demás preguntas mantienen la ruta anterior.

Detecto también un problema anterior al modelo: la extracción intercalaba columnas o páginas enfrentadas. Uso `pdftotext -bbox-layout` para conservar primero la columna izquierda y después la derecha cuando mi heurística detecta dos columnas separadas. Exijo al menos ocho líneas por columna, como máximo un 12 % de líneas que crucen el centro y ninguna línea cruzada en el cuerpo central. No fuerzo las tablas anchas a ese orden. Con Poppler 26.10.0 genero 97 sustituciones de lectura sobre 311 páginas; conservo intactos los JSONL originales y registro el nuevo hash en `preparacion_lectura_columnas_v2.json`.

Contrasto visualmente los pasajes críticos de Mutua, página PDF 18, y Línea Directa, página PDF 6, con sus originales públicos. En Mutua, el requisito de más de 25 km —10 km en islas— introduce los servicios a ocupantes y continúa en la columna siguiente, incluidos los gastos de hotel descritos allí. En Línea Directa separo la continuación del artículo 5 de los servicios del artículo 8. No afirmo haber auditado visualmente las 97 páginas reordenadas. La detección sigue siendo heurística.

## Cómo genero y compruebo la respuesta

Para esta ruta, preparo un borrador con OpenAI Luna y, si supera mis comprobaciones locales sin abstención, solicito una revisión con `gpt-6.2-sol`, usando las mismas evidencias. No consulto Internet ni añado conocimiento contractual externo durante esa revisión. Utilizo la misma cuenta y clave de OpenAI; no expongo credenciales en el repositorio.

Exijo JSON estructurado y anclas literales de 20 a 650 caracteres para cada referencia. Normalizo espacios, acentos y tipografía; las omisiones explícitas solo se admiten si sus fragmentos aparecen en orden. Puedo corregir un identificador cuando la cita coincide de forma única con otra evidencia recuperada o repartir una cita entre dos páginas contiguas del mismo PDF. Registro esos ajustes; no compongo citas con páginas arbitrarias. Compruebo que las distancias afirmadas figuren en el texto completo de las evidencias citadas. Una ancla acredita presencia de palabras, no implicación semántica.

Permito una única reparación de contenido tras un rechazo local del borrador y otra tras un rechazo de su revisión. Registro intentos rechazados y consumo disponible. Esta reparación no es fallback de proveedor. Gemini solo actúa como alternativa técnica ante timeout, conexión, HTTP 429 o 5xx; no sustituye una abstención, un error de credenciales o una interpretación insatisfactoria. Si la revisión falla, muestro la incidencia y no el borrador sin revisar.

Para preguntas sobre el inicio de cobertura, pido hasta seis afirmaciones centradas en vehículo, personas, islas, modalidades y umbrales específicos de robo u hotel. Registro como diagnóstico las distancias del contexto que no se resumen: pueden corresponder a otras prestaciones y no las convierto automáticamente en errores. La segunda lectura de Sol pertenece a la misma familia de modelos; no equivale a evaluación independiente. Esta ruta aumenta llamadas y latencia respecto de V1.

## Qué he ejecutado durante la corrección

He superado 80 pruebas de código, incluidas citas, unidades implícitas, continuaciones, reparación acotada, orden de columnas y restauración del corpus cifrado con sus tres archivos. No confundo ese recuento con exactitud contractual.

Conservo un historial de desarrollo: las primeras cuatro iteraciones produjeron respectivamente 2/6, 4/6, 5/6 y 1/6 respuestas aceptadas por el validador de cada iteración. El control de exhaustividad de la cuarta era excesivo porque incluía umbrales de otras prestaciones; lo transformo en diagnóstico. Las siguientes dos iteraciones produjeron 6/6 respuestas revisadas, pero todavía detecté un error de alcance del hotel de Mutua por el orden de columnas. Esos recuentos no miden respuestas semánticamente correctas. El archivo interno denominado `revision_distancias_v2_final.json` corresponde a esa fase anterior a la corrección de columnas; no lo presento como resultado definitivo.

Después de corregir las columnas ejecuto una regresión local específica de Mutua y Línea Directa: ambas respuestas pasan las comprobaciones y la revisión de Sol. Contrasto los umbrales y su asociación a las prestaciones indicadas. Registro código, corpus, preguntas, intentos y modelos en el manifiesto de esta corrección. No sumo ejecuciones de distintas versiones como si fueran un único test final.

He actualizado la preparación del notebook para generar también el archivo de lectura por columnas después del corpus base. La ejecución anterior de trece celdas en Colab sigue siendo evidencia de V1; no afirmo haber vuelto a ejecutar esta rama modificada en Colab.

## Qué mantengo como límite

Esta pregunta ya es conocida y ha guiado mis correcciones: la utilizo como regresión de desarrollo, no como nuevo conjunto reservado. Mantengo los resultados históricos y necesito una nueva reserva independiente antes de publicar una nueva métrica final de generalización. Conservo pendiente mi revisión personal de autora y el contraste exhaustivo de afirmaciones accesorias. Comparo productos y ediciones concretos, no todas las pólizas de un grupo ni garantías contratadas por una persona.

[Consulto mi demostración original y los trece pasajes públicos de referencia](demostracion_asistencia_km.md).

## Qué compruebo después en la URL pública

Después de reiniciar la aplicación para sustituir los módulos importados de V1, ejecuto la misma pregunta completa para los seis productos. Obtengo seis respuestas, sin abstenciones ni incidencias visibles en esta ejecución. Contrasto de forma asistida los umbrales centrales con los pasajes públicos ya documentados en el Anexo D. No doy por revisadas exhaustivamente todas las afirmaciones accesorias. La interfaz no expone tokens o modelo efectivo; registro los modelos en la regresión local y no atribuyo a la captura datos que no muestra.

| Mi producto | Qué compruebo en esta ejecución |
| --- | --- |
| Mutua Madrileña | Vehículo km 0; incidencia del vehículo para ocupantes >25 km, >10 en islas; hotel dentro de ese ámbito. |
| MAPFRE | Artículos 53 y 54 desde km 0; artículo 55 fuera de población y desde km 15, incluido su apartado B. |
| Allianz | Vehículo km 0; personas >25 km, >15 en islas; distingo asistencia sanitaria en el extranjero. |
| Direct AXA | Estándar y Completa desde km 0; traslado por robo >15 km; hotel Completa >100 km. |
| Génesis Generali | Vehículo y personas desde km 0, con ámbitos distintos y gastos médicos en el extranjero. |
| Línea Directa | Vehículo km 0; personas desde 25 km Península y 10 km Baleares/Canarias; contratación opcional expresa. |

![Conservo mi captura pública V2 de Mutua Madrileña. Vehículo km 0; incidencia del vehículo para ocupantes >25 km, >10 en islas; hotel dentro de ese ámbito.](evidencias/correccion_distancias_v2_2026_12_05/01_mutua_v2.png)

![Conservo mi captura pública V2 de MAPFRE. Artículos 53 y 54 desde km 0; artículo 55 fuera de población y desde km 15, incluido su apartado B.](evidencias/correccion_distancias_v2_2026_12_05/02_mapfre_v2.png)

![Conservo mi captura pública V2 de Allianz. Vehículo km 0; personas >25 km, >15 en islas; distingo asistencia sanitaria en el extranjero.](evidencias/correccion_distancias_v2_2026_12_05/03_allianz_v2.png)

![Conservo mi captura pública V2 de Direct AXA. Estándar y Completa desde km 0; traslado por robo >15 km; hotel Completa >100 km.](evidencias/correccion_distancias_v2_2026_12_05/04_direct_v2.png)

![Conservo mi captura pública V2 de Génesis Generali. Vehículo y personas desde km 0, con ámbitos distintos y gastos médicos en el extranjero.](evidencias/correccion_distancias_v2_2026_12_05/05_genesis_v2.png)

![Conservo mi captura pública V2 de Línea Directa. Vehículo km 0; personas desde 25 km Península y 10 km Baleares/Canarias; contratación opcional expresa.](evidencias/correccion_distancias_v2_2026_12_05/06_linea_directa_v2.png)

![Compruebo que mis fuentes de Línea Directa incluyen ahora las páginas PDF 6 y 7 junto con su referencia pública.](evidencias/correccion_distancias_v2_2026_12_05/07_fuentes_linea_directa_v2.png)

Conservo las siete capturas originales con SHA-256 en `docs/evidencias/correccion_distancias_v2_2026_12_05/manifest.json`, así como el resumen de la regresión local de dos productos y las huellas de las iteraciones de desarrollo. Los trece detalles de condicionados del Anexo D siguen siendo mis fuentes de contraste; no los descargo ni los altero para esta corrección.
