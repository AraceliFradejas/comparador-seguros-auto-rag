# Comparador documental de seguros de autos mediante RAG

Araceli Fradejas Muñoz

Trabajo Fin de Máster de Data Science con IA, BIG school

Memoria técnica, 5 de diciembre de 2026

## Resumen

En este proyecto desarrollo un comparador que responde preguntas sobre seguros de autos a partir de documentación pública. Combino preparación documental, recuperación de páginas y generación de respuestas con fuentes identificables. Cuando la información recuperada no permite responder, el sistema debe reconocerlo y abstenerse.

Parto de siete PDF, 311 páginas y 811 fragmentos en el entorno evaluado. Comparo BM25, embeddings y fusión por rangos, preparo cinco formatos de entrada e integro OpenAI y Gemini en una solución con notebook, consola y aplicación Streamlit. En el test reservado V1, fijado antes de ejecutar, registro 24 llamadas para veinte preguntas: recupero todas las páginas de referencia en 15 de las 16 respondibles y obtengo abstención en las cuatro no respondibles. Después desarrollo una corrección V2 de asistencia en viaje y alcanzo 80 pruebas de código; explico esa evolución y su comprobación pública en el Anexo E.

En la revisión asistida se cumplen los criterios de 17 de los veinte casos. Los tres restantes muestran una condición omitida, una ambigüedad de sujeto y una comparación incompleta por recuperación. Presento estos fallos junto con los aciertos porque una respuesta bien redactada y acompañada de citas puede seguir siendo incorrecta. Mantengo pendiente la revisión personal y el contraste exhaustivo de las afirmaciones accesorias; el prototipo no constituye asesoramiento contractual individual ni un servicio productivo.

Para que el trabajo pueda comprobarse, conservo preguntas, protocolos, respuestas originales, código y hashes. He utilizado asistencia de IA en programación, redacción y comprobaciones, y diferencio ese apoyo de la revisión que debo realizar personalmente. Todo el material de aseguradoras incorporado procede de fuentes públicas; los repositorios no contienen información interna de mi empresa ni materiales del campus.

<!-- pagebreak -->
## 1. Motivación y objetivo

Mi interés por este problema nace de más de 27 años en Línea Directa, desde la venta de pólizas hasta el liderazgo de proyectos estratégicos. A lo largo de esa trayectoria he visto la importancia de explicar una cobertura sin perder sus requisitos, exclusiones o límites. Con este trabajo quiero aplicar Data Science e IA a esa necesidad, apoyando cada respuesta en documentación comprobable.

En una consulta sobre asistencia, una frase como «desde el kilómetro cero» puede parecer suficiente a primera vista. Al revisar el condicionado necesito distinguir si se refiere al vehículo, a los ocupantes o a una prestación concreta. Esa es la clase de detalle que quiero conservar con el comparador: una explicación que permita entender la cobertura y saber qué falta por comprobar.

La pregunta que guía el proyecto es si puedo construir y evaluar un sistema que localice cláusulas públicas por producto, las explique y permita contrastar la respuesta con el original. El reto no termina al encontrar palabras coincidentes: también necesito conservar el alcance de la garantía. Una respuesta puede acertar una cantidad y, a la vez, atribuirla al sujeto equivocado.

Conecto este proyecto con mi previsión de matriculaciones de turismos en España para 2027. En aquel estudio analizo magnitudes agregadas y escenarios; aquí trabajo con evidencia textual. No convierto una matriculación en una póliza ni una condición general en prueba de contratación personal. Mantengo objetivos, unidades y validaciones distintos en ambos proyectos.

Aplico mis aprendizajes de dirección, Big Data, Business Intelligence e IA empresarial para traducir una necesidad en entregables comprobables. Utilizo CRISP-DM como organización del proceso: comprensión del problema, comprensión documental, preparación, modelado de recuperación y generación, evaluación y operación conceptual. No atribuyo a mi empresa aprobación o validación del TFM.

| Objetivo | Evidencia que conservo | Limitación |
| --- | --- | --- |
| Localizo documentación | Catálogo, URL, referencia y hash | No confirmo última versión de todo el mercado |
| Comparo recuperación | Mismos casos y páginas de referencia | Las preguntas de desarrollo son dirigidas |
| Genero con trazabilidad | Respuesta, evidencias y modelo registrados | Cita existente no demuestra fidelidad |
| Evalúo el prototipo | Desarrollo y test reservado separados | Mi revisión es asistida, sin evaluador externo |

## 2. Compañías, productos y alcance

Selecciono para el corpus técnico Mutua Todo Riesgo, Allianz Auto, Línea Directa generales y complementarias, MAPFRE ME000Q, Mi Coche Direct y Génesis Auto. Distingo grupo, entidad, marca, modalidad y versión. Direct pertenece al ámbito de AXA y no es Línea Directa; la documentación de Génesis no representa todos los productos Generali.

No presento esta selección como una clasificación ICEA primaria confirmada ni como seis pólizas equivalentes. Comparo lo que describen los documentos concretos e identifico cada producto en su tarjeta. El catálogo más amplio contiene diecisiete referencias y dieciséis PDF auditados localmente; el corpus técnico utiliza siete. No confundo inventariar archivos con revisar todas sus cláusulas.

Al comparar, preparo una respuesta independiente para cada producto y la apoyo en sus propias fuentes. Si falta evidencia, mantengo la abstención de esa tarjeta en lugar de completarla con otro condicionado. La contratación, los capitales y algunos límites pueden depender de condiciones particulares que no forman parte del corpus.

## 3. Fuentes y preparación documental

Compruebo SHA-256 del PDF antes de extraerlo y verifico su número de páginas. El hash identifica los bytes de una versión; no acredita por sí mismo vigencia contractual, integridad semántica o pertenencia a una póliza personal. Si una web cambia el documento, detengo la preparación antes de sustituirlo silenciosamente.

Extraigo con pdftotext y conservo el salto de página física. Normalizo espacios y uno palabras partidas por guion al final de línea. Mantengo página PDF y referencia de edición por separado de la numeración impresa: no aplico un desplazamiento universal, porque algunos PDF agrupan dos páginas impresas en una página física. Las columnas pueden alterar el orden de lectura, por lo que la extracción requiere revisión documental.

Conservo 311 páginas. Ocho contienen menos de diez tokens extraídos y no las indexo; no aplico OCR. Ese criterio no demuestra que esas páginas carezcan de contenido útil. La revisión visual completa de las 311 páginas permanece fuera de lo que afirmo haber realizado. Las referencias concretas de desarrollo y del test permiten acotar qué contrasto en cada evaluación.

| Formato de entrada | Uso en el proyecto | Limitación |
| --- | --- | --- |
| PDF | Cláusulas y localización por página | Contratación individual |
| HTML | Página corporativa de documentación | Cobertura por un texto comercial |
| JSON | Manifiesto estructurado de fuentes | Fuente contractual independiente |
| CSV | Representación tabular del catálogo | Nueva evidencia si repite JSON |
| Markdown | Mi guía metodológica | Condiciones de una aseguradora |

