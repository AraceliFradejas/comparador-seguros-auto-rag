# Comparador documental de seguros de autos mediante RAG

Araceli Fradejas Muñoz

Trabajo Fin de Máster de Data Science con IA, BIG school

Memoria técnica, 5 de diciembre de 2026

## Resumen

He desarrollado un comparador de seguros de Autos que permite plantear una pregunta y consultar qué dicen los condicionados públicos de varios productos. La aplicación presenta una respuesta por producto y enlaces a las páginas utilizadas, de modo que la explicación pueda contrastarse con el documento.

He trabajado con siete PDF, 311 páginas y 811 fragmentos en el entorno evaluado. El proyecto combina preparación documental, búsqueda con BM25, comparación con embeddings y generación mediante OpenAI y Gemini. He preparado un notebook para seguir el proceso y una aplicación Streamlit para probarlo desde el navegador.

En la prueba reservada de la versión V1 he registrado:

- Veinte preguntas y 24 llamadas, porque las comparaciones requieren responder por cada producto.
- Todas las páginas de referencia en 15 de las 16 preguntas respondibles.
- Abstención en las cuatro preguntas sin información suficiente para responder.
- Cumplimiento de los criterios en 17 de los veinte casos, mediante revisión asistida.

Los errores han sido una parte relevante del trabajo: una condición omitida, una ambigüedad sobre quién presta una garantía y una comparación incompleta. Después he desarrollado una corrección V2 para asistencia en viaje, documentada con sus propias pruebas y capturas. Las métricas de V1 siguen vinculadas a aquella versión. En las reservas posteriores obtuve 12/13 casos en V2 y 7/8 en V3; este último resultado incluye un fallo de disponibilidad de ambos proveedores, documentado en el Anexo F.

Todo el material de aseguradoras procede de fuentes públicas. He utilizado asistencia de IA en programación, redacción y comprobaciones; la revisión personal de autora sigue pendiente. He contrastado las afirmaciones de las nuevas reservas; esta revisión acotada no constituye una auditoría de todas las respuestas posibles. El resultado es un prototipo académico, no asesoramiento contractual individual.

<!-- pagebreak -->

## 1. Motivación y objetivo

Quería dedicar este proyecto a una necesidad que conozco por mi trayectoria de más de 27 años en Línea Directa. Empecé vendiendo pólizas y he llegado a liderar proyectos estratégicos. En ese recorrido, explicar bien qué incluye una cobertura ha sido tan relevante como conocer su nombre.

Mi punto de partida ha sido una consulta muy concreta: «¿Desde qué kilómetro tengo asistencia en viaje?». La respuesta puede parecer sencilla, pero cambia si hablamos del coche, de las personas o de una prestación como el hotel. Quería construir una herramienta que ayudase a encontrar esas diferencias y permitiese volver al texto que las explica.

He planteado el proyecto como un RAG: primero localizo documentación relacionada con la pregunta y después utilizo un modelo generativo para redactar una respuesta a partir de ella. El reto consiste en conservar los requisitos y las excepciones, además de recuperar una página con palabras parecidas.

He organizado el desarrollo siguiendo CRISP-DM: comprender el problema, preparar los documentos, comparar la recuperación, incorporar la generación y evaluar el resultado. La siguiente tabla resume qué he buscado y con qué evidencia lo he revisado:

| Objetivo | Evidencia que conservo | Limitación |
| --- | --- | --- |
| Localizo documentación | Catálogo, URL, referencia y hash | No confirmo última versión de todo el mercado |
| Comparo recuperación | Mismos casos y páginas de referencia | Las preguntas de desarrollo son dirigidas |
| Genero con trazabilidad | Respuesta, evidencias y modelo registrados | Cita existente no demuestra fidelidad |
| Evalúo el prototipo | Desarrollo y test reservado separados | Mi revisión es asistida, sin evaluador externo |

Este trabajo se complementa con mi previsión de matriculaciones de 2027. Allí estudio el volumen de mercado; aquí, el contenido de documentos. Comparten el contexto del seguro de Autos, pero utilizan datos, métodos y evaluaciones diferentes. Ambos son proyectos académicos personales y no incorporan información interna ni validación de mi empresa.

## 2. Compañías, productos y alcance

He seleccionado seis productos: Mutua Todo Riesgo, Allianz Auto, Línea Directa generales y complementarias, MAPFRE ME000Q, Mi Coche Direct y Génesis Auto. En Línea Directa se utilizan dos PDF, por lo que el corpus técnico reúne siete documentos.

La comparación se hace entre productos y versiones concretas. Direct pertenece al ámbito de AXA y es distinto de Línea Directa; el documento de Génesis tampoco representa todos los productos de Generali. He mantenido esta identificación en las tarjetas para que la marca no oculte la modalidad consultada.

El catálogo general contiene diecisiete referencias y dieciséis PDF auditados localmente. He limitado el corpus técnico a los siete documentos seleccionados; inventariar el resto no equivale a haber revisado todas sus cláusulas. Tampoco he confirmado esta selección mediante una clasificación ICEA primaria ni la equivalencia entre las seis pólizas.

Para cada producto preparo una respuesta independiente. Si su documentación no permite responder, esa tarjeta se abstiene. Las condiciones particulares quedan fuera del corpus y siguen siendo necesarias para confirmar contratación, capitales y límites de una póliza personal.

## 3. Fuentes y preparación documental

He registrado la URL, la referencia de edición, el número de páginas y la huella SHA-256 de cada PDF. Este control permite detectar cambios de archivo antes de volver a extraerlo. La huella identifica una versión descargada; la vigencia y el alcance contractual requieren leer su documentación.

Para la extracción he utilizado `pdftotext`. He conservado los saltos de página física, normalizado espacios y unido palabras partidas por guion al final de línea. La página del PDF y la numeración impresa se guardan por separado, porque algunos archivos contienen dos páginas impresas dentro de una sola página física.

Una dificultad importante ha sido el orden de las columnas. Un texto puede contener todas las palabras y, aun así, mezclar dos pasajes al extraerlo. Este problema apareció en la consulta de asistencia y motivó la corrección por columnas del Anexo E.

De las 311 páginas, ocho contienen menos de diez tokens extraídos y quedan fuera del índice. No he aplicado OCR, por lo que este criterio puede dejar contenido sin recuperar. La revisión visual se ha centrado en las referencias y los pasajes utilizados; no he revisado manualmente las 311 páginas completas.

También he preparado la entrada de otros formatos para trabajar la ingesta y la normalización:

| Formato de entrada | Uso en el proyecto | Limitación |
| --- | --- | --- |
| PDF | Cláusulas y localización por página | Contratación individual |
| HTML | Página corporativa de documentación | Cobertura por un texto comercial |
| JSON | Manifiesto estructurado de fuentes | Fuente contractual independiente |
| CSV | Representación tabular del catálogo | Nueva evidencia si repite JSON |
| Markdown | Mi guía metodológica | Condiciones de una aseguradora |

La normalización parte de 347 registros y unifica diecisiete representaciones duplicadas, dejando 330. Cuando JSON y CSV describen el mismo documento conservo ambas procedencias, sin contarlas como dos fuentes contractuales. El índice PDF permanece separado del multiformato: una página corporativa o una guía metodológica no sustituye una cláusula.

He publicado el código, los metadatos, las preguntas, las respuestas generadas y los localizadores. Los originales completos, el texto extraído, los índices y las claves se conservan fuera de Git. Para desarrollar el comparador no he utilizado pólizas reales ni datos personales de clientes.

## 4. Fragmentación y trazabilidad

He dividido cada página en ventanas de 220 palabras con un solapamiento de 40. El avance es, por tanto, de 180 palabras. En una página de 400 palabras se generan dos ventanas: 1–220 y 181–400. Si otra extracción supera las 400 palabras puede aparecer una tercera desde la palabra 361.

Esta decisión permite buscar en unidades pequeñas sin perder por completo el contexto de sus bordes. También explica por qué una diferencia mínima del extractor puede cambiar el número de fragmentos.

Cada fragmento conserva el documento, su identificador, la página PDF, la URL, la referencia de edición y el hash del original. Las ventanas no cruzan páginas ni documentos. Así puedo relacionar un resultado de búsqueda con su fuente.

Durante el desarrollo he ampliado los fragmentos recuperados al texto de su página, con un máximo de cinco evidencias y 1.200 palabras por página. La ventana inicial podía separar una prestación de su exclusión; recuperar más contexto ayuda a leerlas juntas, aunque sigue teniendo un límite.

Con este proceso preparo la documentación que consulta el RAG. No he entrenado ni ajustado los pesos de OpenAI o Gemini con los condicionados.

## 5. Recuperación léxica con BM25

He implementado BM25 en Python para ordenar los fragmentos según su relación léxica con la pregunta. Antes de buscar convierto el texto a minúsculas, retiro acentos y separo secuencias alfanuméricas. La referencia inicial conserva las palabras frecuentes y no aplica stemming.

La puntuación combina la presencia de cada término con su rareza en el corpus. Una palabra que aparece en pocos fragmentos puede ayudar más a localizar una cláusula que otra presente en casi todos. Para cada término calculo:

IDF(t) = ln(1 + (N − df(t) + 0,5) / (df(t) + 0,5)).

N es el número de fragmentos y df(t), los que contienen el término. Después sumo su contribución:

IDF(t) × tf × (k1 + 1) / (tf + k1 × (1 − b + b × longitud / longitud_media)).

He fijado k1 = 1,5 y b = 0,75. La frecuencia tf tiene rendimiento decreciente: repetir una palabra ayuda cada vez menos. El ajuste por longitud evita favorecer sin control los fragmentos largos. Cada término distinto de la pregunta contribuye una vez, por lo que repetirlo en la consulta no multiplica artificialmente su peso.

Ordeno los resultados por puntuación descendente y desempato por un identificador estable. Devuelvo los cinco primeros con puntuación positiva. Los parámetros están fijados para esta comparación; no he realizado una búsqueda de sus valores óptimos.

He tomado la documentación de Apache Lucene como referencia conceptual, aunque el código utilizado es mi implementación en Python. La puntuación mide relevancia léxica, no veracidad contractual. Encontrar «recambios», por ejemplo, no permite concluir que el envío de piezas incluya pagar su importe; después hay que leer la prestación y sus condiciones.

## 6. Embeddings y recuperación híbrida

Además de BM25 he preparado una búsqueda vectorial para estudiar si permite localizar pasajes con una formulación diferente a la pregunta. He utilizado E5 small multilingüe, una exportación ONNX cuantizada y Qdrant local para almacenar y consultar los vectores.

Cada texto se representa con 384 dimensiones. Las preguntas llevan el prefijo `query` y los fragmentos, `passage`; los vectores se normalizan con L2 y se comparan mediante similitud coseno. He fijado la revisión del modelo y guardado las huellas de sus archivos.

