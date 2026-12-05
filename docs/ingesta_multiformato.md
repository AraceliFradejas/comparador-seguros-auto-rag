# Cómo proceso cinco formatos con su procedencia

Conservo este documento como registro de su fase y configuración originales. Consulto el alcance actual, la generación conectada y la prueba reservada en [mi estado de validación](estado_validacion.md) y [mi memoria](memoria_comparador_rag.md); no interpreto sus tareas futuras históricas como el estado actual.

He preparado lectores para PDF, HTML, JSON, CSV y Markdown. Esta fase normaliza documentos y metadatos; todavía no constituye el asistente RAG multiformato completo que exige el enunciado. Mantengo pendientes embeddings, almacenamiento vectorial, generación y evaluación de respuestas.

| Mi formato | Mi entrada real | Cómo la interpreto |
| --- | --- | --- |
| PDF | Siete condicionados públicos de mi selección técnica | Conservo las 311 páginas extraídas y su referencia al original; aún debo comprobar qué fragmentos respaldan cada afirmación |
| HTML | Página corporativa pública de condiciones generales de Línea Directa | Extraigo texto sin scripts, estilos ni bloques de navegación habituales; no convierto una página de acceso documental en una garantía contratada |
| JSON | Mi manifiesto de fuentes | Leo metadatos de documentos, ediciones, procedencias y estados |
| CSV | Mi registro de fuentes | Leo otra representación del mismo catálogo y conservo su procedencia |
| Markdown | Mi guía de consulta | Incorporo reglas metodológicas propias, no condiciones de las aseguradoras |

No presento estas entradas como cinco fuentes independientes de cobertura. JSON y CSV derivan de la misma investigación y se deduplican: paso de 347 registros a 330, unificando 17 duplicados y conservando ambas procedencias. Los metadatos con versiones diferentes no se fusionan silenciosamente. Dos páginas distintas o dos entidades distintas tampoco se fusionan solo por compartir texto.

Distingo los tipos de registro `pagina_pdf`, `pagina_documentacion`, `metadatos` y `guia_metodologica`. Este alcance permitirá elegir evidencia adecuada según la pregunta al integrar el RAG. La salida multiformato todavía no alimenta mi evaluación BM25 de 14 preguntas: mantengo esa comparación en su corpus PDF original.

## Cómo reproduzco la preparación

Después de ejecutar la preparación PDF descrita en mi memoria de recuperación, conservo el HTML descargado el 29 de noviembre de 2026 en mi carpeta local `data/raw/`. Registro URL y hash en `docs/fuente_html_v1.json`. Si la página pública cambia, necesitaré registrar una versión nueva antes de reproducirla; no prometo que una descarga futura coincida con el snapshot actual.

```bash
python src/ingesta_multiformato.py --html data/raw/linea_directa_condiciones.html
python -m unittest discover -s tests -v
```

Escribo la salida normalizada en `data/processed/multiformato_v1.jsonl`, excluida de Git. Publico únicamente el resumen en `docs/ingesta_multiformato_v1.json` y mi guía original. Verifico hashes de páginas, fragmentos y HTML antes de procesar. No publico el HTML ni el texto íntegro de los PDF.

Compruebo diez pruebas entre la recuperación y la ingesta. Las nuevas pruebas detectan ruido de scripts y navegación, duplicación entre CSV y JSON y la conservación de diferencias de página, documento o versión. La limpieza HTML es una referencia basada en etiquetas; todavía debo revisar el ruido residual y la cobertura de contenido de la página real.

```mermaid
flowchart TD
  A["Leo PDF HTML JSON CSV y Markdown"] --> B["Conservo origen versión y tipo"]
  B --> C["Unifico representaciones repetidas"]
  C --> D["Guardo 330 registros locales"]
  D --> E["Seleccionaré evidencia según la pregunta"]
  E --> F["Añadiré embeddings recuperación y generación"]
```

## Cómo he avanzado después de esta preparación

He integrado la salida normalizada en un índice vectorial local separado y he documentado la comparación de recuperación en [mi fase vectorial](comparacion_vectorial_v1.md). Conservo este documento como explicación de la ingesta; la generación LLM sigue pendiente.