Normalizo 347 registros y unifico diecisiete representaciones duplicadas para conservar 330. Mantengo ambas procedencias de JSON y CSV y no fusiono silenciosamente ediciones diferentes. Distingo página contractual, página de documentación, metadatos y guía. Separo el índice PDF del multiformato: las evaluaciones de cláusulas que describo no convierten los metadatos en evidencia de cobertura.

Conservo originales, texto extraído, índices y claves fuera de Git. Publico metadatos, código, preguntas propias, respuestas generadas y localizadores. No necesito información interna de aseguradoras, pólizas reales ni datos personales de clientes para desarrollar o demostrar el sistema.

## 4. Fragmentación y trazabilidad

Divido cada página en ventanas de 220 palabras con solapamiento de 40; avanzo 180 palabras entre ventanas. Para una página de 400 palabras genero dos ventanas: 1–220 y 181–400. Si otra extracción produce más de 400 palabras, puede aparecer una tercera ventana desde la palabra 361. Ese salto explica por qué una pequeña diferencia de extracción puede cambiar el número de fragmentos.

Cada fragmento conserva document_id, chunk_id, página PDF, URL, referencia y hash del original. No cruzo páginas o documentos. El identificador facilita repetir una consulta y abrir su fuente, pero la ventana fija puede separar una prestación de su exclusión. En la mejora recupero la página de los fragmentos seleccionados para conservar más contexto, con un límite de 1.200 palabras por página y cinco evidencias por llamada.

Con la fragmentación preparo el corpus de recuperación. En la rama vectorial calculo también representaciones del texto; no ajusto los pesos de OpenAI o Gemini ni entreno un modelo fundacional con los condicionados.

## 5. Recuperación léxica con BM25

Implemento BM25 en Python. Convierto a minúsculas, retiro acentos y tokenizo secuencias alfanuméricas. En la referencia inicial no aplico stemming ni retiro palabras frecuentes. Cada término distinto de la consulta contribuye una vez: repetirlo en la pregunta no multiplica artificialmente su peso.

Calculo IDF(t) = ln(1 + (N − df(t) + 0,5) / (df(t) + 0,5)). N es el número de fragmentos y df(t), los que contienen el término. Un término raro puede aportar más que uno presente en casi todos los fragmentos. Para cada término sumo IDF(t) × tf × (k1 + 1) / (tf + k1 × (1 − b + b × longitud / longitud_media)).

Fijo k1 = 1,5 y b = 0,75. La frecuencia tf tiene rendimiento decreciente mediante la saturación; el ajuste por longitud evita favorecer sin control los fragmentos largos. No afirmo haber optimizado estos parámetros. Ordeno por puntuación descendente y desempato por identificador estable. Devuelvo los cinco primeros resultados con puntuación positiva.

La puntuación no es una probabilidad de verdad ni de cobertura. Por ejemplo, encontrar varias menciones a recambios no demuestra que una prestación de envío de piezas pague su importe o que sustituya a una reparación inmediata. Debo evaluar documento, página, prestación y condiciones.

Utilizo la documentación de BM25 de Apache Lucene como referencia conceptual y explico que mi código no ejecuta Lucene. Conservo fórmula, parámetros y pruebas en mi implementación y protocolo, de forma que puedo defender el cálculo sin atribuirlo a una biblioteca que no utilizo.

## 6. Embeddings y recuperación híbrida

Calculo embeddings locales multilingües con E5 small, exportación ONNX cuantizada y revisión fijada. Obtengo vectores de 384 dimensiones, prefijo query para preguntas y passage para fragmentos, normalización L2 y similitud coseno. Registro archivos del modelo y hashes. Utilizo Qdrant local para almacenar y consultar los vectores.

Limito a 512 tokens del modelo; tres fragmentos del corpus PDF se truncan, con máximo previo de 548. No equiparo las 220 palabras de fragmentación con 220 tokens del modelo. La truncación puede retirar información y forma parte de mis límites. No consumo tokens API al calcular estos embeddings locales.

Comparo veinte candidatos por método y fusiono rangos con RRF: para cada fragmento sumo 1 / (60 + rango) en las listas donde aparece, con rangos desde uno y pesos iguales. No sumo directamente puntuaciones BM25 y coseno de escalas diferentes. Mantengo separado el índice PDF de 811 fragmentos del índice multiformato de 837.

| Condición de desarrollo | BM25 | Vectorial | Híbrida RRF |
| --- | --- | --- | --- |
| Sin filtro, página entre cinco resultados | 13/14 | 11/14 | 13/14 |
| Con documento indicado | 14/14 | 12/14 | 14/14 |

En esta muestra dirigida obtengo menos aciertos con la búsqueda vectorial sola. La fusión RRF mantiene el número de aciertos y modifica los rangos, sin demostrar una superioridad general frente a BM25. Para valorar el orden calculo además el recíproco medio del primer rango relevante, asignando cero cuando no aparece entre los cinco resultados. Estas métricas evalúan localización: una página pertinente puede contener solo parte de la cláusula.

## 7. Recuperación y consulta por producto

Para comparar coberturas necesito saber primero de qué producto estoy hablando. Una misma marca puede ofrecer modalidades distintas, y dos documentos del mismo grupo no tienen por qué describir la misma garantía. Por eso acoto la consulta antes de generar la respuesta: identifico los productos disponibles mediante alias y preparo una búsqueda independiente para cada uno. Si la pregunta no menciona una compañía reconocida, consulto los seis productos del corpus.

![Arquitectura de consulta por producto en la versión base V1. Represento el proceso implementado; no es una captura de ejecución.](figures/arquitectura_actual_rag.png)

Esta separación responde a una necesidad práctica de la comparación: quiero poder señalar qué dice cada condicionado y de dónde sale la explicación. Si juntara todos los documentos en una respuesta única, sería más difícil detectar una condición atribuida a la compañía equivocada. Las tarjetas independientes permiten revisar cada producto, incluida su abstención, sin completar una carencia con el texto de otro.

Una vez fijado el producto, retiro de la consulta léxica su nombre de marca y algunas palabras funcionales. El nombre ya ha cumplido su función al delimitar el corpus; mantenerlo en la búsqueda puede favorecer una portada frente a la cláusula que necesito. Conservo, en cambio, cifras, negaciones y la prestación solicitada en la pregunta enviada al generador. No introduzco las páginas de referencia ni sus respuestas para guiar la recuperación durante la ejecución.

En la versión base V1 evito repetir páginas y amplío los fragmentos seleccionados al texto de su página, hasta cinco evidencias por llamada y 1.200 palabras por página. Recuperar la página completa ayuda a conservar condiciones cercanas a una prestación, aunque sigue siendo un contexto limitado. Para Línea Directa puedo equilibrar generales y complementarias porque ambas forman parte del producto documentado.

