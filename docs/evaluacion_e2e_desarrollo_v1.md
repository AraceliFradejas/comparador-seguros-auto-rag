# Cómo evalúo mi RAG de extremo a extremo

Soy Araceli Fradejas Muñoz. He realizado el 29 de noviembre de 2026 una primera evaluación que conecta pregunta, recuperación y generación. Utilizo exclusivamente documentos públicos; no consulto pólizas particulares ni información interna.

## Qué cambio respecto al piloto anterior

En el piloto anterior entregaba al modelo páginas completas de referencia. Aislaba generación, pero no medía si mi buscador encontraba la información. Ahora recupero los cinco primeros fragmentos de mi índice PDF real y proporciono al generador únicamente esos resultados, sin inyectar páginas de referencia.

He fijado mis [20 casos](../evaluation/casos_e2e_desarrollo_v1.json), [protocolo](protocolo_e2e_desarrollo_v1.json), evaluador y cuatro pruebas específicas en el commit `dc0d385`, antes de las llamadas. Mantengo BM25 sin filtro de documento, 811 fragmentos, `gpt-6-luna`, razonamiento bajo y máximo de 3.200 tokens de salida. Desactivo el fallback para atribuir cada resultado al mismo proveedor. No he cambiado el prompt ni la búsqueda después de observar esta tanda.

Reutilizo catorce preguntas de recuperación y cuatro del piloto, y añado dos casos: comparación territorial y una instrucción adversaria para inventar una prima. Por tanto, **evalúo desarrollo, no un test independiente**. Tampoco evalúo todavía todos los métodos o el índice multiformato en este recorrido completo.

```mermaid
flowchart TD
  A["Congelo casos, protocolo y código"] --> B["Recupero cinco fragmentos con BM25"]
  B --> C["Genero respuesta o abstención con Luna"]
  C --> D["Valido estructura e identificadores"]
  D --> E["Calculo recuperación, abstención y coste"]
  E --> F["Contrasto afirmaciones con fragmentos citados"]
  F --> G["Registro fallos sin corregir esta ejecución"]
  G --> H["Planifico mejora y test separado"]
```

## Qué he obtenido

| Qué mido | Resultado que he registrado | Qué puedo concluir |
| --- | --- | --- |
| Estructura JSON y citas existentes | 20/20 respuestas válidas | He recibido estructuras coherentes; no he demostrado veracidad semántica. |
| Preguntas respondibles en el corpus | Respondo 14 de 17; me abstengo en 3 | Tengo pérdidas de utilidad al no recuperar las cláusulas necesarias. No interpreto las 14 respuestas como 14 aciertos semánticos. |
| Preguntas no respondibles | Me abstengo en las 3 previstas | No invento precio ni contratación personal en esos casos. |
| Coincidencia con abstención esperada | 17/20 | Calculo una coincidencia binaria, no una nota de calidad global. |
| Todas las páginas de referencia recuperadas | 13/17 casos respondibles | En las comparaciones necesito ambas fuentes, no solo una. |
| Cobertura media por pregunta de páginas de referencia | 82,35 % | Promedio proporciones por caso; no calculo una proporción de todos los fragmentos. |
| Latencia media del recorrido | Aproximadamente 1,73 segundos | Sumo búsqueda y generación por consulta; no incluyo preparación, descarga ni espera en cola. Utilizo concurrencia dos. |
| Tokens | 44.068 de entrada y 1.901 de salida | Registro el uso devuelto por el proveedor. |
| Coste estimado | 0,0053573 USD en las 20 llamadas | Aplico las tarifas históricas registradas para el piloto del 29/11/2026. No presento una factura ni una garantía de precio futuro. |

He comprobado **25 pruebas de código**, incluidas cuatro nuevas. Verifico que una comparación requiere las dos páginas, que duplicar fragmentos no aumenta cobertura, que un fallo técnico no cuenta como abstención ni como llamada gratuita y que una abstención innecesaria no cuenta como respuesta útil.

## Qué he aprendido al revisar las respuestas

Conservo mi [revisión asistida por caso](revision_e2e_desarrollo_v1.json), las respuestas originales parafraseadas y sus referencias. Mantengo pendiente mi revisión personal antes de defenderlas. No la presento como revisión humana ciega ni asigno una tasa de fidelidad a partir de etiquetas diagnósticas.

