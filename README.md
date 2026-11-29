# Comparador de seguros de autos mediante RAG

**Autora: Araceli Fradejas Muñoz**  
Trabajo Fin de Máster — Máster de Data Science con IA, BIG school.

En este proyecto comparo coberturas, exclusiones y límites a partir de documentación pública de seguros de automóviles en España. Mi objetivo es ofrecer respuestas que citen el documento y la página utilizados.

## Por qué he elegido este proyecto

Mi trayectoria de más de 27 años en Línea Directa, desde la venta de pólizas hasta el liderazgo de proyectos estratégicos, motiva mi interés por explicar con claridad qué cubre un seguro y en qué condiciones. Con este proyecto quiero aplicar Data Science e IA a la consulta trazable de documentación pública.

Mi perspectiva comercial me lleva a plantear preguntas concretas sobre coberturas, exclusiones y límites. Mi perspectiva de liderazgo de proyectos me lleva a exigir versiones identificadas, evidencia verificable y una respuesta prudente cuando no dispongo de información suficiente. Convertiré esa perspectiva en criterios de evaluación del RAG; no doy por demostrada su calidad antes de implementarlo y medirlo.

Desarrollo este TFM a título personal, exclusivamente con documentación pública. No atribuyo a Línea Directa la aprobación ni la validación del trabajo. Evitaré que mi vinculación profesional condicione las comparaciones: aplicaré el mismo protocolo a todas las entidades.

Explico [cómo conecto mi trayectoria y mis experiencias públicas con los dos proyectos](docs/mi_trayectoria_y_defensa.md).

## Objetivo y alcance

Construiré y evaluaré un sistema de generación aumentada por recuperación (RAG) para consultar y comparar documentos de productos de autos. Comprobaré que cada respuesta identifique su evidencia y reconozca cuándo el corpus no contiene información suficiente.

Considero una muestra provisional de Mutua Madrileña, MAPFRE, Allianz, Generali, AXA y Línea Directa. Fijaré la selección definitiva tras contrastar el ranking primario de ICEA y la disponibilidad documental. No presentaré esta lista como un ranking confirmado y distinguiré grupo asegurador, entidad jurídica, marca, producto y modalidad.

Buscaré la versión más reciente que pueda localizar de cada condicionado y registraré su referencia y fecha. No asumiré que una versión histórica sigue vigente ni que un folleto comercial equivale al condicionado general.

## Método previsto

1. Catalogaré los documentos con URL oficial, fecha de consulta, referencia, edición y hash.
2. Extraeré el texto conservando páginas, secciones y cláusulas.
3. Crearé un RAG básico con recuperación vectorial y citas verificables.
4. Compararé mejoras de fragmentación, filtros y reordenación de resultados.
5. Evaluaré recuperación, fidelidad de las respuestas, citas, abstención, latencia y coste.

Incluiré en la evaluación comparaciones, exclusiones, límites numéricos y preguntas sin respuesta en el corpus. Separaré el conjunto de desarrollo del conjunto final de evaluación.

He implementado [mi preparación de cinco formatos](docs/ingesta_multiformato.md): PDF, HTML, CSV, JSON y Markdown. Distingo páginas documentales, metadatos y guía metodológica. Unifico 17 representaciones repetidas de JSON y CSV y conservo 330 registros locales. He integrado esta salida en un índice vectorial local separado del corpus PDF de comparación. He conectado [generación con citas y fallback](docs/generacion_con_fallback_v1.md), con cinco llamadas reales de integración; la evaluación amplia de respuestas sigue pendiente.

## Organización local

- En `docs/` documentaré el alcance y el catálogo de fuentes y versiones.
- En `data/` organizaré los originales y el texto procesado, fuera del control de versiones por defecto.
- En `src/` desarrollaré la ingestión, la recuperación y la generación.
- En `evaluation/` mantendré las preguntas de referencia y el protocolo de evaluación.
- En `results/` guardaré las métricas y los ejemplos trazables.

## Estado

He preparado [mi catálogo documental preliminar y su auditoría reproducible](docs/catalogo_documental.md): 17 referencias y 16 PDF locales con hashes y número de páginas comprobados. Mantengo 13 candidatos documentales, dos copias excluidas, un documento auxiliar y una referencia sin original local. La selección comparable y la revisión íntegra de cláusulas siguen pendientes. He implementado [mi primera extracción por páginas y recuperación BM25](docs/recuperacion_y_evaluacion_v1.md) sobre 7 PDF, 311 páginas y 811 fragmentos. En 14 preguntas de desarrollo localizo la página de referencia entre los cinco primeros resultados en 13 casos sin filtro y 14 con el documento indicado. He conectado generación LLM con citas y validación de estructura, pendiente de evaluación semántica amplia.

## Autoría y procedencia

Soy **Araceli Fradejas Muñoz**, autora de este TFM. Citaré las fuentes, las bibliotecas y las adaptaciones de código que utilice. Documentaré el uso de herramientas de IA conforme a las normas académicas aplicables y revisaré los resultados reproducibles antes de formular mis conclusiones.

Utilizaré exclusivamente información pública. No incorporaré datos internos de aseguradoras ni materiales docentes del campus. Respetaré los derechos de los documentos de terceros y comprobaré sus condiciones de uso antes de redistribuirlos. Limitaré las respuestas a lo acreditado por las versiones incluidas en el corpus.

## Cómo conecto mi formación anterior con este TFM

He preparado [un mapa de conexiones con mis ejercicios de ENEB](docs/conexiones_eneb.md). Relaciono estrategia, CRISP-DM, trazabilidad, indicadores y gestión de proyectos con mi trabajo actual. Distingo ideas adaptadas, resultados comprobados y mejoras futuras.

## Cómo comparo la recuperación vectorial e híbrida

He incorporado [embeddings multilingües locales y Qdrant](docs/comparacion_vectorial_v1.md). Comparo BM25, coseno y fusión RRF en las mismas 14 preguntas de desarrollo, sin presentar esa muestra como test. La búsqueda vectorial sola empeora; la híbrida mantiene los aciertos y mejora ligeramente el rango sin filtro, pero no con filtro. Documento ambos resultados.

## Cómo genero respuestas con dos proveedores

He probado OpenAI y Gemini por separado y he integrado generación con recuperación híbrida multiformato. Valido estructura y existencia de citas, permito abstención y uso el fallback solo ante fallos transitorios. Conservo las claves en `.env` local ignorado y registro modelo, uso y latencia sin credenciales. Documento los resultados y sus límites en [mi fase generativa](docs/generacion_con_fallback_v1.md).

## Cómo elijo el modelo de generación

He comparado [el modelo anterior, Luna y Sol en un piloto controlado](docs/comparacion_modelos_llm_v1.md) de ocho casos y 24 llamadas. Configuro Luna para uso habitual y dejo Sol como perfil explícito, con Gemini como alternativa técnica. El piloto no demuestra superioridad general de Sol; registro coste, latencia, hechos requeridos y matices de alcance. Mantengo pendiente la evaluación más amplia y el test independiente.