La pregunta de asistencia mostró dónde fallaba ese criterio: algunas páginas recuperadas describían el vehículo, pero dejaban fuera el ámbito de las personas o la continuación de una cláusula. Para las preguntas de kilometraje, V2 amplía las búsquedas y reúne hasta doce páginas relacionadas, con continuaciones y remisiones explícitas a artículos. Explico el procedimiento y sus comprobaciones en el Anexo E. Mantengo la ruta anterior para las demás preguntas; esta corrección concreta no demuestra una mejora general de todo el sistema.

También ajusto el enunciado de generación a cada producto. Durante el diagnóstico observé abstenciones porque el modelo no veía la otra compañía de una comparación, aunque su tarea era explicar solo la que tenía asignada. Aclarar el ámbito elimina esa ambigüedad de instrucciones. Aun así, puedo seleccionar correctamente MAPFRE y recuperar una garantía distinta, como ocurrió en T11: la identificación del producto y la pertinencia de la cláusula son comprobaciones diferentes.

## 8. Modelos generativos y diseño de la aplicación

En un seguro no basta con responder que existe asistencia en viaje. Necesito explicar a quién alcanza, desde qué distancia y bajo qué requisitos. Ese es el criterio con el que diseño la generación: el modelo debe convertir las evidencias recuperadas en una explicación comprensible sin perder las condiciones que cambian su significado.

### Por qué combino recuperación documental y generación

Utilizo un enfoque RAG porque necesito que la respuesta se apoye en una edición identificada del condicionado. No me sirve que un modelo recuerde una cobertura habitual de una marca: puede corresponder a otro producto o a una versión diferente. Primero busco en el corpus y después envío al generador la pregunta acotada y las páginas seleccionadas. Así puedo abrir el documento y comprobar el pasaje que sostiene cada afirmación.

La recuperación y la generación resuelven problemas distintos. BM25 localiza coincidencias relevantes; el LLM redacta una explicación a partir de ese contexto. Cuando una cláusula no llega al generador, cambiar de modelo no recupera por sí solo la información que falta. Tampoco una buena selección de páginas asegura una lectura correcta: en el caso de MAPFRE recuperé la regla territorial y aun así obtuve una excepción sin respaldo. Esta distinción orienta el diagnóstico de los fallos.

En la interfaz principal mantengo BM25 local porque ofrece una ruta sencilla de reproducir y los resultados de desarrollo no mostraron una ventaja suficiente de la búsqueda vectorial sola. La rama de E5 y Qdrant me permite estudiar otra forma de recuperar, pero no la incorporo al recorrido sencillo como si su mayor complejidad demostrara una mejora. Durante una consulta no busco nuevas páginas en Internet: trabajo con el corpus versionado para poder identificar qué documentación recibió el modelo.

No entreno un LLM con los condicionados. Preparo un corpus de recuperación y utilizo las APIs para generar a partir de sus evidencias. Esta elección me permite estudiar trazabilidad y fidelidad con los documentos disponibles, sin presentar un entrenamiento o fine-tuning que no he realizado.

### Qué función cumplen Luna, Sol y Gemini

Configuro OpenAI Luna como punto de partida para el borrador. Lo utilizo para una tarea delimitada: responder con el contexto suministrado y devolver una estructura que pueda comprobar. En el piloto comparé ocho casos por perfil; ese experimento me ayuda a observar tiempo, consumo y matices de respuesta, pero no demuestra que un modelo sea siempre superior ni justifica trasladar sus resultados al recorrido completo.

En V1 podía elegir Sol de forma explícita. Después del diagnóstico de asistencia incorporo una segunda lectura con `gpt-6.2-sol` en la ruta V2 de kilometraje: si el borrador de Luna supera las comprobaciones locales y no se abstiene, envío las mismas evidencias a Sol para revisar la respuesta. Busco una oportunidad adicional de detectar una condición omitida o un alcance mal atribuido antes de mostrar el resultado. Mantengo esta revisión acotada a esa ruta, porque aumenta las llamadas y el tiempo de espera.

El caso de Mutua explica por qué no considero suficiente añadir otro modelo. Antes de corregir las columnas llegué a obtener respuestas aceptadas por el validador y revisadas por Sol que todavía interpretaban mal el alcance del hotel. La extracción había mezclado el orden de lectura de la página. Tuve que corregir la preparación documental y volver a contrastar el pasaje. La revisión de Sol utiliza la misma evidencia y pertenece a la misma familia de modelos; no sustituye una evaluación independiente ni la lectura del original.

Gemini cumple otra función: lo configuro como alternativa técnica cuando el proveedor principal no puede completar una llamada por timeout, conexión, HTTP 429 o 5xx. Ese cambio permite intentar la misma tarea con las mismas evidencias ante un problema de disponibilidad. No lo activo para buscar una respuesta más favorable cuando Luna se abstiene, ni para ocultar credenciales erróneas o una salida inválida. Una falta de evidencia requiere revisar la recuperación; un fallo de conexión requiere gestionar la llamada. Mantengo separados ambos casos.

Registro el proveedor y el nombre de modelo realmente devueltos por la API, junto con tiempo, tokens e intentos. De ese modo puedo comprobar qué ocurrió en una ejecución concreta sin deducirlo solo de la configuración. He realizado llamadas a ambos proveedores y comprobado el cambio por HTTP 503 mediante simulación; no he provocado una caída real de OpenAI en la publicación para forzar Gemini.

### Por qué estructuro la respuesta y compruebo las citas

Solicito un JSON con abstención, motivo y afirmaciones porque la aplicación necesita distinguir una respuesta documentada, una falta de evidencia y una incidencia técnica. Un texto libre podría sonar correcto y, al mismo tiempo, dejar ambiguo qué frases tienen fuente. En la estructura, cada afirmación debe citar identificadores existentes; una abstención exige motivo y una lista de afirmaciones vacía. Si no dispongo de evidencias, produzco la abstención localmente y evito una llamada que no podría añadir respaldo documental.

La validación de V1 comprueba esa estructura y la correspondencia de las referencias. Es un control necesario para presentar la respuesta, pero no verifica por sí solo su significado. Un importe puede aparecer en una página y pertenecer a otra prestación. Por eso no interpreto un JSON válido como una respuesta contractual correcta.

En V2 añado anclas literales y comprobaciones de distancias para las preguntas de kilometraje. Pido que el modelo acompañe las afirmaciones con pasajes que realmente figuren en las evidencias y verifico esas coincidencias localmente. Permito una reparación de contenido tras un rechazo del borrador y otra tras un rechazo de su revisión; conservo los intentos para no ocultar el error inicial. Esta reparación es distinta del cambio técnico de proveedor. El Anexo E detalla las reglas y los límites: que las palabras estén presentes sigue sin demostrar que la interpretación sea correcta.

### Por qué elijo Streamlit y cómo organizo la interacción

Elijo Streamlit porque puedo conectar el código Python del proyecto con una interfaz que permite comprobar el funcionamiento sin empezar por los detalles de instalación o del experimento. Ya tengo separadas las funciones de recuperación y generación; la aplicación las llama y presenta sus resultados, en lugar de implementar otro método de búsqueda para la demostración. La elección responde a esa continuidad entre análisis, código y uso; no he realizado una comparativa experimental entre frameworks de interfaz.