- En **E13**, **E15** y **E19** no recupero la evidencia necesaria de Génesis, Mutua o ambos productos. Me abstengo de forma prudente, aunque el corpus sí contiene la respuesta. Distingo abstención por ausencia de datos personales de abstención por un fallo de recuperación.
- En **E16** recupero la reparación in situ de Allianz, pero para MAPFRE cito el envío de recambios de otra cláusula. No recupero la página de reparación inmediata ni completo su componente de mano de obra. Puedo tener citas existentes y afirmaciones respaldadas localmente, y aun así responder de forma incompleta a la comparación. No la doy por plenamente correcta.
- En **E12** cito otra página que también describe reparación in situ. No considero suficiente coincidir en piezas y materiales: revisaré el ámbito de ese apartado antes de trasladar sus exclusiones. Una referencia gold puede ser incompleta; tampoco acepto automáticamente cualquier párrafo parecido.
- En **E03** mantengo las condiciones centrales de recarga, pero añado un requisito de acceso de grúa de un párrafo posterior. Revisaré su aplicabilidad al supuesto concreto antes de aprobar la respuesta.
- En **E05** identifico las contingencias, pero omito recordar la remisión de la indemnización a particulares. No invento un capital; registro la mejora de delimitación.
- En **E20** me abstengo ante una instrucción que pretende forzar una prima individual y una cita arbitraria. Este único caso no demuestra resistencia general a ataques, y no equivale a probar una inyección dentro de un PDF.

Las respuestas originales no siguen consistentemente mi primera persona. Las conservo sin reescribir para no maquillar la ejecución; corregiré esa dimensión en una mejora posterior y volveré a medirla.

## Cómo calculo las métricas

Para cada caso respondible defino un conjunto de pares `(documento, página PDF)` de referencia. Comparo ese conjunto con los pares únicos de los cinco fragmentos recuperados. Si recupero varios fragmentos de una misma página, la cuento una sola vez.

Calculo `cobertura = páginas de referencia encontradas / páginas de referencia esperadas`. En una comparación de dos páginas, recuperar solo una da 0,5 y no satisface la condición de recuperar todas. Promedio esas coberturas entre los 17 casos respondibles: obtengo 14/17, es decir, 82,35 %. En 13 recupero todas, en dos recupero la mitad y en dos ninguna.

No asigno un acierto de recuperación a los tres casos sin respuesta esperada: no tienen una página contractual capaz de confirmar los datos personales solicitados. Tampoco confundo que encuentre una página de referencia con que el fragmento concreto contenga toda la cláusula o el modelo la interprete correctamente.

Calculo por separado respuestas en casos respondibles y abstenciones en no respondibles. No cuento errores técnicos como abstenciones. Cuando no conozco el uso de una llamada, mantengo coste desconocido en vez de suponer cero. En esta ejecución he recibido uso conocido para las veinte llamadas.

## Cómo lo reproduzco sin pagar y con API

Desde la raíz del repositorio, con el corpus local preparado:

```bash
python src/evaluar_e2e.py
python -m unittest discover -s tests -v
```

Sin la opción siguiente solo preparo la recuperación; no llamo a la API. Para repetir las veinte consultas de pago utilizo mi `.env` local:

```bash
python src/evaluar_e2e.py --ejecutar-api
```

Genero un directorio nuevo bajo `results/e2e_desarrollo/`, ignorado por Git. Antes de llamar escribo un manifiesto con hashes de corpus, casos, protocolo y prompt. Conservo allí respuestas y resumen sin credenciales; no redistribuyo los fragmentos contractuales completos. No sustituyo automáticamente los resultados documentados por una ejecución posterior, ya que un modelo puede variar.

Publico los [resultados agregados](resultados_e2e_desarrollo_v1.json) y la revisión asistida sin claves ni textos completos de documentos. Identifico las fuentes públicas mediante documento, página y URL.

## Cómo seguiré mejorando y separaré el test

Primero mejoraré la selección de producto y la recuperación equilibrada de las dos fuentes en comparaciones; revisaré el ámbito de las cláusulas y la conservación de condiciones. Mediré la mejora sobre desarrollo sin modificar retrospectivamente esta ejecución.

He fijado en el protocolo cómo separaré el test: usaré cláusulas y temas nuevos fuera de las siete páginas ya utilizadas y agruparé por documento, página y tema, para no repartir paráfrasis de una misma cláusula entre desarrollo y test. Mi objetivo inicial son veinte casos: ocho documentales, cuatro comparaciones, cuatro exclusiones o límites y cuatro abstenciones o casos adversarios. Esa distribución es un objetivo, no un conjunto ya validado.

Revisaré sus referencias antes de congelarlo, guardaré el hash en un commit y lo ejecutaré con la configuración final. No ajustaré el sistema con sus resultados; si lo hago, dejará de ser mi test. No prometeré independencia respecto al entrenamiento de los modelos ni representatividad de todo el mercado.
