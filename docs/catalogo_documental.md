# Catálogo documental y auditoría de fuentes

He transformado mi investigación preliminar del 28 de noviembre de 2026 en un manifiesto versionado y un catálogo CSV reproducible. El 29 de noviembre he comprobado los archivos locales contra los hashes y números de páginas registrados. No he actualizado en esta auditoría las descargas ni he verificado que sean las últimas versiones publicadas.

## Qué he comprobado

Conservo 17 referencias documentales. He comprobado la cabecera PDF, el SHA256 y el número de páginas de 16 originales locales, que suman 785 páginas. Esta cifra incluye documentos excluidos y auxiliares; no equivale al tamaño del corpus definitivo ni a páginas leídas íntegramente.

| Mi clasificación | Referencias | Qué significa |
| --- | --- | --- |
| Candidatos documentales de procedencia corporativa | 13 | Referencias candidatas de la auditoría inicial; el corpus posterior utiliza siete PDF seleccionados |
| Copias públicas fuera del dominio corporativo | 2 | Las excluyo de mi selección preliminar al disponer de alternativas o necesitar un original verificable |
| Documento auxiliar | 1 | No lo confundo con un condicionado general |
| Referencia sin original local | 1 | No la indexo ni doy por verificada su integridad |

En los candidatos figuran documentos de Mutua Madrileña, Allianz, Línea Directa y MAPFRE, y alternativas de las marcas Direct y Génesis. Direct pertenece a AXA y no es Línea Directa; Génesis no representa automáticamente todos los productos del grupo Generali. No presento esta muestra como el ranking ICEA confirmado ni como una comparación homogénea de seis modalidades.

## Selección para el comparador

A partir del catálogo selecciono siete PDF y 311 páginas para seis productos: Mutua Todo Riesgo, Allianz Auto, Línea Directa generales y complementarias, MAPFRE ME000Q, Mi Coche Direct y Génesis Auto. Identifico sus ediciones en el manifiesto y explico el alcance en la [memoria](memoria_comparador_rag.md#2-compañías-productos-y-alcance). La auditoría inicial de dieciséis archivos también incluye documentos excluidos y auxiliares.

Comparo documentos y modalidades concretos. La presencia de una garantía no demuestra que esté contratada en una póliza personal.

## Cómo reproduzco mi auditoría

Conservo los originales fuera del repositorio público. Utilizo Python 3 y `pdfinfo` de Poppler. Desde la raíz del repositorio ejecuto:

```bash
python src/auditar_catalogo.py --directorio-originales /ruta/local/a/mis/originales
```

El script lee `docs/manifest_fuentes_preliminar.json` y genera `docs/registro_fuentes.csv` y `docs/auditoria_catalogo.json`. Detengo la auditoría si un archivo no es PDF, cambia su hash o difiere su número de páginas. Una referencia sin original local permanece explícitamente pendiente.

El manifiesto conserva metadatos y enlaces públicos. Mantengo los originales y el texto contractual completo en el entorno local; publico los localizadores necesarios para contrastar cada respuesta. El desarrollo, las evaluaciones V1 y la corrección V2 están explicados en la memoria única.
