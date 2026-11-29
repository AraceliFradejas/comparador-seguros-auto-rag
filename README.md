# Comparador de seguros de autos mediante RAG

**Autora: Araceli Fradejas Muñoz**  
Trabajo Fin de Máster — Máster de Data Science con IA, BIG school.

En este proyecto comparo coberturas, exclusiones y límites a partir de documentación pública de seguros de automóviles en España. Mi objetivo es ofrecer respuestas que citen el documento y la página utilizados.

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

Estudiaré cinco formatos de entrada: PDF, HTML, CSV, JSON y Markdown. Distinguiré los documentos originales de sus representaciones derivadas y evitaré indexar repetidamente el mismo contenido como si procediera de fuentes independientes.

## Organización local

- En `docs/` documentaré el alcance y el catálogo de fuentes y versiones.
- En `data/` organizaré los originales y el texto procesado, fuera del control de versiones por defecto.
- En `src/` desarrollaré la ingestión, la recuperación y la generación.
- En `evaluation/` mantendré las preguntas de referencia y el protocolo de evaluación.
- En `results/` guardaré las métricas y los ejemplos trazables.

## Estado

Me encuentro en la fase inicial y parto de una investigación documental preliminar, pendiente de auditoría y selección definitiva. Todavía no he implementado el RAG ni obtenido resultados de evaluación. Incorporaré las instrucciones de ejecución con la primera implementación comprobada.

## Autoría y procedencia

Soy **Araceli Fradejas Muñoz**, autora de este TFM. Citaré las fuentes, las bibliotecas y las adaptaciones de código que utilice. Documentaré el uso de herramientas de IA conforme a las normas académicas aplicables y revisaré los resultados reproducibles antes de formular mis conclusiones.

Utilizaré exclusivamente información pública. No incorporaré datos internos de aseguradoras ni materiales docentes del campus. Respetaré los derechos de los documentos de terceros y comprobaré sus condiciones de uso antes de redistribuirlos. Limitaré las respuestas a lo acreditado por las versiones incluidas en el corpus.