Desde mi experiencia en seguros, la utilidad de la pantalla depende de que se entienda qué recoge cada compañía y dónde comprobarlo. Por eso reduzco la entrada a una caja de pregunta y presento tarjetas por producto con sus fuentes desplegables. Identifico producto y modalidad para que la comparación no parezca una clasificación de aseguradoras ni mezcle coberturas que pertenecen a documentos distintos. Reservo los ejemplos registrados y el análisis detallado para el notebook y `demo_detallada.py`.

Utilizo un formulario y genero únicamente al pulsar «Consulto las compañías». Es una decisión relevante porque cada nueva consulta consume API: editar la pregunta o abrir una fuente no debería generar respuestas nuevas. Conservo el resultado en el estado de sesión de Streamlit hasta el siguiente envío. Así puedo leerlo y contrastarlo sin que cambie mientras reviso una tarjeta.

Las búsquedas y respuestas se preparan por producto con un máximo de dos productos concurrentes. Ese límite mantiene acotado el número de procesos de consulta simultáneos, aunque una comparación de seis productos puede tardar y la revisión V2 añade trabajo. No presento esa configuración como una optimización de latencia demostrada; es el límite operativo que he fijado y que puedo explicar.

![Arquitectura de la versión base V1: formulario, recuperación local y generación con alternativa técnica. La ampliación de kilometraje se representa en el Anexo E.](figures/arquitectura_proveedores.png)

### Publicación y acceso a la demostración

Publico la aplicación en Streamlit Community Cloud para que pueda abrirse mediante una URL, conservando el repositorio y el archivo de arranque identificados. Esto permite examinar la demostración sin preparar un entorno local. El notebook mantiene otra función: mostrar los pasos, los cálculos y los registros que explican cómo llego al resultado.

En el arranque de V1 descifro un paquete Fernet y verifico el ZIP y los dos JSONL base antes de abrir la interfaz. V2 añade la lectura por columnas con su propio hash. Utilizo Secrets para la clave del corpus y las credenciales de los proveedores; el repositorio conserva el transporte cifrado, no las claves ni los PDF completos. La búsqueda se ejecuta en el servidor sobre el corpus preparado y envío al modelo solo la pregunta y las evidencias seleccionadas.

Las secciones de demostración conservan capturas locales y remotas con su procedencia. Compruebo respuesta, fuente, abstención y acceso sin sesión el 5 de diciembre de 2026; después documento por separado la regresión pública de asistencia de V2. Estas comprobaciones muestran que la aplicación funciona en esos recorridos. La fidelidad de las respuestas requiere el contraste y la evaluación que desarrollo en las secciones siguientes.

