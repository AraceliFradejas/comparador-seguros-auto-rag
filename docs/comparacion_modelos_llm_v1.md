# Cómo elijo entre el modelo anterior Luna y Sol

He montado tres perfiles de generación: el modelo anterior GPT-5.4 mini, GPT-6 Luna y GPT-6.2 Sol. Configuro Luna para el uso habitual, con Sol disponible mediante selección explícita para análisis detallado. Mantengo Gemini como alternativa técnica ante fallos transitorios, sin convertirlo en una respuesta atribuida a OpenAI.

Mi decisión de usar Luna se apoya en el coste observado y en la comprobación inicial de hechos requeridos. No he demostrado que Sol mejore globalmente las respuestas ni que Luna sea suficiente para todos los casos contractuales.

## Cómo he fijado una comparación justa

He preparado ocho casos y una rúbrica antes de consultar los modelos. Incluyo recarga eléctrica, umbrales de asistencia, traslado a taller, contratación de complementarias, comparación de recambios entre dos compañías, prima desconocida, contratación personal desconocida y diferencias territoriales.

Entrego a los tres modelos las mismas páginas de referencia completas, ya revisadas visualmente. Compruebo el hash del contexto por caso. Esto aísla la generación: no evalúo aquí los fallos del buscador ni presento el resultado como calidad end-to-end del RAG. Las páginas completas pueden aportar más contexto que los cinco fragmentos de una consulta habitual.

