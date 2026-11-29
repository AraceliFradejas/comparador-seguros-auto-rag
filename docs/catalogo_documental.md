# Cómo preparo mi catálogo documental público

He transformado mi investigación preliminar del 28 de noviembre de 2026 en un manifiesto versionado y un catálogo CSV reproducible. El 29 de noviembre he comprobado los archivos locales contra los hashes y números de páginas registrados. No he actualizado en esta auditoría las descargas ni he verificado que sean las últimas versiones publicadas.

## Qué he comprobado

Conservo 17 referencias documentales. He comprobado la cabecera PDF, el SHA256 y el número de páginas de 16 originales locales, que suman 785 páginas. Esta cifra incluye documentos excluidos y auxiliares; no equivale al tamaño del corpus definitivo ni a páginas leídas íntegramente.

| Mi clasificación | Referencias | Qué significa |
| --- | --- | --- |
| Candidatos documentales de procedencia corporativa | 13 | Puedo continuar su revisión de producto, versión y cláusulas; todavía no los he indexado |
| Copias públicas fuera del dominio corporativo | 2 | Las excluyo de mi selección preliminar al disponer de alternativas o necesitar un original verificable |
| Documento auxiliar | 1 | No lo confundo con un condicionado general |
| Referencia sin original local | 1 | No la indexo ni doy por verificada su integridad |

En los candidatos figuran documentos de Mutua Madrileña, Allianz, Línea Directa y MAPFRE, y alternativas de las marcas Direct y Génesis. Direct pertenece a AXA y no es Línea Directa; Génesis no representa automáticamente todos los productos del grupo Generali. No presento esta muestra como el ranking ICEA confirmado ni como una comparación homogénea de seis modalidades.

## Qué decidiré antes de indexar

Fijaré la entidad jurídica, la marca, el producto y la modalidad de cada comparación. Mantendré separados los condicionados generales y las coberturas complementarias. Comprobaré la edición impresa y documentaré los casos en los que no la localizo; no deduciré su vigencia de la fecha de creación del PDF ni de un código sin explicación.

La aparición de una garantía en un condicionado no demuestra que esté contratada. No dispongo de condiciones particulares de clientes ni las solicitaré. Formularé las respuestas como lo que establece la versión documental consultada, con sus requisitos y límites.

## Cómo reproduzco mi auditoría

Conservo los originales fuera del repositorio público. Utilizo Python 3 y `pdfinfo` de Poppler. Desde la raíz del repositorio ejecuto:

```bash
python src/auditar_catalogo.py --directorio-originales /ruta/local/a/mis/originales
```

El script lee `docs/manifest_fuentes_preliminar.json` y genera `docs/registro_fuentes.csv` y `docs/auditoria_catalogo.json`. Detengo la auditoría si un archivo no es PDF, cambia su hash o difiere su número de páginas. Una referencia sin original local permanece explícitamente pendiente.

El manifiesto contiene metadatos y enlaces públicos. No publico el texto íntegro ni los PDF de aseguradoras: el acceso público no implica por sí solo permiso de redistribución. Prepararé la extracción por página y los fragmentos en el entorno local y conservaré las referencias necesarias para citar.

## Qué haré después

1. Revisaré la selección comparable y las ediciones desde las páginas corporativas.
2. Extraeré por página, manteniendo el vínculo entre cada fragmento y su documento.
3. Construiré preguntas y respuestas de referencia sustentadas en cláusulas verificadas.
4. Separaré desarrollo y evaluación final antes de ajustar la recuperación.
5. Implementaré una primera recuperación y generación con citas y abstención, y mediré sus resultados.

Todavía no he implementado el RAG ni evaluado respuestas. Esta auditoría prepara su trazabilidad documental.
