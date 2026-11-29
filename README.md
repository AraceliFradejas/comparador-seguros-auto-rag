# Comparador de seguros de autos mediante RAG

**Autora: Araceli Fradejas Muñoz**  
Trabajo Fin de Máster — Máster de Data Science con IA, BIG school.

Comparación de coberturas, exclusiones y límites a partir de documentación pública de seguros de automóviles en España, con respuestas que citen el documento y la página utilizados.

## Objetivo y alcance

Construir y evaluar un sistema de generación aumentada por recuperación (RAG) que permita consultar y comparar documentos de productos de autos. Cada respuesta deberá identificar su evidencia y reconocer cuándo el corpus no contiene información suficiente.

La muestra provisional incluye Mutua Madrileña, MAPFRE, Allianz, Generali, AXA y Línea Directa. La selección definitiva depende de contrastar el ranking primario de ICEA y la disponibilidad documental. Esta lista no constituye un ranking confirmado: se distinguirán grupo asegurador, entidad jurídica, marca, producto y modalidad.

Se buscará la versión más reciente que pueda localizarse de cada condicionado, registrando su referencia y fecha. No se asumirá que una versión histórica sigue vigente ni que un folleto comercial equivale al condicionado general.

## Método previsto

1. Catalogar documentos con URL oficial, fecha de consulta, referencia, edición y hash.
2. Extraer texto conservando páginas, secciones y cláusulas.
3. Crear un RAG básico con recuperación vectorial y citas verificables.
4. Comparar mejoras de fragmentación, filtros y reordenación de resultados.
5. Evaluar recuperación, fidelidad de las respuestas, citas, abstención, latencia y coste.

El conjunto de evaluación incluirá comparaciones, exclusiones, límites numéricos y preguntas sin respuesta en el corpus. Se separará el conjunto de desarrollo del conjunto final de evaluación.

Se estudiarán cinco formatos de entrada: PDF, HTML, CSV, JSON y Markdown. Se distinguirán los documentos originales de las representaciones derivadas; convertir un documento no crea una fuente independiente ni justifica indexarlo repetidamente.

## Organización local

- `docs/`: alcance y catálogo de fuentes y versiones.
- `data/`: originales y texto procesado, fuera del control de versiones por defecto.
- `src/`: ingestión, recuperación y generación.
- `evaluation/`: preguntas de referencia y protocolo de evaluación.
- `results/`: métricas y ejemplos trazables.

## Estado

Inicio del proyecto. Existe una investigación documental preliminar, pendiente de auditoría y selección definitiva. Todavía no hay un RAG implementado ni resultados de evaluación. Las instrucciones de ejecución se incorporarán con la primera implementación comprobada.

## Autoría y procedencia

Autora del TFM: **Araceli Fradejas Muñoz**. Las fuentes, bibliotecas y adaptaciones de código se citarán. El uso de herramientas de IA se documentará conforme a las normas académicas aplicables. Las conclusiones se apoyarán en resultados reproducibles y revisados por la autora.

Solo se utilizará información pública. No se incorporarán datos internos de aseguradoras ni materiales docentes del campus. Los documentos de terceros conservan sus derechos: su disponibilidad pública no implica autorización automática para redistribuirlos. Las respuestas se limitarán a lo acreditado por las versiones incluidas en el corpus.