[Abro la demostración pública](https://comparador-seguros-auto-araceli.streamlit.app)

## 9. Diseño de la evaluación

En desarrollo conozco las cláusulas y reutilizo preguntas para estudiar fallos. Conservo una primera evaluación completa de veinte consultas: respondo 14 de 17 respondibles, me abstengo en las tres no respondibles y recupero todas las páginas de referencia en 13 de 17. No convierto veinte JSON válidos en veinte respuestas correctas.

Después comparo dos versiones con cuarenta llamadas nuevas sobre las mismas preguntas conocidas. La recuperación de todas las páginas pasa de 13/17 a 16/17 y las respuestas a preguntas respondibles de 14/17 a 17/17. Mantengo el fallo de prestación y las omisiones detectadas. El contexto mayor aumenta tokens. Estas métricas pertenecen a esas versiones históricas y no pasan automáticamente a la interfaz posterior.

Antes de la prueba final reservo catorce páginas distintas de las referencias E01–E20. Fijo veinte preguntas y sus criterios: ocho documentales, cuatro comparaciones, cuatro sobre exclusiones o requisitos y cuatro de abstención, incluida una instrucción adversaria. Congelo casos, protocolo y código en d9fc574 antes de ejecutar.

El sistema busca en el corpus completo. No le proporciono las páginas de referencia ni restrinjo la búsqueda a la reserva. Ejecuto las mismas funciones que Streamlit y registro commit y hashes de módulos, corpus y casos, configuración pública, proveedor, modelo, uso, tiempo, intentos, preguntas acotadas y resultados.

Mi separación es por páginas de referencia nuevas; no constituye una partición externa de aseguradoras o productos. La preparación y revisión son asistidas, sin evaluador externo o ciego. No utilizo las respuestas del test para retocar el sistema y seguir presentando esa misma ejecución como prueba final. Si quisiera corregir esos fallos, reclasificaría este conjunto y necesitaría una nueva reserva.

## 10. Resultados del test reservado V1

| Comprobación | Numerador y denominador | Resultado |
| --- | --- | --- |
| Recupero todas las páginas de referencia | 15 preguntas con todas / 16 respondibles | 93,75 % |
| Respondo en todos los productos requeridos | 15 completas en ese sentido / 16 respondibles | 93,75 % |
| Me abstengo cuando procede | 4 abstenciones / 4 no respondibles | 100 % observado |
| Cumplo criterios en revisión asistida | 17 casos / 20 casos | 85 % observado |
| Cumplo criterios en respondibles | 13 casos / 16 respondibles | 81,25 % observado |
| Errores técnicos o de estructura | 0 errores / 24 llamadas | 0 observados |

No mezclo denominadores. Las cuatro comparaciones requieren dos tarjetas: ejecuto 24 llamadas para veinte preguntas. Para considerar respondida una comparación deben responder todos sus productos; una tarjeta válida no completa la otra. Las cuatro abstenciones esperadas pertenecen a preguntas sin información individual, no al fallo de búsqueda de una respondible.

Registro 106.355 tokens de entrada y 3.195 de salida en esta ejecución, todas las llamadas mediante gpt-6-luna y sin activación de fallback. No convierto ese consumo con tarifas históricas como si fueran precios actuales. En el piloto anterior comparé ocho casos por perfil; ese experimento no demuestra superioridad general de ningún modelo.

## 11. Análisis de los errores

En T02 recupero la página correcta de Allianz y describo 30 días por robo total, más de 24 horas de inmovilización, España, disponibilidad y devolución. Falta declarar que la cobertura es opcional/ampliable. El esquema y las citas pasan, pero la respuesta no cumple toda la rúbrica. Mi revisión distingue utilidad parcial de cumplimiento íntegro.

En T08 mantengo los umbrales de 300 y 7.000 euros de Génesis. Sin embargo, la frase sobre el Consorcio puede atribuirle el adelanto que el texto describe como prestación del asegurador bajo determinados requisitos. Acertar números no basta si cambio quién presta o a quién se exige una condición. No doy esa respuesta por plenamente fiel.

En T11 la tarjeta de Mutua responde, pero la búsqueda MAPFRE no incluye su página 29 de responsabilidad civil suplementaria. Recupero páginas de daños propios y MAPFRE se abstiene. Esa abstención evita una comparación inventada, pero revela un fallo de recuperación y no resuelve la pregunta. No la sumo a las cuatro abstenciones correctas de las no respondibles.

La revisión asistida de criterios no certifica todas las afirmaciones accesorias. Mantengo pendiente mi revisión personal y el contraste exhaustivo de cada frase y cada cita. No empleo un LLM como juez único para anunciar exactitud contractual. Antes de decisiones reales debo revisar fuente, versión, modalidad y particulares.

## 12. Reproducción y portabilidad

En V1 ejecuté 53 pruebas de código en Python 3.12.16 con Streamlit 1.67.0. Añado siete pruebas del transporte y cifrado del corpus a mis 46 comprobaciones anteriores. Incluyo filtros, normalización, fragmentación, metadatos, selección de productos, validación de JSON y citas, abstención y fallos simulados. Las pruebas no consumen cuota API y no sustituyen las llamadas reales ni la revisión semántica.

En una copia aislada reconstruyo el corpus: seis PDF se redescargan y coinciden con sus hashes. El enlace corporativo de MAPFRE devuelve HTTP 403; verifico la copia pública histórica conservada, sin afirmar una descarga nueva. Con Poppler 26.10.0 obtengo los mismos hashes de páginas y fragmentos del test y ejecuto las trece celdas del notebook sin API ni reconstrucción vectorial.

En Colab utilizo Python 3.13.18 y Poppler 24.02.0. Reinicio el kernel al detectar bibliotecas cargadas con versiones diferentes. Cargo únicamente el PDF público histórico de MAPFRE y verifico su hash. Las trece celdas completan el recorrido, pero la extracción genera 812 fragmentos: la página PDF 53 de MAPFRE pasa de dos a tres ventanas frente a las 400 palabras y dos ventanas locales.

No afirmo identidad de corpus entre plataformas. Mi notebook compara sus hashes con los del test y muestra False en Colab. Las búsquedas allí son demostraciones de esa extracción; los resultados del test se leen como registros de su corpus original. No modifico las métricas ni las fuentes de referencia para forzar coincidencia. Esta comprobación enseña por qué debo fijar también el extractor, no solo el modelo.

Mantengo pendiente reinstalar y reconstruir la rama vectorial con todas sus dependencias. Para la ruta BM25 publicada compruebo los módulos, el recorrido de la interfaz y las llamadas a proveedores mediante sus registros. Así puedo distinguir un fallo de ejecución de un problema en la respuesta; el contraste semántico sigue requiriendo revisar la evidencia documental.

## 13. Demostración de respuesta con fuentes

He abierto la aplicación Streamlit y realizado una consulta nueva sobre recarga in situ de Allianz. La respuesta mantiene condiciones de seguridad y medios disponibles en un radio de 30 km. Abro su fuente E1 en la página PDF 10; no invento una referencia editorial cuando no la he localizado.

![Capturo mi respuesta real y el enlace a la página PDF 10. Esta consulta conocida de desarrollo es una demostración nueva, no forma parte del test reservado.](evidencias/cierre_2026_12_05/streamlit_respuesta_fuentes.png)

Mi interfaz sencilla presenta una caja para preguntar y tarjetas por producto. Mantengo notebook y evaluación detallada como documentación técnica, sin mostrar comandos de preparación de mi defensa en la experiencia principal. No publico las claves ni introduzco pólizas reales en estas demostraciones.

<!-- pagebreak -->
## 14. Demostración de abstención

Pregunto por el precio final exacto de mi seguro anual en Allianz. El sistema se abstiene porque las condiciones generales no contienen una prima individual y carezco de una cotización personal. No utilizo la respuesta para afirmar que ninguna tarifa exista ni para adivinar un precio.

![Capturo mi abstención real ante una prima individual desconocida. La imagen no acredita exactitud en todas las consultas futuras.](evidencias/cierre_2026_12_05/streamlit_abstencion.png)

Conservo los PNG originales sin retocar sus píxeles y un manifiesto con sus hashes y preguntas. Las capturas documentan ejecuciones concretas; las respuestas generativas pueden variar en futuras llamadas. Las métricas se sustentan en sus registros JSON, no en seleccionar una captura favorable.

<!-- pagebreak -->
### Comprobación de la URL pública

El 5 de diciembre de 2026 publico la aplicación en Streamlit Community Cloud desde main, con el arranque comprobado en 73f97df. Compruebo Python 3.12.16 y Streamlit 1.67.0 en los registros. La plataforma sustituye pyarrow 26.0.1 por 24.0.0 durante su preparación; no atribuyo a mi equipo local la instalación exacta del servidor.

![Capturo mi respuesta remota y la fuente E1 en la página PDF 10 de Allianz. Accedo desde navegación privada, sin autenticarme en Streamlit. Conservo la imagen original y su hash.](evidencias/despliegue_2026_12_05/streamlit_cloud_visitante_fuente.png)

![Capturo mi abstención remota ante una prima anual individual desconocida. La barra del navegador identifica mi URL pública; no muestro ninguna clave en la imagen.](evidencias/despliegue_2026_12_05/streamlit_cloud_abstencion_detalle.png)

Distingo esta comprobación funcional del test reservado. No he provocado una caída real de OpenAI en Cloud para forzar Gemini. No atribuyo a estas capturas una medición exhaustiva de exactitud, latencia o coste. Conservo la clave del corpus y el ZIP en claro fuera de GitHub, y el transporte cifrado en deployment. No incluyo material docente ni datos privados de una aseguradora.

## 15. Ejecución en Google Colab

En Google Colab completo las trece celdas del notebook de la versión base, con búsquedas reales y lectura de evaluaciones previamente registradas. Para esta comprobación mantengo desactivadas las llamadas API y la reconstrucción de embeddings. Las dos capturas siguientes documentan el final del recorrido y la diferencia del corpus extraído; no representan una repetición del test de pago ni una ejecución posterior de la ampliación V2.

![Colab, captura 1: consulto la evaluación registrada de V1 al terminar las trece celdas del notebook.](evidencias/cierre_2026_12_05/colab_evaluacion_registrada.png)

<!-- detalle-colab: evaluacion -->

### Control del corpus extraído

En el control de portabilidad obtengo 812 fragmentos con Poppler 24.02.0, frente a los 811 del entorno del test. Conservo esa diferencia y el resultado de la comprobación de hashes para delimitar qué he reproducido en Colab.

![Colab, captura 2: ejecuto el control del corpus y muestro la diferencia de extracción respecto al entorno evaluado.](evidencias/cierre_2026_12_05/colab_portabilidad_corpus.png)

<!-- detalle-colab: corpus -->

## 16. Conclusiones y líneas de mejora

El prototipo permite consultar documentación pública por producto y seguir cada respuesta hasta sus fuentes. La evaluación reservada muestra, además, errores que una demostración favorable o un JSON válido no detectarían. El principal aprendizaje del proyecto es que la evidencia debe conservar la relación entre prestación, sujeto, condiciones y versión.

No garantizo que todas las respuestas sean correctas, que los productos sean equivalentes, que haya revisado todas las cláusulas o que el catálogo incluya la edición más reciente de cada aseguradora. Las condiciones particulares y una revisión profesional siguen siendo necesarias para decisiones individuales. Mi trayectoria aporta contexto de negocio, no información interna ni validación empresarial.

Si continúo después de esta versión, priorizaré segmentación por cláusulas y relaciones entre garantía, exclusión y particulares; selección de evidencia por prestación; y una revisión externa de nuevos casos. Evaluaría cada cambio con desarrollo y fijaría una nueva reserva antes de medir su resultado final. No atribuyo a mejoras futuras resultados todavía no observados.

Con esta memoria reúno el método, los resultados y las evidencias del trabajo realizado con asistencia de IA documentada. La revisión personal y la preparación audiovisual siguen pendientes y se gestionan fuera del repositorio.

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

Implemento mi lógica de normalización, BM25, fusión RRF, enrutamiento y evaluación en Python. Utilizo Poppler, FastEmbed, ONNX Runtime, Tokenizers, Hugging Face Hub, NumPy y Qdrant en la rama vectorial; Streamlit en la interfaz; pandas y Matplotlib en el notebook, y python-docx y Pillow para componer esta memoria. Conservo versiones de ejecución en requirements y los registros correspondientes. Reutilizo y adapto mi generador documental del primer TFM para mantener el mismo estilo; identifico esa procedencia en su código.

Utilizo APIs de OpenAI y Gemini sin publicar claves. No he integrado Claude, entrenado un LLM con los condicionados ni aplicado fine-tuning. He preparado y contrastado el trabajo con apoyo de IA; mantengo la autoría académica y la responsabilidad de revisar personalmente los resultados como Araceli Fradejas Muñoz. No declaro haber realizado una revisión personal que todavía está pendiente.

## Anexo D. Diagnóstico de asistencia en viaje en seis productos

Para el diagnóstico inicial ejecuto en la URL pública la pregunta: ¿Desde qué kilómetro tengo cobertura de asistencia en viaje? Distingue la asistencia al vehículo y a las personas e indica los requisitos o límites que figuren en el condicionado.

Obtengo respuestas en cuatro productos y abstenciones en dos. No interpreto ese recuento como exactitud: encuentro omisiones y un error de MAPFRE pese a que se cita una página pertinente. Capturo la ejecución sin corregir sus respuestas y después contrasto trece páginas originales de los seis productos. Mi revisión es asistida, no externa ni ciega. No convierto esta pregunta posterior a la publicación en un nuevo test reservado ni recalculo sus métricas.

Para preservar legibilidad inserto detalles de las cláusulas y conservo también las trece páginas completas renderizadas a 120 dpi, junto con coordenadas de los recortes, URL, referencia editorial y SHA-256. Mis detalles documentales son parte de la revisión posterior; no los presento como citas recuperadas por el sistema cuando se abstiene. No reescribo ni añado resaltados al texto contractual. En MAPFRE utilizo la copia pública histórica verificada ya documentada ante HTTP 403; no afirmo una descarga nueva.

### D1. Mutua Madrileña · Todo Riesgo

Obtengo kilómetro cero para el vehículo, pero no el umbral personal por incidencia del vehículo.

Compruebo kilómetro cero para el coche en el resumen de la página PDF 5. En la página PDF 18 localizo más de 25 km del domicilio, o 10 km en islas, para los servicios a ocupantes por robo, avería o accidente que allí se delimitan. No extiendo esa condición a cualquier asistencia médica o a toda garantía personal.

Mi recuperación incluye las páginas 5 y 21, pero no la 18. El resumen no sustituye el desarrollo de cada prestación.

![Conservo mi resultado real de Mutua Madrileña · Todo Riesgo, incluidas sus limitaciones. No recreo ni corrijo la respuesta mostrada.](evidencias/asistencia_km_2026_12_05/01_mutua_streamlit.png)

[Consulto el condicionado público de Mutua Madrileña · Todo Riesgo; referencia 2605TRI / MG4_007_2605](https://www.mutua.es/digital/webcontent/14591605094582605TRI%2BCCGG%2BCoche%2BTODO%2BRIESGO.pdf)

![Detalle del condicionado público de Mutua Madrileña · Todo Riesgo, página PDF 5. Conservo la página completa y su procedencia en el manifiesto.](evidencias/asistencia_km_2026_12_05/condicionados/mutua_todo_riesgo_p05_detalle.png)

![Detalle del condicionado público de Mutua Madrileña · Todo Riesgo, página PDF 18. Conservo la página completa y su procedencia en el manifiesto.](evidencias/asistencia_km_2026_12_05/condicionados/mutua_todo_riesgo_p18_detalle.png)

### D2. MAPFRE · ME000Q

Mi respuesta atribuye kilómetro cero al apartado B del artículo 55; esa atribución no coincide con la fuente.

En el artículo 51 de la página PDF 49, impresa 47, compruebo que los artículos 53 y 54 parten del domicilio habitual, kilómetro cero. El artículo 55 se devenga fuera de la población del domicilio habitual y a partir de 15 km. No existe en esa cláusula una excepción que sitúe su apartado B en kilómetro cero.

Recupero la página 49 y aun así genero una excepción incorrecta. Distingo las definiciones de asegurado de la página 48 de las reglas territoriales de la 49: citar una página existente no certifica que respalde la frase.

![Conservo mi resultado real de MAPFRE · ME000Q, incluidas sus limitaciones. No recreo ni corrijo la respuesta mostrada.](evidencias/asistencia_km_2026_12_05/02_mapfre_streamlit.png)

[Consulto el condicionado público de MAPFRE · ME000Q; referencia ME000Q / Febrero2026 / CG AUTOS1500-05-AUT-NSE ED.02-26 / S200100](https://o66inw9e2k.execute-api.eu-west-1.amazonaws.com/stage-mapfrees-docprecon/docpreconcomercialesdocument?documentId=0900ab44c391e066)

![Detalle del condicionado público de MAPFRE · ME000Q, página PDF 49. Conservo la página completa y su procedencia en el manifiesto.](evidencias/asistencia_km_2026_12_05/condicionados/mapfre_corporativo_0900ab44c391e066_p49_detalle.png)

### D3. Allianz · Auto

Me abstengo porque las cinco páginas recuperadas no contienen los umbrales solicitados.

En la página PDF 9 compruebo asistencia al vehículo desde km 0 ante avería o accidente. En la página 21 localizo para personas la causa producida más allá de 25 km, o 15 km en las Islas, del domicilio habitual en España; la asistencia sanitaria únicamente se aplica en el extranjero. La asistencia en carretera figura como ampliable u opcional.

Mi búsqueda devuelve las páginas 20, 15, 4, 5 y 12, no la 9 ni la 21. La cláusula existe en el corpus: la abstención no equivale a ausencia de cobertura.

![Conservo mi resultado real de Allianz · Auto, incluidas sus limitaciones. No recreo ni corrijo la respuesta mostrada.](evidencias/asistencia_km_2026_12_05/03_allianz_streamlit_abstencion.png)

[Consulto el condicionado público de Allianz · Auto; referencia No localizada](https://www.allianz.es/content/dam/onemarketing/iberolatam/allianz-es/legal/pdf/productos/seguros-auto/az_auto_condicionado.pdf)

![Detalle del condicionado público de Allianz · Auto, página PDF 9. Conservo la página completa y su procedencia en el manifiesto.](evidencias/asistencia_km_2026_12_05/condicionados/allianz_auto_p09_detalle.png)

![Detalle del condicionado público de Allianz · Auto, página PDF 21. Conservo la página completa y su procedencia en el manifiesto.](evidencias/asistencia_km_2026_12_05/condicionados/allianz_auto_p21_detalle.png)

### D4. Direct (AXA) · Mi Coche

Describo kilómetro cero y distingo Estándar y Completa, pero omito distancias específicas de servicios a ocupantes.

En las páginas PDF 26 y 30 compruebo el inicio desde el domicilio habitual, kilómetro cero, para las modalidades Estándar y Completa en España y Andorra. En las páginas 28 y 32, para traslado de ocupantes por robo, localizo el requisito de más de 15 km del domicilio. En Completa, la opción de hotel allí descrita requiere más de 100 km. No convierto el límite general en ausencia de requisitos para todas las prestaciones personales.

Recupero 30, 26, 27, 34 y 6; no recupero 28 ni 32. Mi frase de que no hay otro kilometraje en la documentación aportada describe contexto incompleto, no el contrato completo.

![Conservo mi resultado real de Direct (AXA) · Mi Coche, incluidas sus limitaciones. No recreo ni corrijo la respuesta mostrada.](evidencias/asistencia_km_2026_12_05/04_direct_streamlit.png)

![Conservo mi resultado real de Direct (AXA) · Mi Coche, incluidas sus limitaciones. No recreo ni corrijo la respuesta mostrada.](evidencias/asistencia_km_2026_12_05/04_direct_streamlit_fuentes.png)

[Consulto el condicionado público de Direct (AXA) · Mi Coche; referencia V02/Marzo/2021](https://www.directseguros.es/documents/38536/10956248/condiciones_generales_seguro_mi-coche-direct.pdf/5c399ffc-7cd8-9dac-3398-08592270c65f?t=1656314481878)

![Detalle del condicionado público de Direct (AXA) · Mi Coche, página PDF 26. Conservo la página completa y su procedencia en el manifiesto.](evidencias/asistencia_km_2026_12_05/condicionados/axa_direct_mi_coche_p26_detalle.png)

![Detalle del condicionado público de Direct (AXA) · Mi Coche, página PDF 28. Conservo la página completa y su procedencia en el manifiesto.](evidencias/asistencia_km_2026_12_05/condicionados/axa_direct_mi_coche_p28_detalle.png)

![Detalle del condicionado público de Direct (AXA) · Mi Coche, página PDF 30. Conservo la página completa y su procedencia en el manifiesto.](evidencias/asistencia_km_2026_12_05/condicionados/axa_direct_mi_coche_p30_detalle.png)

![Detalle del condicionado público de Direct (AXA) · Mi Coche, página PDF 32. Conservo la página completa y su procedencia en el manifiesto.](evidencias/asistencia_km_2026_12_05/condicionados/axa_direct_mi_coche_p32_detalle.png)

### D5. Génesis (Generali) · Auto

Me abstengo al no recuperar el contenido del artículo 9.

En la página PDF 21 compruebo desde km 0 para vehículos en España, Europa y países ribereños del Mediterráneo. Para personas se indica todo el mundo desde km 0, con gastos médicos únicamente en el extranjero. Mantengo las definiciones de asegurado y las prestaciones enumeradas, sin confirmar contratación individual.

Recupero 4, 5, 16, 20 y 17; la página 21 existe, pero no llega al generador.

![Conservo mi resultado real de Génesis (Generali) · Auto, incluidas sus limitaciones. No recreo ni corrijo la respuesta mostrada.](evidencias/asistencia_km_2026_12_05/05_genesis_y_linea_directa_streamlit.png)

[Consulto el condicionado público de Génesis (Generali) · Auto; referencia GEYX0126/GEN / GEN52061 01/2026](https://www.genesis.es/media/9601/download)

![Detalle del condicionado público de Génesis (Generali) · Auto, página PDF 21. Conservo la página completa y su procedencia en el manifiesto.](evidencias/asistencia_km_2026_12_05/condicionados/generali_genesis_auto_enero2026_p21_detalle.png)

### D6. Línea Directa · Generales y complementarias

Respondo desde km 0 para el vehículo y reconozco que no puedo determinar el umbral para personas con las páginas recuperadas.

Compruebo km 0 para el vehículo en la página PDF 4, impresa 6, salvo reglas expresas de prestaciones concretas. En las páginas PDF 6 y 7, impresas 8 y 9, la asistencia a personas comienza a una distancia de 25 km del domicilio habitual del tomador residente en la Península, y de 10 km si reside en Baleares o Canarias. Conservo la advertencia de contratación expresa de coberturas opcionales.

Recupero la página 4 de complementarias y su índice, pero no las páginas 6 y 7. El alcance por producto no garantiza recuperar todas las condiciones relacionadas.

![Conservo mi resultado real de Línea Directa · Generales y complementarias, incluidas sus limitaciones. No recreo ni corrijo la respuesta mostrada.](evidencias/asistencia_km_2026_12_05/05_genesis_y_linea_directa_streamlit.png)

[Consulto el condicionado público de Línea Directa · Generales y complementarias; referencia 012 / Marzo2025](https://www.lineadirecta.com/documents/d/guest/coberturas-complementarias-coche-es)

![Detalle del condicionado público de Línea Directa · Generales y complementarias, página PDF 4. Conservo la página completa y su procedencia en el manifiesto.](evidencias/asistencia_km_2026_12_05/condicionados/linea_directa_complementarias_p04_detalle.png)

![Detalle del condicionado público de Línea Directa · Generales y complementarias, página PDF 6. Conservo la página completa y su procedencia en el manifiesto.](evidencias/asistencia_km_2026_12_05/condicionados/linea_directa_complementarias_p06_detalle.png)

![Detalle del condicionado público de Línea Directa · Generales y complementarias, página PDF 7. Conservo la página completa y su procedencia en el manifiesto.](evidencias/asistencia_km_2026_12_05/condicionados/linea_directa_complementarias_p07_detalle.png)

### Conclusión del diagnóstico

Mi recuperación por producto evita mezclar compañías, pero seleccionar cinco páginas puede dejar fuera reglas de personas o excepciones de una prestación. En MAPFRE recupero la regla y aun así genero una excepción sin respaldo. Diferencio un fallo de recuperación de uno de generación y no confundo una abstención con que la aseguradora carezca de cobertura.

Este diagnóstico corresponde a mi versión pública V1. Desarrollo después una corrección de recuperación, generación y lectura de columnas, que documento en el Anexo E; no cambio las respuestas históricas ni sus métricas.

## Anexo E. Corrección V2 y comprobación pública

Conservo la versión pública anterior en la etiqueta `rag-v1-publica-2026-12-05` (commit `6193b86`) y sus capturas originales. Mi corrección de desarrollo llega al código `f8fa500`. No sustituyo sus respuestas ni atribuyo a esta versión el resultado reservado de 17/20 de V1.

### Causas identificadas y cambios en la recuperación

Mi búsqueda anterior seleccionaba cinco páginas y dejaba fuera cláusulas de personas, excepciones y continuaciones. Para preguntas de distancia relacionadas con asistencia, recupero páginas mediante cuatro consultas BM25 y fusiono sus rangos con RRF: sumo 1/(60+rango). Priorizo cláusulas con unidades de distancia y asistencia, incorporo continuaciones y remisiones explícitas a artículos y excluyo encabezamientos de índice. Limito el contexto a doce páginas y 1.200 palabras por página. No codifico números de página ni kilometrajes por aseguradora. Las demás preguntas mantienen la ruta anterior.

Detecto también un problema anterior al modelo: la extracción intercalaba columnas o páginas enfrentadas. Uso `pdftotext -bbox-layout` para conservar primero la columna izquierda y después la derecha cuando mi heurística detecta dos columnas separadas. Exijo al menos ocho líneas por columna, como máximo un 12 % de líneas que crucen el centro y ninguna línea cruzada en el cuerpo central. No fuerzo las tablas anchas a ese orden. Con Poppler 26.10.0 genero 97 sustituciones de lectura sobre 311 páginas; conservo intactos los JSONL originales y registro el nuevo hash en `preparacion_lectura_columnas_v2.json`.

Contrasto visualmente los pasajes críticos de Mutua, página PDF 18, y Línea Directa, página PDF 6, con sus originales públicos. En Mutua, el requisito de más de 25 km —10 km en islas— introduce los servicios a ocupantes y continúa en la columna siguiente, incluidos los gastos de hotel descritos allí. En Línea Directa separo la continuación del artículo 5 de los servicios del artículo 8. No afirmo haber auditado visualmente las 97 páginas reordenadas. La detección sigue siendo heurística.

### Generación y comprobación de las respuestas

Para esta ruta, preparo un borrador con OpenAI Luna y, si supera mis comprobaciones locales sin abstención, solicito una revisión con `gpt-6.2-sol`, usando las mismas evidencias. No consulto Internet ni añado conocimiento contractual externo durante esa revisión. Utilizo la misma cuenta y clave de OpenAI; no expongo credenciales en el repositorio.

Exijo JSON estructurado y anclas literales de 20 a 650 caracteres para cada referencia. Normalizo espacios, acentos y tipografía; las omisiones explícitas solo se admiten si sus fragmentos aparecen en orden. Puedo corregir un identificador cuando la cita coincide de forma única con otra evidencia recuperada o repartir una cita entre dos páginas contiguas del mismo PDF. Registro esos ajustes; no compongo citas con páginas arbitrarias. Compruebo que las distancias afirmadas figuren en el texto completo de las evidencias citadas. Un ancla acredita presencia de palabras, no implicación semántica.

Permito una única reparación de contenido tras un rechazo local del borrador y otra tras un rechazo de su revisión. Registro intentos rechazados y consumo disponible. Esta reparación no es fallback de proveedor. Gemini solo actúa como alternativa técnica ante timeout, conexión, HTTP 429 o 5xx; no sustituye una abstención, un error de credenciales o una interpretación insatisfactoria. Si la revisión falla, muestro la incidencia y no el borrador sin revisar.

Para preguntas sobre el inicio de cobertura, pido hasta seis afirmaciones centradas en vehículo, personas, islas, modalidades y umbrales específicos de robo u hotel. Registro como diagnóstico las distancias del contexto que no se resumen: pueden corresponder a otras prestaciones y no las convierto automáticamente en errores. La segunda lectura de Sol pertenece a la misma familia de modelos; no equivale a evaluación independiente. Esta ruta aumenta llamadas y latencia respecto de V1.

![Explico mi arquitectura V2 de asistencia en viaje, con lectura por columnas, borrador Luna, revisión Sol y validación local. Distingo este esquema de mis capturas de ejecución.](figures/arquitectura_distancias_v2.png)

### Pruebas y regresiones de desarrollo

He superado 80 pruebas de código, incluidas citas, unidades implícitas, continuaciones, reparación acotada, orden de columnas y restauración del corpus cifrado con sus tres archivos. No confundo ese recuento con exactitud contractual.

Conservo un historial de desarrollo: las primeras cuatro iteraciones produjeron respectivamente 2/6, 4/6, 5/6 y 1/6 respuestas aceptadas por el validador de cada iteración. El control de exhaustividad de la cuarta era excesivo porque incluía umbrales de otras prestaciones; lo transformo en diagnóstico. Las siguientes dos iteraciones produjeron 6/6 respuestas revisadas, pero todavía detecté un error de alcance del hotel de Mutua por el orden de columnas. Esos recuentos no miden respuestas semánticamente correctas. El archivo interno denominado `revision_distancias_v2_final.json` corresponde a esa fase anterior a la corrección de columnas; no lo presento como resultado definitivo.

Después de corregir las columnas ejecuto una regresión local específica de Mutua y Línea Directa: ambas respuestas pasan las comprobaciones y la revisión de Sol. Contrasto los umbrales y su asociación a las prestaciones indicadas. Registro código, corpus, preguntas, intentos y modelos en el manifiesto de esta corrección. No sumo ejecuciones de distintas versiones como si fueran un único test final.

He actualizado la preparación del notebook para generar también el archivo de lectura por columnas después del corpus base. La ejecución anterior de trece celdas en Colab sigue siendo evidencia de V1; no afirmo haber vuelto a ejecutar esta rama modificada en Colab.

### Alcance de la corrección

Esta pregunta ya es conocida y ha guiado mis correcciones: la utilizo como regresión de desarrollo, no como nuevo conjunto reservado. Mantengo los resultados históricos y necesito una nueva reserva independiente antes de publicar una nueva métrica final de generalización. Conservo pendiente mi revisión personal de autora y el contraste exhaustivo de afirmaciones accesorias. Comparo productos y ediciones concretos, no todas las pólizas de un grupo ni garantías contratadas por una persona.

El diagnóstico original y los trece pasajes públicos de contraste se encuentran en el Anexo D.

### Resultado de la comparación pública

Después de reiniciar la aplicación para sustituir los módulos importados de V1, ejecuto la misma pregunta completa para los seis productos. Obtengo seis respuestas, sin abstenciones ni incidencias visibles en esta ejecución. Contrasto de forma asistida los umbrales centrales con los pasajes públicos ya documentados en el Anexo D. No doy por revisadas exhaustivamente todas las afirmaciones accesorias. La interfaz no expone tokens o modelo efectivo; registro los modelos en la regresión local y no atribuyo a la captura datos que no muestra.

| Producto | Resultado que compruebo |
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