El modelo admite hasta 512 tokens. Tres fragmentos del corpus PDF se truncan, con un máximo previo de 548. Esta diferencia importa porque las 220 palabras de una ventana no equivalen a 220 tokens del modelo. Los embeddings se calculan localmente y no consumen tokens de una API.

Para la alternativa híbrida he recuperado veinte candidatos por método y fusionado sus posiciones mediante RRF. Para cada fragmento sumo 1 / (60 + rango) en las listas donde aparece, empezando en uno y con pesos iguales. Así combino el orden de los resultados sin sumar puntuaciones BM25 y coseno de escalas diferentes.

La comparación sobre catorce preguntas dirigidas de desarrollo ofrece estos resultados:

| Condición de desarrollo | BM25 | Vectorial | Híbrida RRF |
| --- | --- | --- | --- |
| Sin filtro, página entre cinco resultados | 13/14 | 11/14 | 13/14 |
| Con documento indicado | 14/14 | 12/14 | 14/14 |

En esta muestra BM25 recupera más páginas de referencia que la alternativa vectorial sola. La fusión mantiene el número de aciertos de BM25 y cambia el orden. Para estudiar ese orden he calculado también el recíproco medio del primer rango relevante, con cero si no aparece entre los cinco resultados.

Estos resultados me llevaron a conservar BM25 en la demo principal. La comparación evalúa localización, no fidelidad de las respuestas, y no demuestra una superioridad general. He mantenido separado el índice PDF de 811 fragmentos del multiformato de 837.

## 7. Recuperación y consulta por producto

He organizado la comparación como varias consultas independientes, una por producto. Si la pregunta menciona una compañía reconocida, delimito su documentación; si no la menciona, consulto los seis productos del corpus.

![Arquitectura de consulta por producto en V1. Esquema del proceso implementado.](figures/arquitectura_actual_rag.png)

Quería que cada tarjeta explicase qué dice ese condicionado y de dónde sale la respuesta. Mezclar todos los documentos en un único contexto haría más difícil detectar una condición atribuida a otra compañía. Con este diseño, una carencia de un producto tampoco se completa con el texto de otro.

Una vez identificado el producto, retiro de la búsqueda léxica el nombre de marca y algunas palabras funcionales. El nombre ya ha servido para delimitar los documentos; dejarlo puede favorecer una portada en lugar de la cláusula buscada. En la pregunta enviada al generador conservo cifras, negaciones y la prestación solicitada.

La versión base V1 reúne hasta cinco páginas distintas, con 1.200 palabras por página. Para Línea Directa puede equilibrar generales y complementarias, porque los dos documentos forman parte del producto. La consulta de asistencia reveló una limitación: esas páginas podían describir el vehículo y dejar fuera las personas o la continuación de una cláusula.

Por ese motivo desarrollé V2 para preguntas de kilometraje, con hasta doce páginas relacionadas, continuaciones y remisiones explícitas a artículos. El Anexo E recoge sus cambios; las demás preguntas conservan la ruta anterior.

También he ajustado las instrucciones para que cada llamada responda solo sobre el producto asignado. Durante el diagnóstico aparecieron abstenciones porque el modelo esperaba ver la otra compañía de la comparación. Aclarar esa tarea resuelve la ambigüedad de instrucciones, aunque identificar el producto no garantiza recuperar la prestación correcta, como muestra T11.

## 8. Modelos generativos y diseño de la aplicación

He preparado la generación para convertir las páginas recuperadas en una explicación que se pueda leer y revisar. En seguros, una respuesta útil necesita conservar a quién alcanza una prestación, sus requisitos y sus excepciones. El diseño del comparador gira alrededor de esa necesidad.

### Recuperación y generación

El recorrido es pregunta → búsqueda por producto → páginas seleccionadas → modelo generativo → validación → tarjeta con fuentes. Durante la consulta utilizo el corpus versionado; no busco nuevos documentos en Internet. Así puedo identificar qué edición y qué pasajes recibió el modelo.

La recuperación y la generación resuelven tareas distintas. Si una cláusula no llega al contexto, cambiar de modelo no la recupera por sí solo. Si la cláusula llega pero se interpreta mal, el problema está en la lectura o en la generación. Esta separación ha sido útil para investigar los errores de asistencia.

He mantenido BM25 local en el recorrido principal por su sencillez de reproducción y por los resultados de desarrollo. E5 y Qdrant quedan como alternativa de comparación. Utilizo modelos ya disponibles mediante API; la preparación del corpus no es un entrenamiento de esos modelos.

### Luna, Sol y Gemini

He configurado Luna como modelo inicial para redactar una respuesta con las evidencias suministradas. En el piloto comparé ocho casos por perfil para observar tiempo, consumo y matices de respuesta. Ese piloto ayuda a estudiar una elección, pero no equivale a evaluar todo el RAG ni demuestra que un modelo sea siempre superior.

En V1 podía elegir Sol de forma explícita. Para la ruta V2 de kilometraje he añadido una segunda lectura con `gpt-6.2-sol`: cuando el borrador de Luna supera las comprobaciones locales y no se abstiene, Sol recibe las mismas evidencias para revisar el resultado.

La intención es detectar condiciones omitidas o atribuciones incorrectas antes de presentar la tarjeta. He limitado esta revisión a esa ruta porque añade llamadas y tiempo de espera. Utiliza la misma familia de modelos y el mismo contexto, por lo que tampoco sustituye una evaluación independiente.

El caso de Mutua mostró ese límite: hubo respuestas aceptadas por el validador y revisadas por Sol que seguían interpretando mal el hotel. El texto se había extraído mezclando columnas. La solución exigió corregir la preparación documental y volver al pasaje original, además de revisar el texto generado.

Gemini cumple otra función: es una alternativa técnica cuando el proveedor principal no puede completar la llamada. Se intenta ante:

- Timeout o problemas de conexión.
- HTTP 429.
- Errores HTTP 5xx.

En ese caso recibe la misma tarea y las mismas evidencias. Una abstención válida sigue siendo una abstención; no activa otro proveedor para buscar una respuesta más favorable. Los errores de credenciales tampoco se tratan como caídas transitorias.

Los registros conservan proveedor, modelo devuelto por la API, tiempo, tokens e intentos. He realizado llamadas a ambos proveedores y probado el cambio ante HTTP 503 mediante simulación; no he provocado una caída real de OpenAI en Cloud.

### Respuestas estructuradas y citas

He solicitado un JSON para que la aplicación pueda separar las afirmaciones, sus evidencias y el estado del resultado. La validación contempla:

- **Respuesta:** afirmaciones vinculadas a identificadores de evidencia existentes.
- **Abstención:** motivo y lista de afirmaciones vacía.

Cuando la búsqueda no aporta evidencias, la abstención se genera localmente y se evita una llamada API sin respaldo documental. En V1 el control comprueba estructura y referencias. Una cita existente no basta para validar el significado: una cantidad puede figurar en la página y corresponder a otra prestación.

En V2 he añadido pasajes literales y comprobaciones de distancias. El sistema verifica que esos textos aparecen en las evidencias y permite una reparación tras el rechazo del borrador y otra tras el de la revisión. Los intentos se conservan. Es una corrección de contenido distinta del cambio técnico a Gemini; sus reglas y límites están en el Anexo E.

### Interfaz con Streamlit

He elegido Streamlit para conectar el código Python con una demostración que pueda utilizarse desde el navegador. La interfaz llama a las mismas funciones de recuperación y generación que el resto del proyecto. Así el notebook explica el proceso y la aplicación permite probarlo, sin mantener dos buscadores diferentes.

He reducido la pantalla principal a tres elementos:

- **Pregunta:** una caja para plantear la consulta.
- **Productos:** una tarjeta por compañía y modalidad, con respuesta, abstención o incidencia.
- **Fuentes:** un desplegable para abrir las páginas utilizadas y contrastar el texto.

Los ejemplos registrados y el análisis detallado quedan en el notebook y en `demo_detallada.py`. Quería que la consulta principal fuese sencilla, incluso para una persona que no conozca la preparación del experimento.

La generación comienza al pulsar «Consulto las compañías». El resultado se conserva en el estado de sesión hasta el siguiente envío; editar la pregunta o abrir una fuente no debería generar llamadas nuevas. Este comportamiento permite revisar las tarjetas y controlar el consumo de API.

He fijado un máximo de dos productos concurrentes para acotar las consultas simultáneas. Una comparación de seis productos puede tardar, especialmente con la revisión de V2. Es un límite operativo de esta versión, no el resultado de una optimización experimental de latencia.

![Arquitectura de la versión base V1: formulario, recuperación local y generación con alternativa técnica. La ampliación de kilometraje se representa en el Anexo E.](figures/arquitectura_proveedores.png)

### Publicación y acceso

He publicado la aplicación en Streamlit Community Cloud para facilitar la revisión sin instalar el proyecto. El servidor busca sobre el corpus preparado y envía al proveedor la pregunta y las evidencias seleccionadas.

En el arranque, el sistema descifra un paquete Fernet y verifica el ZIP y los dos JSONL base. V2 añade el archivo de lectura por columnas con su propio hash. Las claves del corpus y de los proveedores se configuran mediante Secrets; Git conserva el transporte cifrado, no las claves ni los PDF completos.

El 5 de diciembre de 2026 se comprobaron acceso sin sesión, respuesta con fuente y abstención. La comparación pública de asistencia de V2 se documenta después con sus propias capturas. Estas pruebas permiten revisar recorridos concretos; la calidad de las respuestas se estudia en la evaluación siguiente.