Mantengo el mismo prompt y el mismo JSON Schema. Utilizo razonamiento `low` en los tres modelos y un máximo de 3.200 tokens de salida. Sol no admite `none`; las pruebas anteriores con el modelo inicial utilizaban ese modo y no son una comparación directa con este piloto. Consulto [Sol](https://developers.openai.com/api/docs/models/gpt-6.2-sol) y [Luna](https://developers.openai.com/api/docs/models/gpt-6-luna) para justificar sus opciones compatibles.

Conservo protocolo, casos, rúbrica y código en el commit 336552d, anterior a las 24 llamadas. Desactivo el fallback durante la comparación. Realizo una ejecución por combinación de caso y modelo, con concurrencia dos y un orden de modelos rotado entre casos. No hago inferencia estadística ni atribuyo a estas pocas latencias un rendimiento productivo estable.

## Qué resultados he obtenido

| Mi modelo | Respuestas con estructura y referencias válidas | Abstenciones en los dos casos sin datos | Latencia media por llamada | Coste estimado de las ocho consultas |
| --- | --- | --- | --- | --- |
| GPT-5.4 mini | 8 de 8 | 2 de 2 | 1,79 s | 0,013081 USD |
| GPT-6 Luna | 8 de 8 | 2 de 2 | 1,69 s | 0,001315 USD |
| GPT-6.2 Sol | 8 de 8 | 2 de 2 | 3,09 s | 0,031166 USD |

El coste total estimado del piloto es de 0,045562 USD. Lo calculo con los tokens registrados y las tarifas estándar de contexto corto consultadas el 29 de noviembre de 2026. Distingo entrada no almacenada en caché, entrada en caché y salida, incluido razonamiento cuando se registra como salida. Es una estimación, no una factura; no presupone tasas o conversión de moneda. [Conservo la fuente de precios](https://developers.openai.com/api/docs/pricing).

El número de tokens de entrada puede variar entre modelos aunque el texto sea idéntico. Por eso compruebo la igualdad de las evidencias mediante hashes y registro el uso que devuelve cada API, sin asumir que el coste se obtiene multiplicando una longitud textual común.

## Cómo he revisado los hechos y las citas

He completado una revisión asistida, no ciega, de las 24 respuestas frente a sus páginas de referencia. Cada modelo satisface los veinte criterios requeridos de los ocho casos. Esa comprobación no equivale a una fidelidad del 100 %: una respuesta puede incluir los hechos pedidos y añadir una afirmación de alcance problemático.

Registro aparte dos matices:

- En C08, Luna afirma que el documento no precisa más el ámbito de gastos médicos. Solo he entregado una página, por lo que no puedo asegurar que el resto del condicionado no añada precisiones.
- En C01, Sol añade condiciones generales de remolque presentes en la misma página. Debo matizar su aplicabilidad al remolque específico por descarga eléctrica; compartir página no demuestra que todas las condiciones se apliquen igual a cada supuesto.

Las citas de los hechos requeridos apuntan a evidencias pertinentes. La valoración asistida y cada criterio están en `docs/revision_comparacion_llm_v1.json`. Mantengo pendiente la revisión personal de la autora y no la presento como una evaluación humana independiente. Conservo las respuestas originales localmente sin corregirlas para mejorar la puntuación.

Tampoco doy por resuelta la primera persona en todas las salidas. La narrativa de mis documentos está escrita en mi voz; las salidas originales de modelos permanecen como evidencia de lo ocurrido.

## Qué configuración dejo preparada

Mi `.env` local usa Luna como modelo habitual, razonamiento bajo y máximo de 3.200 tokens. Las claves permanecen excluidas de Git. Gemini conserva su papel de alternativa técnica; el cambio se produce únicamente ante límites de cuota, errores del servicio o conexión según mi política documentada.

Puedo elegir un perfil sin editar claves:

```bash
python src/generacion.py "Qué condiciones tiene la recarga in situ" --documento allianz_auto --perfil luna
python src/generacion.py "Distingue los límites de asistencia" --documento mapfre_corporativo_0900ab44c391e066 --perfil sol
python src/generacion.py "Qué condiciones tiene la recarga in situ" --documento allianz_auto --perfil actual
```

Los perfiles Luna y Sol también funcionan con `--recuperacion hibrida --corpus multiformato --modelo-local /ruta/al/snapshot`. La comparación congelada de modelos utiliza las páginas controladas; esos comandos utilizan recuperación real y pueden devolver evidencias distintas.

No he añadido un clasificador automático de dificultad ni una regla validada que decida cuándo Sol será mejor. La selección detallada es explícita. Así puedo estudiar su utilidad sin prometer una mejora que el piloto no demuestra.

## Cómo reproduzco y continúo la evaluación

`python src/comparar_modelos_llm.py` vuelve a realizar 24 llamadas reales y conserva una ejecución nueva fechada en `results/comparaciones_llm/`, sin sobrescribir el piloto revisado; consume las API configuradas. Las respuestas generativas pueden cambiar aunque conserve configuración y evidencias. La revisión asistida corresponde a la ejecución que he registrado, no a cualquier ejecución futura.

`python -m unittest discover -s tests -v` ejecuta las veintiuna pruebas sin consumir API. Incluyo comprobaciones de compatibilidad de razonamiento, perfiles y cálculo de coste con tokens de ejemplo, además de los controles anteriores de recuperación, ingesta y fallback.

Ampliaré preguntas, compañías, ambigüedades y comparaciones antes de sacar conclusiones. Separaré un test final antes de ajustar el prompt. Evaluaré cada afirmación adicional, no solo los hechos esperados. Este piloto añade evidencia para decidir, pero no cierra todavía la evaluación de calidad ni la entrega del TFM.

```mermaid
flowchart TD
  A["Planteo mi consulta con evidencia pública"] --> B{"¿Qué perfil selecciono?"}
  B -->|Uso habitual| C["Consulto Luna"]
  B -->|Análisis detallado explícito| D["Consulto Sol"]
  B -->|Comparación con versión anterior| E["Consulto GPT 5.4 mini"]
  C --> F["Valido referencias y estructura"]
  D --> F
  E --> F
  C -. Fallo transitorio .-> G["Uso Gemini como alternativa técnica"]
  D -. Fallo transitorio .-> G
  E -. Fallo transitorio .-> G
  G --> F
  F --> H["Reviso fidelidad abstención tiempo y coste"]
```