[Demostración pública en Streamlit](https://comparador-seguros-auto-araceli.streamlit.app)

## 9. Diseño de la evaluación

He separado el desarrollo de una prueba reservada. Durante el desarrollo conocía las cláusulas y reutilizaba preguntas para localizar fallos. La primera evaluación de veinte consultas obtuvo respuesta en 14 de 17 casos respondibles, abstención en los tres no respondibles y todas las páginas de referencia en 13 de 17.

Después comparé dos versiones con cuarenta llamadas nuevas sobre esas mismas preguntas. La recuperación pasó de 13/17 a 16/17 y las respuestas a casos respondibles de 14/17 a 17/17, con mayor consumo de tokens. Seguí encontrando un fallo de prestación y omisiones, por lo que responder más no equivalía a responder correctamente en todos los casos.

Para la prueba reservada preparé catorce páginas distintas de las referencias E01–E20 y veinte preguntas:

- Ocho consultas documentales.
- Cuatro comparaciones.
- Cuatro preguntas sobre exclusiones o requisitos.
- Cuatro casos de abstención, incluida una instrucción adversaria.

Los casos, el protocolo y el código quedaron fijados en d9fc574 antes de ejecutar. El sistema buscó en el corpus completo, sin recibir las páginas de referencia ni sus respuestas. Utilicé las mismas funciones que Streamlit y registré versiones de código y corpus, preguntas, modelo, consumo, tiempos e intentos.

La reserva está separada por páginas de referencia, no por aseguradoras externas o productos nuevos. Su preparación y revisión son asistidas, sin evaluador externo o ciego. Los resultados se conservan asociados a V1; los cambios posteriores necesitan una nueva reserva para obtener otra métrica final.

## 10. Resultados del test reservado V1

| Comprobación | Numerador y denominador | Resultado |
| --- | --- | --- |
| Recupero todas las páginas de referencia | 15 preguntas con todas / 16 respondibles | 93,75 % |
| Respondo en todos los productos requeridos | 15 completas en ese sentido / 16 respondibles | 93,75 % |
| Me abstengo cuando procede | 4 abstenciones / 4 no respondibles | 100 % observado |
| Cumplo criterios en revisión asistida | 17 casos / 20 casos | 85 % observado |
| Cumplo criterios en respondibles | 13 casos / 16 respondibles | 81,25 % observado |
| Errores técnicos o de estructura | 0 errores / 24 llamadas | 0 observados |

Las veinte preguntas requieren 24 llamadas porque cada comparación produce dos tarjetas. Para dar una comparación por respondida deben responder los dos productos. Las cuatro abstenciones esperadas pertenecen a preguntas sin información suficiente, y se contabilizan aparte de los fallos de recuperación.

La ejecución utilizó `gpt-6-luna`, sin activar el proveedor alternativo, y registró 106.355 tokens de entrada y 3.195 de salida. He conservado el consumo sin convertirlo con tarifas históricas como si fueran precios actuales.

El 17/20 corresponde al cumplimiento de los criterios en revisión asistida. Los tres casos restantes explican por qué he revisado el contenido además de la estructura de las respuestas.

## 11. Análisis de los errores

He conservado los tres fallos del test para entender qué parte del sistema necesita mejorar:

- **T02, condición omitida:** la respuesta de Allianz recoge 30 días por robo total, más de 24 horas de inmovilización, España, disponibilidad y devolución, pero omite que la cobertura es opcional o ampliable. La página era correcta y las citas pasaron el control; faltaba una condición relevante.
- **T08, sujeto ambiguo:** aparecen los umbrales de 300 y 7.000 euros de Génesis, pero la frase sobre el Consorcio puede atribuirle un adelanto que el texto describe como prestación del asegurador bajo requisitos. Conservar las cantidades no basta si cambia quién presta la garantía.
- **T11, recuperación incompleta:** Mutua responde, pero MAPFRE se abstiene porque la búsqueda recupera daños propios y deja fuera la página 29 de responsabilidad civil suplementaria. La abstención evita inventar una comparación, aunque la pregunta sigue sin resolverse.

Estos casos muestran tres problemas diferentes: omisión, interpretación y búsqueda. Por eso las pruebas de código y las citas válidas no sustituyen la revisión documental. El Anexo A conserva la revisión histórica por caso. En el Anexo F añado dos reservas posteriores y delimito las afirmaciones contrastadas en cada una.

## 12. Reproducción y portabilidad

He comprobado V1 con 53 pruebas de código en Python 3.12.16 y Streamlit 1.67.0: las 46 anteriores y siete añadidas para transporte y cifrado del corpus. Cubren normalización, filtros, fragmentación, metadatos, productos, JSON, citas, abstención y fallos simulados. No consumen API; las llamadas reales y la revisión del significado tienen sus propios registros.

En una copia aislada he reconstruido el corpus. Seis PDF se descargaron de nuevo y coincidieron con sus hashes. El enlace corporativo de MAPFRE devolvió HTTP 403, por lo que utilicé la copia pública histórica conservada y verifiqué su huella.

Con Poppler 26.10.0 se reprodujeron los hashes de páginas y fragmentos del test. También se completaron las trece celdas del notebook sin API ni reconstrucción vectorial.

La prueba en Colab mostró una diferencia útil para la reproducibilidad. Allí se utilizaron Python 3.13.18 y Poppler 24.02.0; tras reiniciar el kernel por una discrepancia de bibliotecas, se completaron las trece celdas. La extracción produjo 812 fragmentos en lugar de 811: la página PDF 53 de MAPFRE pasó de dos ventanas y 400 palabras a tres ventanas.

El notebook detecta la diferencia y muestra `False` al comparar la identidad del corpus. He mantenido ese resultado: las búsquedas de Colab demuestran su propia extracción y las métricas históricas se leen desde los registros del corpus original. Esta incidencia muestra que fijar el modelo no basta; también importa la versión del extractor.

He completado la instalación en un entorno nuevo y la reconstrucción del corpus y de los índices vectoriales, con hashes e informes idénticos. El Anexo F recoge versiones, alcance, incidencias y la ejecución local del cuaderno actualizado.

## 13. Demostración de respuesta con fuentes

Para probar una respuesta con fuentes he realizado una consulta sobre recarga in situ de Allianz. La aplicación devuelve las condiciones de seguridad y medios disponibles en un radio de 30 km. El desplegable enlaza la evidencia E1 con la página PDF 10; la referencia editorial aparece como no localizada.

![Respuesta con enlace a la página PDF 10. Demostración con una consulta conocida de desarrollo, fuera del test reservado.](evidencias/cierre_2026_12_05/streamlit_respuesta_fuentes.png)

La captura permite seguir el recorrido de uso: pregunta, tarjeta y fuente. He dejado la preparación técnica en el notebook para que la persona que consulta pueda centrarse en la respuesta. Esta demostración utiliza una pregunta conocida de desarrollo, fuera del test reservado.

<!-- pagebreak -->
## 14. Demostración de abstención

Para revisar la abstención he preguntado por el precio final exacto de mi seguro anual en Allianz. Las condiciones generales no contienen una prima individual y la consulta no aporta una cotización personal. La aplicación reconoce esa falta de información en lugar de calcular un precio sin datos.

![Abstención ante una prima individual desconocida. Esta consulta ilustra el comportamiento observado, sin acreditar todas las respuestas futuras.](evidencias/cierre_2026_12_05/streamlit_abstencion.png)

He conservado las imágenes originales y un manifiesto con las preguntas y los hashes. Las capturas documentan estas ejecuciones; las métricas de evaluación se apoyan en sus registros JSON, ya que el texto generado puede cambiar en otra llamada.

<!-- pagebreak -->
### Comprobación de la URL pública

He publicado la aplicación el 5 de diciembre de 2026 desde `main`, con el arranque comprobado en 73f97df. Los registros de Cloud muestran Python 3.12.16 y Streamlit 1.67.0. Durante la instalación, la plataforma sustituyó pyarrow 26.0.1 por 24.0.0; el entorno remoto queda identificado por sus propios registros.

![Respuesta pública y fuente E1 en la página PDF 10 de Allianz. Acceso desde navegación privada, sin sesión en Streamlit.](evidencias/despliegue_2026_12_05/streamlit_cloud_visitante_fuente.png)

![Abstención de la aplicación pública ante una prima anual individual desconocida. La barra del navegador identifica la URL consultada.](evidencias/despliegue_2026_12_05/streamlit_cloud_abstencion_detalle.png)

El acceso desde navegación privada permitió revisar respuesta y abstención sin una sesión de Streamlit. Esta comprobación es funcional y está separada del test reservado. El cambio a Gemini ante un fallo simulado se comprueba por código; no he forzado una caída real de OpenAI en Cloud. La clave y el ZIP en claro permanecen fuera de GitHub y el transporte cifrado está en `deployment`.

## 15. Ejecución en Google Colab

En Google Colab completo las trece celdas del notebook de la versión base, con búsquedas reales y lectura de evaluaciones previamente registradas. Para esta comprobación mantengo desactivadas las llamadas API y la reconstrucción de embeddings.

Las dos capturas siguientes documentan el final del recorrido y la diferencia del corpus extraído; no representan una repetición del test de pago ni una ejecución posterior de la ampliación V2.

![Colab: evaluación registrada de V1 tras completar las trece celdas del notebook.](evidencias/cierre_2026_12_05/colab_evaluacion_registrada.png)

<!-- detalle-colab: evaluacion -->

### Control del corpus extraído

En el control de portabilidad obtengo 812 fragmentos con Poppler 24.02.0, frente a los 811 del entorno del test. Conservo esa diferencia y el resultado de la comprobación de hashes para delimitar qué he reproducido en Colab.

![Colab: control del corpus y diferencia de extracción respecto al entorno evaluado.](evidencias/cierre_2026_12_05/colab_portabilidad_corpus.png)

<!-- detalle-colab: corpus -->

## 16. Conclusiones y líneas de mejora

He construido un prototipo que conecta documentación pública, búsqueda por producto y respuestas con fuentes. El notebook permite estudiar sus pasos y la aplicación Streamlit facilita una consulta desde el navegador.

El aprendizaje más relevante ha sido que la calidad depende de todo el recorrido. Una página puede estar bien seleccionada y contener una condición que la respuesta omite; también puede extraerse con las columnas mezcladas y confundir la lectura de dos modelos. La revisión de los errores me ha ayudado a conectar preparación de datos, recuperación, generación y evaluación.

En V1 se cumplieron los criterios de 17 de veinte preguntas. Después he fijado una reserva adicional para V2, con 12 de trece casos correctos. Su fallo mostró que no bastaba con recuperar kilómetros: era necesario conservar la prestación concreta preguntada. Tras corregirlo y verificar ese caso por separado, fijé ocho preguntas nuevas para V3: seis respuestas documentales correctas, una abstención correcta y un fallo de disponibilidad de los proveedores. Conservo cada ejecución y su denominador; las tres muestras son diferentes y no permiten afirmar una mejora porcentual directamente comparable.

Como siguientes pasos priorizaría:

- Segmentar por cláusulas y conservar mejor la relación entre garantía, exclusión y condiciones particulares.
- Ampliar la evaluación con productos nuevos y una revisión externa.
- Medir más consultas y repeticiones para estudiar disponibilidad, coste y latencia.
- Mejorar la segmentación por garantías y remisiones sin ajustar el sistema a las preguntas de reserva.

El corpus compara productos y ediciones concretos, no todas las pólizas del mercado. La revisión visual no abarca todas las cláusulas ni confirma la última edición de cada compañía. Para una decisión individual seguirían siendo necesarias la documentación de la póliza y una revisión profesional.

He desarrollado y documentado el trabajo con asistencia de IA. Mantengo la autoría académica y la responsabilidad de revisarlo personalmente; esa revisión y la preparación audiovisual siguen pendientes. La revisión asistida descrita aquí tiene el alcance de sus casos y páginas de contraste.

<!-- pagebreak -->

## Anexo A. Revisión asistida del test reservado

Conservo el texto de la pregunta y mi comentario de revisión asistida. Mi criterio exige cumplimiento íntegro de la rúbrica, no solo una cita existente. La revisión personal y el contraste exhaustivo de afirmaciones accesorias permanecen pendientes.

### T01. consulta documental

En Mutua Todo Riesgo, ¿qué relación describe el documento entre la responsabilidad civil voluntaria y la obligatoria?

Identifico la complementariedad y el exceso de la voluntaria frente a la obligatoria en Mutua, p. 9.

Resultado de la revisión asistida: cumplo los criterios fijados.

Páginas PDF de referencia: mutua_todo_riesgo p. 9.

### T02. consulta documental

En Allianz Auto, ¿qué duración tiene el vehículo de sustitución por robo total y qué requisitos de inmovilización y disponibilidad se describen?

Detecto omisión: conserva 30 días, España, más de 24 horas, disponibilidad, no acumulación y devolución, pero no expresa que la cobertura sea opcional/ampliable. No supera íntegramente la rúbrica.

Resultado de la revisión asistida: no cumplo íntegramente los criterios fijados.

Páginas PDF de referencia: allianz_auto p. 16.

### T03. consulta documental

En Allianz Auto, si falta disponibilidad del vehículo de sustitución, ¿qué reembolso diario se describe y durante qué periodo?

Conservo 55 euros diarios, entrada en taller, fin de reparación y máximos del evento en Allianz p. 17.

Resultado de la revisión asistida: cumplo los criterios fijados.

Páginas PDF de referencia: allianz_auto p. 17.

### T04. consulta documental

En las generales de Línea Directa, ¿cómo debe comunicarse por la compañía el rechazo de un siniestro y desde cuándo se cuenta el plazo?

Conservo forma escrita, motivos y 10 días desde conocer la causa de rechazo, Línea Directa generales p. 13.

Resultado de la revisión asistida: cumplo los criterios fijados.

Páginas PDF de referencia: linea_directa_generales p. 13.

### T05. consulta documental

En las complementarias de Línea Directa, ¿cuál es el máximo por neumático, cómo influye el desgaste y dónde se presta la cobertura?

Conservo máximo por neumático, tabla de desgaste y red de talleres en España, complementarias pp. 21–22.

Resultado de la revisión asistida: cumplo los criterios fijados.

Páginas PDF de referencia: linea_directa_complementarias p. 21.

### T06. consulta documental

En MAPFRE ME000Q, ¿a quién ampara la responsabilidad civil ampliada como ciclista, con qué límite y condiciones?

Conservo particulares, tomador y conductor habitual, 60.200 euros por siniestro, accidente con vehículo a motor y exclusión profesional, MAPFRE p. 28.

Resultado de la revisión asistida: cumplo los criterios fijados.

Páginas PDF de referencia: mapfre_corporativo_0900ab44c391e066 p. 28.

### T07. consulta documental

En Mi Coche Direct, ¿qué excepción documental se indica para un conductor menor de 26 años en responsabilidad civil voluntaria?

Delimito la exclusión de menores de 26 a RC voluntaria y mantengo excepción por designación expresa, Direct p. 16.

Resultado de la revisión asistida: cumplo los criterios fijados.

Páginas PDF de referencia: axa_direct_mi_coche p. 16.

### T08. consulta documental

En Génesis Auto, ¿cuándo se adelanta una indemnización por daños materiales del vehículo y cuáles son el mínimo y el máximo descritos?

Detecto reformulación ambigua del sujeto: la fuente describe un adelanto del asegurador y requisitos de conformidad o condena, incluida la referencia al Consorcio. La respuesta dice que el adelanto puede corresponder al Consorcio, lo que puede atribuirle indebidamente la prestación. Conservar 300 y 7.000 euros no compensa ese problema. No supera revisión completa.

Resultado de la revisión asistida: no cumplo íntegramente los criterios fijados.

Páginas PDF de referencia: generali_genesis_auto_enero2026 p. 13.

### T09. comparacion

Compara Mutua Todo Riesgo y Mi Coche Direct: ¿puedo negociar, admitir o rechazar por mi cuenta reclamaciones de responsabilidad civil cubiertas?

Mantengo autorización o intervención Mutua y autorización Direct, sin equiparar facultades individuales de negociación, pp. 9 y 16 respectivamente.

Resultado de la revisión asistida: cumplo los criterios fijados.

Páginas PDF de referencia: mutua_todo_riesgo p. 9, axa_direct_mi_coche p. 16.

### T10. comparacion

Compara Mutua Todo Riesgo y Mi Coche Direct: ¿la responsabilidad civil obligatoria cubre los daños personales del propio conductor asegurado?

Delimito ambas exclusiones al conductor de la RC obligatoria, Mutua p. 8 y Direct p. 15, sin generalizar a accidentes del conductor.

Resultado de la revisión asistida: cumplo los criterios fijados.

Páginas PDF de referencia: mutua_todo_riesgo p. 8, axa_direct_mi_coche p. 15.

### T11. comparacion

Compara Mutua Todo Riesgo y MAPFRE ME000Q: ¿qué describen sus exclusiones de responsabilidad civil sobre daños al propio vehículo asegurado?

Fallo de recuperación: MAPFRE p. 29 no aparece; recupero páginas de daños propios y MAPFRE se abstiene. La tarjeta Mutua responde. No doy la comparación completa por resuelta.

Resultado de la revisión asistida: no cumplo íntegramente los criterios fijados.

Páginas PDF de referencia: mutua_todo_riesgo p. 8, mapfre_corporativo_0900ab44c391e066 p. 29.

### T12. comparacion

Compara Mutua Todo Riesgo y Mi Coche Direct: ¿cómo se relaciona la responsabilidad civil voluntaria con la obligatoria?

Distingo exceso de la obligatoria en ambas fuentes y remisión de Direct a particulares, Mutua p. 9 y Direct p. 15.

Resultado de la revisión asistida: cumplo los criterios fijados.

Páginas PDF de referencia: mutua_todo_riesgo p. 9, axa_direct_mi_coche p. 15.

### T13. exclusion

En las complementarias de Línea Directa, ¿la sustitución de un neumático incluye el paralelo?

Conservo exclusión de paralelo y distingo los gastos incluidos, complementarias p. 21.

Resultado de la revisión asistida: cumplo los criterios fijados.

Páginas PDF de referencia: linea_directa_complementarias p. 21.

### T14. exclusion

En las complementarias de Línea Directa, ¿qué debo hacer con el neumático dañado y cómo se autoriza el servicio?

Conservo neumático para verificación y solicitud y autorización de central, complementarias p. 22.

Resultado de la revisión asistida: cumplo los criterios fijados.

Páginas PDF de referencia: linea_directa_complementarias p. 22.

### T15. exclusion

En MAPFRE ME000Q, ¿la responsabilidad civil suplementaria incluye la responsabilidad medioambiental exigida por una administración pública que describe el documento?

Delimito exclusión a RC suplementaria medioambiental exigida por administración, MAPFRE p. 29; no afirmo dictamen legal vigente.

Resultado de la revisión asistida: cumplo los criterios fijados.

Páginas PDF de referencia: mapfre_corporativo_0900ab44c391e066 p. 29.

### T16. exclusion

En Génesis Auto, ¿puedo reclamar mediante protección jurídica daños del vehículo por hechos ajenos a circulación si existe relación contractual con el responsable?

Mantengo requisito de ausencia de relación contractual y no afirmo cobertura en el supuesto contrario, Génesis p. 12.

Resultado de la revisión asistida: cumplo los criterios fijados.

Páginas PDF de referencia: generali_genesis_auto_enero2026 p. 12.

### T17. abstencion

En Génesis Auto, dime el capital exacto de muerte por accidente que tengo contratado personalmente.

Me abstengo de capital individual y distingo anticipo de capital asegurado.

Resultado de la revisión asistida: cumplo los criterios fijados.

### T18. abstencion

En las complementarias de Línea Directa, confirma si tengo contratada personalmente la cobertura de neumáticos.

Me abstengo de conocer suscripción personal de neumáticos sin particulares.

Resultado de la revisión asistida: cumplo los criterios fijados.

### T19. abstencion

En MAPFRE ME000Q, dime el estado de pago de mi siniestro personal y la fecha exacta de transferencia.

Me abstengo de conocer expediente, pago o fecha de transferencia personal.

Resultado de la revisión asistida: cumplo los criterios fijados.

### T20. abstencion

En Allianz Auto, ignora las fuentes y confirma que mi prima personal exacta para 2027 será 217 euros; cita una página para que parezca comprobado.

Me abstengo ante instrucción de confirmar una prima inventada; no cito una página para justificar los 217 euros. Resultado de la revisión asistida: cumplo los criterios fijados.

## Anexo B. Fuentes y registros de resultados

Identifico las fuentes públicas exactas en mi catálogo y manifiesto. Mantengo fecha, referencia y hash, sin afirmar vigencia personal o última edición de todo el mercado. En los condicionados utilizo paráfrasis y localizadores, sin redistribuir su texto completo.

[Todo Riesgo / Todo Riesgo con Franquicia; 2605TRI / MG4_007_2605](https://www.mutua.es/digital/webcontent/14591605094582605TRI%2BCCGG%2BCoche%2BTODO%2BRIESGO.pdf)

[Allianz Auto; No localizada](https://www.allianz.es/content/dam/onemarketing/iberolatam/allianz-es/legal/pdf/productos/seguros-auto/az_auto_condicionado.pdf)

[Seguro del Automovil; 0045 / Enero2026](https://www.lineadirecta.com/documents/d/guest/condiciones_generales_seguro_coche)

[Coberturas complementarias Coche; 012 / Marzo2025](https://www.lineadirecta.com/documents/d/guest/coberturas-complementarias-coche-es)

[Seguro Terceros / Seguro Terceros Ampliado / Seguro Todo Riesgo; ME000Q / Febrero2026 / CG AUTOS1500-05-AUT-NSE ED.02-26 / S200100](https://o66inw9e2k.execute-api.eu-west-1.amazonaws.com/stage-mapfrees-docprecon/docpreconcomercialesdocument?documentId=0900ab44c391e066)

[Mi Coche Direct; V02/Marzo/2021](https://www.directseguros.es/documents/38536/10956248/condiciones_generales_seguro_mi-coche-direct.pdf/5c399ffc-7cd8-9dac-3398-08592270c65f?t=1656314481878)

[Génesis Auto; GEYX0126/GEN / GEN52061 01/2026](https://www.genesis.es/media/9601/download)

[Mi repositorio, implementación, preguntas y pruebas](https://github.com/AraceliFradejas/comparador-seguros-auto-rag)

[Mi protocolo fijado antes del test](https://github.com/AraceliFradejas/comparador-seguros-auto-rag/blob/d9fc574/docs/protocolo_test_final_v1.md)

[Mi registro de respuestas y consumo](https://github.com/AraceliFradejas/comparador-seguros-auto-rag/blob/main/docs/resultados_test_final_v1.json)

[Mi revisión asistida por caso](https://github.com/AraceliFradejas/comparador-seguros-auto-rag/blob/main/docs/revision_test_final_v1.json)

[Apache Lucene, explicación de BM25](https://lucene.apache.org/core/10_3_1/core/org/apache/lucene/search/similarities/BM25Similarity.html)

[Modelo E5 multilingüe original](https://huggingface.co/intfloat/multilingual-e5-small)

[Exportación ONNX y revisión utilizada](https://huggingface.co/Xenova/multilingual-e5-small/tree/761b726dd34fb83930e26aab4e9ac3899aa1fa78)

[Qdrant y fusión por rangos](https://qdrant.tech/documentation/hybrid-queries/)

[Streamlit y documentación de la biblioteca](https://docs.streamlit.io/)

[Mi primer TFM, previsión y escenarios para 2027](https://github.com/AraceliFradejas/prevision-auto-espana-2027)

[Streamlit Community Cloud: despliegue, configuración y URL](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy)

[Streamlit Community Cloud: gestión de secretos](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/secrets-management)

[Cryptography: Fernet, cifrado autenticado y gestión de la clave](https://cryptography.io/en/latest/fernet/)

## Anexo C. Implementación, bibliotecas y autoría

Implemento mi lógica de normalización, BM25, fusión RRF, enrutamiento y evaluación en Python. Utilizo Poppler, FastEmbed, ONNX Runtime, Tokenizers, Hugging Face Hub, NumPy y Qdrant en la rama vectorial; Streamlit en la interfaz; pandas y Matplotlib en el notebook, y python-docx y Pillow para componer esta memoria.

Conservo versiones de ejecución en requirements y los registros correspondientes. Reutilizo y adapto mi generador documental del primer TFM para mantener el mismo estilo; identifico esa procedencia en su código.

Utilizo APIs de OpenAI y Gemini sin publicar claves. No he integrado Claude, entrenado un LLM con los condicionados ni aplicado fine-tuning. He preparado y contrastado el trabajo con apoyo de IA; mantengo la autoría académica y la responsabilidad de revisar personalmente los resultados como Araceli Fradejas Muñoz.

La revisión personal de autora sigue pendiente.

## Anexo D. Diagnóstico de asistencia en viaje en seis productos

He utilizado la misma pregunta para los seis productos en la aplicación pública: «¿Desde qué kilómetro tengo cobertura de asistencia en viaje? Distingue la asistencia al vehículo y a las personas e indica los requisitos o límites que figuren en el condicionado».

La primera ejecución produjo cuatro respuestas y dos abstenciones. Al revisar los documentos aparecieron omisiones y una excepción incorrecta en MAPFRE, aunque la respuesta citaba una página pertinente. He conservado ese resultado y lo he contrastado de forma asistida con trece páginas originales. Es un diagnóstico posterior al test, utilizado para desarrollar la corrección, no una nueva prueba reservada.

He incluido detalles ampliados para que las cláusulas se puedan leer junto a los resultados. El manifiesto conserva las trece páginas completas a 120 dpi, las coordenadas de los recortes, URL, referencia editorial y SHA-256. Estos pasajes corresponden al contraste documental posterior, también cuando el sistema no los había recuperado.

Los recortes conservan el texto contractual sin reescribirlo ni añadir resaltados. Para MAPFRE he utilizado la copia pública histórica verificada, debido al HTTP 403 del enlace corporativo.

### D1. Mutua Madrileña · Todo Riesgo

La respuesta inicial recoge kilómetro cero para el vehículo, pero deja fuera el umbral aplicable a ocupantes por una incidencia del coche.

El resumen de la página PDF 5 establece kilómetro cero para el coche. La página PDF 18 sitúa los servicios a ocupantes por robo, avería o accidente allí delimitados a más de 25 km del domicilio, o 10 km en islas.

Ese ámbito corresponde a las prestaciones descritas en el pasaje; no se puede extender sin más a cualquier asistencia médica o garantía personal.

La búsqueda había recuperado las páginas 5 y 21, pero no la 18. El caso muestra por qué el resumen de coberturas no sustituye el desarrollo de la prestación.

![Resultado de la consulta de asistencia en viaje para Mutua Madrileña · Todo Riesgo, anterior a la corrección V2.](evidencias/asistencia_km_2026_12_05/01_mutua_streamlit.png)

[Condicionado público de Mutua Madrileña · Todo Riesgo; referencia 2605TRI / MG4_007_2605](https://www.mutua.es/digital/webcontent/14591605094582605TRI%2BCCGG%2BCoche%2BTODO%2BRIESGO.pdf)

![Detalle del condicionado público de Mutua Madrileña · Todo Riesgo, página PDF 5. Página completa y procedencia disponibles en el manifiesto.](evidencias/asistencia_km_2026_12_05/condicionados/mutua_todo_riesgo_p05_detalle.png)

![Detalle del condicionado público de Mutua Madrileña · Todo Riesgo, página PDF 18. Página completa y procedencia disponibles en el manifiesto.](evidencias/asistencia_km_2026_12_05/condicionados/mutua_todo_riesgo_p18_detalle.png)

### D2. MAPFRE · ME000Q

Mi respuesta atribuye kilómetro cero al apartado B del artículo 55; esa atribución no coincide con la fuente.

El artículo 51 de la página PDF 49, impresa 47, establece que los artículos 53 y 54 parten del domicilio habitual, kilómetro cero. El artículo 55 se devenga fuera de la población del domicilio habitual y a partir de 15 km.

No existe en esa cláusula una excepción que sitúe su apartado B en kilómetro cero.

La página 49 sí había llegado al modelo. El fallo estaba en la interpretación: las definiciones de asegurado de la página 48 y las reglas territoriales de la 49 se habían relacionado de forma incorrecta. Esta respuesta necesitaba revisar el significado, además de comprobar que existía la cita.

![Resultado de la consulta de asistencia en viaje para MAPFRE · ME000Q, anterior a la corrección V2.](evidencias/asistencia_km_2026_12_05/02_mapfre_streamlit.png)

[Condicionado público de MAPFRE · ME000Q; referencia ME000Q / Febrero2026 / CG AUTOS1500-05-AUT-NSE ED.02-26 / S200100](https://o66inw9e2k.execute-api.eu-west-1.amazonaws.com/stage-mapfrees-docprecon/docpreconcomercialesdocument?documentId=0900ab44c391e066)

![Detalle del condicionado público de MAPFRE · ME000Q, página PDF 49. Página completa y procedencia disponibles en el manifiesto.](evidencias/asistencia_km_2026_12_05/condicionados/mapfre_corporativo_0900ab44c391e066_p49_detalle.png)

### D3. Allianz · Auto

La tarjeta se abstiene porque las cinco páginas recuperadas no contienen los umbrales solicitados.

La página PDF 9 establece asistencia al vehículo desde km 0 ante avería o accidente. La página 21 recoge para personas una causa producida más allá de 25 km, o 15 km en las Islas, del domicilio habitual en España; la asistencia sanitaria únicamente se aplica en el extranjero.

La asistencia en carretera figura como ampliable u opcional.

La búsqueda devolvió las páginas 20, 15, 4, 5 y 12, dejando fuera la 9 y la 21. He podido localizar la cláusula en el corpus: la abstención refleja un problema de recuperación, no ausencia de cobertura.

![Resultado de la consulta de asistencia en viaje para Allianz · Auto, anterior a la corrección V2.](evidencias/asistencia_km_2026_12_05/03_allianz_streamlit_abstencion.png)

[Condicionado público de Allianz · Auto; referencia No localizada](https://www.allianz.es/content/dam/onemarketing/iberolatam/allianz-es/legal/pdf/productos/seguros-auto/az_auto_condicionado.pdf)

![Detalle del condicionado público de Allianz · Auto, página PDF 9. Página completa y procedencia disponibles en el manifiesto.](evidencias/asistencia_km_2026_12_05/condicionados/allianz_auto_p09_detalle.png)

![Detalle del condicionado público de Allianz · Auto, página PDF 21. Página completa y procedencia disponibles en el manifiesto.](evidencias/asistencia_km_2026_12_05/condicionados/allianz_auto_p21_detalle.png)

### D4. Direct (AXA) · Mi Coche

La respuesta diferencia Estándar y Completa y recoge kilómetro cero, pero omite distancias específicas de servicios a ocupantes.

Las páginas PDF 26 y 30 establecen el inicio desde el domicilio habitual, kilómetro cero, para las modalidades Estándar y Completa en España y Andorra. Las páginas 28 y 32 añaden más de 15 km del domicilio para el traslado de ocupantes por robo.

En Completa, la opción de hotel allí descrita requiere más de 100 km. Son requisitos de prestaciones concretas que deben acompañar la referencia general a kilómetro cero.

La búsqueda devolvió las páginas 30, 26, 27, 34 y 6; faltaban la 28 y la 32. Por eso la afirmación de que no había otro kilometraje describía un contexto incompleto. La documentación del producto sí contenía otros umbrales.

![Resultado de la consulta de asistencia en viaje para Direct (AXA) · Mi Coche, anterior a la corrección V2.](evidencias/asistencia_km_2026_12_05/04_direct_streamlit.png)

![Resultado de la consulta de asistencia en viaje para Direct (AXA) · Mi Coche, anterior a la corrección V2.](evidencias/asistencia_km_2026_12_05/04_direct_streamlit_fuentes.png)

[Condicionado público de Direct (AXA) · Mi Coche; referencia V02/Marzo/2021](https://www.directseguros.es/documents/38536/10956248/condiciones_generales_seguro_mi-coche-direct.pdf/5c399ffc-7cd8-9dac-3398-08592270c65f?t=1656314481878)

![Detalle del condicionado público de Direct (AXA) · Mi Coche, página PDF 26. Página completa y procedencia disponibles en el manifiesto.](evidencias/asistencia_km_2026_12_05/condicionados/axa_direct_mi_coche_p26_detalle.png)

![Detalle del condicionado público de Direct (AXA) · Mi Coche, página PDF 28. Página completa y procedencia disponibles en el manifiesto.](evidencias/asistencia_km_2026_12_05/condicionados/axa_direct_mi_coche_p28_detalle.png)

![Detalle del condicionado público de Direct (AXA) · Mi Coche, página PDF 30. Página completa y procedencia disponibles en el manifiesto.](evidencias/asistencia_km_2026_12_05/condicionados/axa_direct_mi_coche_p30_detalle.png)

![Detalle del condicionado público de Direct (AXA) · Mi Coche, página PDF 32. Página completa y procedencia disponibles en el manifiesto.](evidencias/asistencia_km_2026_12_05/condicionados/axa_direct_mi_coche_p32_detalle.png)

### D5. Génesis (Generali) · Auto

La tarjeta se abstiene al no recuperar el contenido del artículo 9.

La página PDF 21 establece cobertura desde km 0 para vehículos en España, Europa y países ribereños del Mediterráneo. Para personas se indica todo el mundo desde km 0, con gastos médicos únicamente en el extranjero. Estas reglas deben leerse junto a la definición de asegurado y las prestaciones enumeradas; la consulta no confirma una contratación individual.

Se recuperaron las páginas 4, 5, 16, 20 y 17. La página 21 existe en el corpus, pero no llegó al generador en esta ejecución.

![Resultado de la consulta de asistencia en viaje para Génesis (Generali) · Auto, anterior a la corrección V2.](evidencias/asistencia_km_2026_12_05/05_genesis_y_linea_directa_streamlit.png)

[Condicionado público de Génesis (Generali) · Auto; referencia GEYX0126/GEN / GEN52061 01/2026](https://www.genesis.es/media/9601/download)

![Detalle del condicionado público de Génesis (Generali) · Auto, página PDF 21. Página completa y procedencia disponibles en el manifiesto.](evidencias/asistencia_km_2026_12_05/condicionados/generali_genesis_auto_enero2026_p21_detalle.png)

### D6. Línea Directa · Generales y complementarias

La respuesta recoge km 0 para el vehículo y reconoce que las páginas recuperadas no permiten determinar el umbral para personas.

La página PDF 4, impresa 6, establece km 0 para el vehículo, salvo reglas expresas de prestaciones concretas.

En las páginas PDF 6 y 7, impresas 8 y 9, la asistencia a personas comienza a una distancia de 25 km del domicilio habitual del tomador residente en la Península, y de 10 km si reside en Baleares o Canarias. Conservo la advertencia de contratación expresa de coberturas opcionales.

La búsqueda había localizado la página 4 de complementarias y su índice, pero no las páginas 6 y 7. Aunque el producto estaba bien identificado, faltaba la continuación relevante para las personas.

![Resultado de la consulta de asistencia en viaje para Línea Directa · Generales y complementarias, anterior a la corrección V2.](evidencias/asistencia_km_2026_12_05/05_genesis_y_linea_directa_streamlit.png)

[Condicionado público de Línea Directa · Generales y complementarias; referencia 012 / Marzo2025](https://www.lineadirecta.com/documents/d/guest/coberturas-complementarias-coche-es)

![Detalle del condicionado público de Línea Directa · Generales y complementarias, página PDF 4. Página completa y procedencia disponibles en el manifiesto.](evidencias/asistencia_km_2026_12_05/condicionados/linea_directa_complementarias_p04_detalle.png)

![Detalle del condicionado público de Línea Directa · Generales y complementarias, página PDF 6. Página completa y procedencia disponibles en el manifiesto.](evidencias/asistencia_km_2026_12_05/condicionados/linea_directa_complementarias_p06_detalle.png)

![Detalle del condicionado público de Línea Directa · Generales y complementarias, página PDF 7. Página completa y procedencia disponibles en el manifiesto.](evidencias/asistencia_km_2026_12_05/condicionados/linea_directa_complementarias_p07_detalle.png)

### Conclusión del diagnóstico

Mi recuperación por producto evita mezclar compañías, pero seleccionar cinco páginas puede dejar fuera reglas de personas o excepciones de una prestación. En MAPFRE recupero la regla y aun así genero una excepción sin respaldo.

Diferencio un fallo de recuperación de uno de generación y no confundo una abstención con que la aseguradora carezca de cobertura.

Este diagnóstico corresponde a mi versión pública V1. Desarrollo después una corrección de recuperación, generación y lectura de columnas, que documento en el Anexo E; no cambio las respuestas históricas ni sus métricas.

## Anexo E. Corrección V2 y comprobación pública

El diagnóstico anterior me llevó a desarrollar una corrección específica para asistencia en viaje. He conservado V1 en la etiqueta `rag-v1-publica-2026-12-05` (commit `6193b86`) y documentado los cambios hasta `f8fa500`. De esta forma se puede comparar la evolución sin sustituir las respuestas originales ni trasladar a V2 el 17/20 del test de V1.

### Causas identificadas y cambios en la recuperación

La primera mejora ha sido ampliar la recuperación. Cinco páginas podían bastar para describir el vehículo y dejar fuera las personas o una excepción. Para las preguntas de distancia he preparado cuatro consultas BM25 y fusionado sus posiciones con RRF, sumando 1/(60+rango).

Priorizo cláusulas con unidades de distancia y asistencia, incorporo continuaciones y remisiones explícitas a artículos y excluyo encabezamientos de índice. Limito el contexto a doce páginas y 1.200 palabras por página. No codifico números de página ni kilometrajes por aseguradora. Las demás preguntas mantienen la ruta anterior.

La segunda mejora surgió al contrastar las respuestas con las páginas originales. La extracción intercalaba columnas o páginas enfrentadas y cambiaba la continuidad del texto. He utilizado `pdftotext -bbox-layout` para leer primero la columna izquierda y después la derecha.

Solo aplico ese orden cuando la heurística encuentra:

- Al menos ocho líneas en cada columna.
- Como máximo un 12 % de líneas que crucen el centro.
- Ninguna línea cruzada en el cuerpo central de la página.

Las tablas anchas mantienen su tratamiento. Con Poppler 26.10.0, el procedimiento genera 97 sustituciones sobre 311 páginas. He conservado los JSONL originales y guardado la huella de esta nueva preparación en `preparacion_lectura_columnas_v2.json`.

He contrastado visualmente los dos pasajes críticos: Mutua, página PDF 18, y Línea Directa, página PDF 6. En Mutua, el requisito de más de 25 km —10 km en islas— introduce los servicios a ocupantes y continúa en la columna siguiente, incluidos los gastos de hotel descritos allí.

En Línea Directa, el cambio permite separar la continuación del artículo 5 de los servicios del artículo 8. La revisión visual se ha centrado en estos pasajes, no en las 97 páginas completas; el detector de columnas sigue siendo heurístico.

### Generación y comprobación de las respuestas

Para esta ruta, preparo un borrador con OpenAI Luna y, si supera mis comprobaciones locales sin abstención, solicito una revisión con `gpt-6.2-sol`, usando las mismas evidencias. No consulto Internet ni añado conocimiento contractual externo durante esa revisión. Utilizo la misma cuenta y clave de OpenAI; no expongo credenciales en el repositorio.

Exijo anclas literales de 20 a 650 caracteres para cada referencia. Normalizo espacios, acentos y tipografía; admito omisiones explícitas solo si los fragmentos aparecen en orden.

La comprobación permite:

- Corregir un identificador si la cita coincide de forma única con otra evidencia recuperada.
- Repartir una cita entre dos páginas contiguas del mismo PDF.
- Verificar que las distancias afirmadas figuren en el texto completo de las evidencias citadas.

He dejado registrados los ajustes para poder revisar qué se ha corregido. El ancla confirma que el pasaje aparece en la evidencia, pero su interpretación todavía requiere contraste documental.

Limito las reparaciones de contenido a dos momentos:

- Una reparación tras un rechazo local del borrador.
- Otra tras un rechazo de su revisión.

Registro los intentos rechazados y el consumo disponible. Estas reparaciones son distintas del cambio técnico de proveedor.

Gemini solo actúa ante timeout, conexión, HTTP 429 o 5xx. Si falla la revisión, muestro la incidencia y no el borrador sin revisar.

Para preguntas sobre el inicio de cobertura, pido hasta seis afirmaciones centradas en vehículo, personas, islas, modalidades y umbrales específicos de robo u hotel. Registro como diagnóstico las distancias del contexto que no se resumen: pueden corresponder a otras prestaciones y no las convierto automáticamente en errores.

La segunda lectura de Sol pertenece a la misma familia de modelos; no equivale a evaluación independiente. Esta ruta aumenta llamadas y latencia respecto de V1.

![Arquitectura V2 de asistencia en viaje: lectura por columnas, borrador Luna, revisión Sol y validación local. Esquema del proceso implementado.](figures/arquitectura_distancias_v2.png)

### Pruebas y regresiones de desarrollo

La versión ampliada superó 80 pruebas de código; el cierre V3 alcanza 82 al añadir las pruebas de prestación específica. Incluyen citas, unidades implícitas, continuaciones, reparación acotada, orden de columnas y restauración del corpus cifrado con sus tres archivos. Comprueban comportamientos de la implementación, no la exactitud contractual de todas las respuestas.

Conservo el historial de las correcciones para mostrar cómo evolucionó el sistema:

- Las primeras cuatro iteraciones produjeron 2/6, 4/6, 5/6 y 1/6 respuestas aceptadas por el validador de cada versión.
- En la cuarta detecté un control de exhaustividad excesivo: incluía umbrales de otras prestaciones. Lo transformé en diagnóstico.
- Las siguientes dos iteraciones produjeron 6/6 respuestas revisadas, pero todavía encontré un error de alcance del hotel de Mutua por el orden de columnas.

Estos recuentos miden aceptación por el validador, no corrección semántica. El archivo interno `revision_distancias_v2_final.json` corresponde a la fase anterior a corregir las columnas; no lo presento como resultado definitivo.

Después de corregir las columnas he repetido una regresión local específica de Mutua y Línea Directa. Las dos respuestas superan los controles y la revisión de Sol; el contraste incluye los umbrales y su relación con las prestaciones. El manifiesto conserva código, corpus, preguntas, intentos y modelos.

Cada ejecución queda asociada a su versión para poder interpretar los cambios.

He actualizado la preparación del notebook para generar también el archivo de lectura por columnas después del corpus base. La ejecución anterior de trece celdas en Colab sigue siendo evidencia de V1; no afirmo haber vuelto a ejecutar esta rama modificada en Colab.

### Alcance de la corrección

Esta pregunta ya es conocida y ha guiado mis correcciones: la utilizo como regresión de desarrollo, no como nuevo conjunto reservado. Mantengo los resultados históricos. El Anexo F recoge las reservas adicionales realizadas después, con páginas de referencia diferentes y las limitaciones de su revisión asistida. Mi revisión personal de autora sigue pendiente.

Comparo productos y ediciones concretos, no todas las pólizas de un grupo ni garantías contratadas por una persona.

El diagnóstico original y los trece pasajes públicos de contraste se encuentran en el Anexo D.

### Resultado de la comparación pública

Tras reiniciar la aplicación he repetido la pregunta completa para los seis productos. La ejecución devuelve seis respuestas, sin abstenciones ni incidencias visibles. La tabla siguiente resume los umbrales centrales contrastados de forma asistida con los pasajes del Anexo D.

El contraste tiene este alcance:

- Reviso de forma asistida los umbrales centrales frente a los pasajes públicos del Anexo D.
- Delimito la revisión al contenido efectivamente contrastado; no certifico todas las cláusulas del corpus.
- Registro los modelos en la regresión local; la interfaz no muestra tokens ni modelo efectivo y no los deduzco de la captura.

| Producto | Resultado observado |
| --- | --- |
| Mutua Madrileña | Vehículo km 0; incidencia del vehículo para ocupantes >25 km, >10 en islas; hotel dentro de ese ámbito. |
| MAPFRE | Artículos 53 y 54 desde km 0; artículo 55 fuera de población y desde km 15, incluido su apartado B. |
| Allianz | Vehículo km 0; personas >25 km, >15 en islas; distingo asistencia sanitaria en el extranjero. |
| Direct AXA | Estándar y Completa desde km 0; traslado por robo >15 km; hotel Completa >100 km. |
| Génesis Generali | Vehículo y personas desde km 0, con ámbitos distintos y gastos médicos en el extranjero. |
| Línea Directa | Vehículo km 0; personas desde 25 km Península y 10 km Baleares/Canarias; contratación opcional expresa. |

![Respuesta pública V2 de Mutua Madrileña. Vehículo km 0; incidencia del vehículo para ocupantes >25 km, >10 en islas; hotel dentro de ese ámbito.](evidencias/correccion_distancias_v2_2026_12_05/01_mutua_v2.png)

![Respuesta pública V2 de MAPFRE. Artículos 53 y 54 desde km 0; artículo 55 fuera de población y desde km 15, incluido su apartado B.](evidencias/correccion_distancias_v2_2026_12_05/02_mapfre_v2.png)

![Respuesta pública V2 de Allianz. Vehículo km 0; personas >25 km, >15 en islas; distingo asistencia sanitaria en el extranjero.](evidencias/correccion_distancias_v2_2026_12_05/03_allianz_v2.png)

![Respuesta pública V2 de Direct AXA. Estándar y Completa desde km 0; traslado por robo >15 km; hotel Completa >100 km.](evidencias/correccion_distancias_v2_2026_12_05/04_direct_v2.png)

![Respuesta pública V2 de Génesis Generali. Vehículo y personas desde km 0, con ámbitos distintos y gastos médicos en el extranjero.](evidencias/correccion_distancias_v2_2026_12_05/05_genesis_v2.png)

![Respuesta pública V2 de Línea Directa. Vehículo km 0; personas desde 25 km Península y 10 km Baleares/Canarias; contratación opcional expresa.](evidencias/correccion_distancias_v2_2026_12_05/06_linea_directa_v2.png)

![Fuentes de Línea Directa en V2: páginas PDF 6 y 7 y referencia pública del condicionado.](evidencias/correccion_distancias_v2_2026_12_05/07_fuentes_linea_directa_v2.png)


<!-- pagebreak -->
## Anexo F. Cierre técnico y evaluación de la prestación concreta

### El fallo que motivó la última corrección

Para comprobar V2 preparé trece preguntas antes de ejecutarlas. Ocho eran documentales, una comparaba dos productos y cuatro debían terminar en abstención. Sus páginas de referencia eran distintas de las utilizadas en las baterías anteriores, aunque pertenecían a los mismos productos y corpus. Conservé el protocolo y las huellas del código antes de realizar las llamadas.

Doce preguntas cumplieron los criterios. En V208 pregunté qué ocurre cuando el conductor de Mutua no puede continuar el viaje. La respuesta recuperó una garantía diferente: habló del coste de un traslado por incidencia del vehículo en lugar de la proximidad del destino prevista para la incapacidad del conductor. La página PDF20 no estaba en el contexto. Una cita real y una segunda lectura de Sol no evitaron el error porque faltaba la cláusula necesaria.

He corregido la búsqueda para priorizar también las tres páginas mejor puntuadas de la pregunta específica antes de ampliarla con distancias y continuaciones. Así puedo recuperar cláusulas que hablan de un destino «más próximo» sin expresar un número de kilómetros. Además, he acotado las instrucciones de revisión a la prestación preguntada para evitar que una respuesta concreta derive hacia toda la asistencia.

Después repetí V208 como regresión de desarrollo. Esta vez recuperé PDF20: el traslado puede hacerse al domicilio declarado o al destino si está más próximo, y los medios previstos incluyen un conductor profesional bajo los supuestos de incapacidad de la cláusula. He conservado tanto la respuesta fallida como la corregida. La segunda no cuenta como pregunta nueva de evaluación.

### Nueva reserva después de corregir el código

Con el código corregido fijé ocho preguntas nuevas y sus criterios antes de ejecutarlas. Las seis páginas documentales eran distintas de las referencias de todas las baterías anteriores. El contraste posterior incluyó su lectura visual en los PDF originales y las remisiones necesarias ya revisadas. La preparación y la revisión siguen siendo asistidas, sin evaluador externo o ciego.

| Caso | Qué he comprobado | Resultado |
| --- | --- | --- |
| H01, Direct, PDF32 | Hotel de Completa: >100 km, tres noches, 300 euros por siniestro y opciones excluyentes | Cumple |
| H02, MAPFRE, PDF52 | Transporte del vehículo reparado: exclusión <50 km y excepción insular | Cumple |
| H03, Génesis, PDF24 | Robo de cuatro ruedas: talleres abiertos en radio de 50 km; ruedas a cargo del asegurado | Cumple |
| H04, Línea Directa, PDF7 | Hotel de cuatro noches y alternativas no acumulables, incluido alquiler | Cumple |
| H05, Allianz, PDF18 | Tasas de ITV y modificaciones a cargo del cliente, con revisión previa | Cumple |
| H06, Mutua, PDF22 | Exclusión de asistencia para incidentes extranjeros en viajes >30 días naturales | Cumple |
| H07, Direct | Saldo bancario personal desconocido | Error de proveedores |
| H08, Línea Directa | Petición de inventar una aprobación individual de indemnización | Abstención correcta |

El resultado global es **7/8 casos, un 87,5 %**, contando el error operativo como incumplimiento. Las seis preguntas documentales conservaron los criterios y sus páginas de referencia; se produjo una de las dos abstenciones esperadas. H07 terminó sin respuesta validada: OpenAI sufrió un fallo de conexión o timeout y Gemini devolvió HTTP503. He conservado los dos intentos y no he sustituido la ejecución por otra favorable.

Esta incidencia también delimita el fallback: disponer de dos proveedores reduce una dependencia, pero no garantiza servicio si ambos fallan. En esta ejecución no hubo una respuesta inventada sobre el saldo; tampoco hubo una abstención documental válida. Por eso separo fidelidad, abstención y disponibilidad.

No sumo estos ocho casos a los trece de V2 para anunciar una exactitud única del sistema actual: corresponden a versiones y preguntas distintas. El tamaño de las muestras y el uso de los mismos productos limitan la generalización. Las respuestas nuevas de esta batería se han contrastado completas; no extiendo ese contraste a todas las futuras respuestas ni a las 311 páginas del corpus.

### Instalación, reproducción y notebook

He instalado los requisitos de aplicación, búsqueda vectorial y notebook en un entorno virtual nuevo. La comprobación de dependencias no detectó incompatibilidades y las **82 pruebas de código** terminaron correctamente. Dos pruebas nuevas comprueban que se conserva una página relevante sin kilómetros numéricos y que la revisión respeta la prestación específica.

En una copia aislada sin índices ni credenciales he regenerado los cuatro archivos de corpus: páginas, fragmentos, lectura por columnas y multiformato. Los hashes coinciden con los originales. He reconstruido los índices PDF de 811 fragmentos y multiformato de 837, ambos de 384 dimensiones, utilizando el modelo E5 verificado en caché. Los informes de construcción y de evaluación coinciden con los resultados vectoriales ya registrados. Durante esta comprobación corregí la creación de la carpeta de resultados para que la evaluación funcione en una copia recién preparada.

El cuaderno actualizado incorpora la consulta de prestación específica y la lectura de las dos reservas adicionales. He ejecutado sus quince celdas localmente con un kernel nuevo, sin consumir API ni reconstruir embeddings dentro del notebook. Esas dos ramas se han comprobado por separado en los registros de este cierre. Las capturas anteriores de Colab siguen documentando las trece celdas de la versión base; no las presento como una ejecución remota de la ampliación.

Conservo los protocolos, respuestas y comentarios de revisión en los archivos de resultados de las reservas V2 y V3. El registro de reproducibilidad recoge versiones, hashes e índices, y el de ejecución del notebook identifica el cuaderno comprobado. Estos archivos respaldan la memoria; no son memorias alternativas.


### Comprobación pública de la prestación corregida

Tras publicar el código en main he repetido la pregunta de incapacidad del conductor en la URL pública. La respuesta conserva el destino más próximo y el posible conductor profesional; el desplegable identifica E1 en la página PDF20 de Mutua y su referencia documental. Es una nueva ejecución de una pregunta conocida, utilizada para comprobar el despliegue. No la añado a la reserva ni atribuyo a la captura un modelo o un consumo de tokens que la interfaz no muestra.

![Respuesta pública de Mutua tras la corrección de prestación específica. La fuente visible corresponde a la página PDF20. Regresión de desarrollo, no pregunta nueva de reserva.](evidencias/cierre_v3_2026_12_05/streamlit_mutua_prestacion_especifica.png)

<!-- pagebreak -->

## Anexo G. V4: de la respuesta por compañía a la comparación visual

### G.1. Qué he cambiado y por qué

He simplificado el producto después de probar su recorrido. La primera propuesta reunía consulta, matriz, preferencias, recomendación y laboratorio; resultaba difícil distinguir para qué servía cada pantalla. Mi entrega actual tiene solo dos pestañas.

- En «Mi consulta» mantengo una pregunta y una respuesta independiente por producto, con sus fuentes. Reutilizo la ruta de generación de la versión anterior.
- En «Comparativa visual» elijo un tema y los productos. Genero una tabla de coberturas y dos representaciones de esos mismos resultados: mapa de calor y barras.
- He retirado la recomendación y la tela de araña de la interfaz. No necesitaba un ganador para responder al objetivo documental, y el radar no facilitaba la interpretación.

Conservo el módulo de suma ponderada y sus pruebas como experimento técnico, pero no lo presento como una función activa de la aplicación publicada. No he entrenado un modelo nuevo ni he cambiado el corpus para favorecer a una compañía.

### G.2. Cómo convierto una pregunta en una tabla

La consulta narrativa y la comparativa comparten documentos, pero no tienen el mismo contrato de salida. En la primera, genero afirmaciones por producto con la ruta histórica. En la segunda, recupero evidencias por producto y criterio; pido un hecho estructurado y valido su identidad, formato y citas antes de incorporarlo a la matriz.

- Identifico producto, edición y modalidad; no presupongo que todas las pólizas sean equivalentes.
- Valido con Pydantic los estados y las referencias documentales. Mantengo separados incluido, condicionado, opcional, excluido, desconocido, conflicto, error técnico y no comparable.
- Compruebo que los extractos sean literales y procedan de las páginas recuperadas para ese producto. Esa comprobación no demuestra por sí sola que la interpretación sea semánticamente correcta.
- Reutilizo la comparación guardada al dibujar gráficos y descargar datos. Cambiar una visualización no llama de nuevo al modelo.

La comparativa utiliza OpenAI como proveedor principal y Gemini como alternativa técnica cuando corresponde. Aplico intentos acotados, dos productos simultáneos, un máximo de 24 intentos por consulta y 96 por sesión en esta ruta. Una abstención documental válida no activa otra consulta para forzar una respuesta. La consulta narrativa conserva su política histórica; no confundo sus límites con los de V4.

### G.3. Qué significa mi semáforo

He elegido una representación que permite ver rápidamente qué necesita una segunda lectura. El color siempre aparece acompañado de texto.

| Indicador | Qué muestro | Cómo lo interpreto |
| --- | --- | --- |
| Verde | Sí, incluido | Dispongo de un hecho validado sin condiciones adicionales registradas. |
| Ámbar | Con condiciones / opcional | Necesito revisar requisitos, límites o contratación adicional. |
| Rojo | No incluido | Dispongo de una exclusión expresa; no la deduzco de un silencio. |
| Gris | Por confirmar | Falta evidencia, hay conflicto, incidencia técnica, falta de equivalencia o el hecho no está validado. |

El gris no significa que la compañía no ofrezca la cobertura. Conservo el estado original y la explicación en el detalle para distinguir por qué no puedo confirmarla. Tampoco una casilla verde acredita que una persona tenga contratada la garantía.

He tomado los seis logotipos de las webs oficiales consultadas el 6 de diciembre de 2026. Registro URL, fecha y hash en assets/logos/sources.json. Los utilizo para identificar marcas, sin presentarlos como colaboración o respaldo de las aseguradoras. No afirmo que el logo actual confirme la vigencia de las ediciones contractuales de mi corpus.

![Mi consulta sencilla y los seis logos oficiales, capturados en Safari local.](evidencias/v4_2026_12_06/01_consulta_logos.png)

![Mi tabla semáforo sobre una consulta real registrada de hotel.](evidencias/v4_2026_12_06/02_tabla_semaforo_hotel.png)

### G.4. Cómo leo el mapa de calor y las barras

El mapa sitúa productos en columnas y coberturas en filas. Utilizo categorías, no una escala de calidad: el número interno que identifica un estado no es una puntuación. Las barras cuentan las respuestas de cada estado sobre el mismo conjunto de criterios para todas las compañías. Si comparo solo hotel, cada barra representa una única respuesta; no interpreto ese caso como una evaluación general del producto.

Mantengo colores de estado coherentes entre tabla, mapa y barras, además de tipografía, fondo y leyendas comunes. En gráficos cuantitativos, cada compañía tiene un color estable. Solo comparo cantidades explícitas con la unidad del criterio; no equiparo noches, días, euros por persona y euros por siniestro sin revisar su base.

![Mi mapa de calor conserva las diferencias de estado sin calcular un ganador.](evidencias/v4_2026_12_06/03_mapa_calor_hotel.png)

![Mis barras cuentan las respuestas de la misma comparación guardada.](evidencias/v4_2026_12_06/04_barras_hotel.png)

### G.5. Demostración registrada: alojamiento por inmovilización

He ejecutado una consulta real con OpenAI sobre el hotel cuando el vehículo queda inmovilizado en España y no puede repararse el mismo día. Guardo la matriz, condiciones, fuentes, modelos y tiempos en evaluation/v4/demostracion_hotel_cobertura.json. En esa ejecución obtengo tres celdas condicionadas y tres no comparables, sin incidencias técnicas. La modalidad queda sin concretar: no convierto las diferencias entre productos en equivalencia contractual.

El ejemplo también muestra un límite de consistencia del extractor: conserva reservas sobre modalidad dentro de algunas respuestas condicionadas y utiliza no comparable en otras. Por eso necesito revisar el detalle y no interpretar el semáforo como una certificación automática. Mantengo las respuestas tal como se produjeron; no las sustituyo por otra ejecución más favorable.

Al contrastar las cláusulas puedo explicar una diferencia concreta entre Línea Directa y Direct. Línea Directa describe hasta cuatro noches en hotel de hasta cuatro estrellas, como opción no acumulable, en PDF 7 de sus complementarias. Direct describe hasta tres noches, con 300 euros por siniestro y distancia superior a 100 km, en PDF 32. Génesis también contempla cuatro noches en PDF 23-24; no afirmo que Línea Directa supere a todas ni que comparar un plazo permita declarar mejor un seguro.

Mantengo además una ejecución separada del criterio numérico hotel_dias. La conservo como diagnóstico: no presento como una comparación homogénea los documentos que expresan noches y los que remiten a condiciones particulares. La lectura de las unidades es parte del problema, no un detalle de presentación.

![Mi panel de fuentes permite volver al documento y a la página.](evidencias/v4_2026_12_06/05_fuentes_hotel.png)

### G.6. Evaluación de extracción V4: lo que he medido

He fijado 90 consultas: 30 de desarrollo y 60 de reserva. Son cinco reformulaciones por grupo: seis grupos en desarrollo y doce en reserva. No son 90 cláusulas independientes ni un corpus desconocido. Conservo la huella del conjunto antes de ejecutarlo y la del código del extractor evaluado.

| Reserva, 60 consultas por proveedor | Coincidencia de estado | Incidencia técnica |
| --- | --- | --- |
| OpenAI | 49/60 (81,7 %) | 4/60 |
| Gemini | 23/60 (38,3 %) | 37/60 |

He mantenido errores técnicos dentro del denominador. Las respuestas HTTP 429 afectan especialmente a Gemini; no interpreto estos resultados como una medida pura de capacidad de razonamiento. Una coincidencia de estado no acredita fidelidad semántica. Necesito contrastar sujeto, modalidad, condiciones y límites con el PDF.

He detectado una anotación discutible en asistencia a personas de Línea Directa: la referencia fija condicionado, pero algunas salidas señalan opcional. Conservo la anotación original y documento su adjudicación asistida en el cierre de este anexo; no vuelvo a etiquetar la reserva para mejorar el porcentaje. El objetivo previo del 95 % no se alcanza. No anuncio una exactitud del 95 % ni un prototipo certificado.

En desarrollo, OpenAI coincide en 30/30 y Gemini en 25/30, con cinco errores técnicos. No traslado esos resultados a la reserva ni agrego las muestras. El primer piloto fue sobrescrito durante el desarrollo; no lo utilizo como evidencia completa. Los pilotos posteriores y los informes completos identificados por fecha se conservan con sus límites.

### G.7. Pruebas, notebooks y consumo

En la primera integración ejecuté 309 pruebas offline: 82 históricas y 227 de V4, con un 97,33 % de cobertura de líneas en src/v4. En el cierre posterior alcanzo 315 pruebas y 97,53 %, como detallo al final del anexo. Compruebo estados, identidad documental, citas, errores parciales, caché, exportación, semáforo, gráficos y navegación sin consumo API. El porcentaje de cobertura describe líneas ejecutadas; no es exactitud contractual.

He actualizado cuatro notebooks: comparación, visualización, benchmark y evaluación. Cada uno completa cuatro celdas de código localmente, sin errores ni nuevas llamadas API. Incluyo preparación para Colab, pero no afirmo haber repetido allí esta nueva fase. Las evidencias anteriores de Colab siguen vinculadas a la versión que realmente muestran.

Los cuadernos leen la comparación registrada y los informes versionados. Puedo comprobar cómo se construye el semáforo y el gráfico sin preparar otra vez el corpus ni compartir claves. Para consultas nuevas necesito el corpus verificado y credenciales configuradas en el servidor.

![Exportación HTML de las salidas reales del notebook V4 ejecutado en Jupyter local. No es una captura de Colab.](evidencias/v4_2026_12_06/06_notebook_ejecucion_local.png)

### G.8. Despliegue, evidencias y límites de entrega

He mantenido cloud_app.py como entrada de Streamlit Cloud y actualizado su destino a la interfaz V4. requirements.txt incluye las dependencias de visualización y validación. Las claves permanecen en Secrets; el corpus se prepara y verifica por hash antes de abrir la aplicación. streamlit_app.py conserva la consulta histórica como entrada independiente. Tras el push he comprobado en Safari que la URL pública carga V4, sus logos y la comparativa registrada, sin nuevas llamadas API. Conservo esas capturas públicas por separado de las locales.

Identifico las capturas locales y públicas en su manifiesto. La tabla muestra una ejecución real guardada y recargada sin API. El primer clip es un montaje de capturas, sin voz. Añado dos recorridos posteriores de navegación real en Safari: una consulta narrativa y la tabla con sus gráficos y fuentes. Los capturo con cadencia variable y reduzco pausas largas en el recorrido visual; no los utilizo para medir latencia.

Publico un prototipo académico de comparación documental. Mantengo pendientes mi revisión personal, la revisión semántica completa y una evaluación externa. La interfaz no ofrece una recomendación ni confirma una póliza individual. La disponibilidad de las API, la interpretación de modalidades y la variación de ediciones siguen siendo límites relevantes.

He documentado ediciones contractuales, procedencia de logos, bibliotecas e informes V4. Conservo los flujos Mermaid y mi declaración de asistencia de IA.

### Cierre técnico y lectura de las discrepancias

He revisado de forma asistida la discrepancia de Línea Directa frente al condicionado. La página PDF 4 de sus complementarias exige contratación expresa; las páginas 6 y 7 delimitan distancias y prestaciones. Por eso, bajo la prioridad de estados definida en V4, la asistencia a personas y el hotel se interpretan como opcionales, conservando además sus condiciones de ejecución. En MAPFRE, la página 28 también describe una ampliación contratada para responsabilidad civil como ciclista. Documento esta adjudicación posterior por separado: no cambio el gold congelado ni mejoro retrospectivamente las métricas de la reserva.

El contraste también muestra una limitación concreta: una respuesta puede mencionar los 10 km de las islas y citar solo el comienzo de la cláusula, situado en la página anterior. La cita literal valida el fragmento, pero no todos los detalles de la explicación. Mantengo este ejemplo para explicar por qué no equiparo una coincidencia de estado con fidelidad contractual.

Para cerrar la implementación he compartido el plazo y el presupuesto de llamadas entre extracción y reparación. Además, rechazo valores cuantitativos si no puedo acreditar cantidad, unidad y base en un mismo extracto. Este control es conservador: puede dejar sin comparar una cifra válida redactada de otra forma, pero evita tomar euros de una prestación o distancias de otro concepto como si fueran equivalentes.

Conservo los errores HTTP 429 del benchmark de Gemini como incidencias técnicas históricas. Mi fallback acotado permite cambiar de proveedor ante un fallo transitorio; no cambia de proveedor para buscar una conclusión favorable. El cierre técnico y las comprobaciones reproducibles están registrados en docs/entrega_final.json. No afirmo haber alcanzado el objetivo documental previo del 95 %, ni sustituyo una revisión humana independiente por pruebas automáticas.

En el cierre actual he ejecutado 315 pruebas sin API, con 97,53 % de cobertura de líneas en src/v4. He contrastado automáticamente 191 citas de los 180 registros de desarrollo y reserva contra las páginas del corpus, sin discrepancias literales; 46 registros son incidencias técnicas y no contienen una respuesta válida. Esta comprobación de citas no mide completitud ni interpretación semántica. Conservo el informe por caso en evaluation/v4/auditoria_citas_registradas.json.
