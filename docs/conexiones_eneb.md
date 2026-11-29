# Cómo conecto mi formación de ENEB con mis dos TFM

Mi formación de ENEB en dirección de empresas, Big Data, Business Intelligence, marketing, analítica e IA empresarial complementa mi trayectoria de más de 27 años en Línea Directa. Aprovecho esa base para formular mejores preguntas de negocio, definir indicadores y explicar qué decisiones permite tomar cada resultado.

He realizado una revisión temática de mis ejercicios anteriores. Los utilizo como antecedente de aprendizaje y elaboro aquí una síntesis nueva para BIG school. No incorporo los enunciados ni las respuestas originales al repositorio, ni traslado sus casos ficticios a mis datos de seguros. Mantengo exclusivamente fuentes públicas para las observaciones y documentos de ambos TFM.

## Qué conexiones considero útiles

| Mi trabajo anterior de ENEB | Qué idea recupero | Cómo la adapto a mi TFM |
| --- | --- | --- |
| Big Data de agosto de 2025 | CRISP-DM y relación entre análisis y decisiones | Explico el recorrido de negocio, datos, preparación, modelado, evaluación y operación conceptual de P1 |
| Gestión de Datos de agosto de 2025 | Procedencia, accesibilidad y reutilización | Distingo documento público, dato extraído y permiso de redistribución; conservo versiones y referencias |
| Bases de Datos de noviembre de 2025 | Identificadores, relaciones y trazabilidad | Defino claves para mes y propulsión en P1, y documento, edición, página y fragmento en P2 |
| Análisis e Interpretación de Datos de septiembre de 2024 | Media, dispersión e incertidumbre | Explico por qué la estimación de una media y la predicción de un mes futuro requieren tratamientos distintos |
| Business Intelligence de octubre de 2025 | Convertir datos en información para decidir | Defino indicadores, unidades, denominadores y limitaciones antes de proponer un panel |
| Transformación Digital de octubre de 2024 | Escenarios y seguimiento ejecutivo | Separo situación actual y proceso propuesto y conecto cada salida con una decisión posible |
| Toma de Decisiones de noviembre de 2024 | Cinco porqués, AS-IS y TO-BE y sesgos | Analizo errores sin buscar solo resultados favorables y explico qué debería revisarse antes de utilizar el sistema |
| Project Management de diciembre de 2024 | MVP, prioridades y dependencias | Priorizo evidencias y evaluación sobre funcionalidades accesorias, ajustándome a mi disponibilidad de fines de semana |
| Marketing y Business Plan | Propuesta de valor, destinatarios y competencia | Explico quién consultaría el resultado y para qué, sin presentar supuestos de mercado como ventas observadas |
| IA Empresarial de mayo de 2025 | Diferentes necesidades del usuario operativo y de dirección | Planteo respuestas trazables para consulta documental y un resumen de evaluación para quien decide utilizar el sistema |
| Inteligencia Artificial de enero de 2026 | Supervisión y tratamiento de casos dudosos | Planteo revisión y abstención cuando falte evidencia, sin llamar probabilidad a una puntuación de similitud |
| Tecnologías de Almacenamiento de enero de 2026 | Diferencia entre lotes y procesamiento continuo | Justifico una actualización por lotes acorde con la publicación mensual de ANFAC y con las versiones de condicionados |

## Cómo organizo mi primer proyecto con CRISP DM

Utilizo CRISP-DM como marco explicativo del trabajo realizado. No cambio mi selección de modelos ni vuelvo a utilizar la reserva de 2026 como si no la hubiera visto. La documentación de IBM describe las seis fases del proceso; adapto ese marco a mi alcance académico. [Consulto la guía de IBM](https://www.ibm.com/docs/en/SS3RA7_19.0.0/pdf/ModelerCRISPDM.pdf).

```mermaid
flowchart TD
  A["Defino mi pregunta de planificación"] --> B["Comprendo mis fuentes públicas"]
  B --> C["Preparo y armonizo mis series"]
  C --> D["Comparo y congelo modelos"]
  D --> E["Evalúo y explico resultados"]
  E --> F["Planteo mi operación conceptual"]
  E --> G["Registro mejoras para una nueva evaluación"]
```

Mi pregunta de negocio es cómo anticipar el volumen y la composición del mercado de vehículos nuevos. Mis datos son matriculaciones, no contrataciones. Mi preparación comprende extracción, controles y armonización de categorías. Mi modelado compara cuatro métodos; mi evaluación conserva tanto la mejora del desglose como el empeoramiento del total. Mi operación se limita al diseño conceptual que pide el TFM.

## Qué indicadores definiría con precisión

| Mi indicador | Cómo lo definiría | Qué interpretación evitaría |
| --- | --- | --- |
| Error total mensual de P1 | Predicción total menos total observado, en turismos | Confundirlo con error de ventas de pólizas |
| MAE total de P1 | Media de los errores absolutos del total en los meses evaluados | Sumarlos por propulsión y llamar al resultado MAE total |
| Error de composición de P1 | Sumo errores absolutos por propulsión y periodo, con ventana explícita | Convertir la mejora del 7,48 % en incremento de ventas o ahorro económico |
| Calidad de recuperación de P2 | Mediré si recupero las cláusulas relevantes de las preguntas etiquetadas | Confundir semejanza textual con corrección de la respuesta |
| Fidelidad de respuesta de P2 | Comprobaré qué afirmaciones están respaldadas por los fragmentos citados | Dar por válida una respuesta solo porque contiene una cita |
| Abstención de P2 | Mediré por separado la abstención correcta sin evidencia y la abstención indebida con evidencia | Mejorar la métrica rechazando todas las preguntas |
| Tiempo y coste de P2 | Registraré tiempo por consulta y coste estimado con fecha y modelo | Afirmar una mejora sin una comparación medida |

En P2 separaré la evaluación de recuperación de la evaluación de la respuesta. Esta separación está respaldada por la documentación de evaluación RAG de Microsoft; no me obliga a contratar Azure ni a utilizar sus evaluadores. [Consulto la referencia técnica](https://learn.microsoft.com/en-us/azure/foundry/concepts/evaluation-evaluators/rag-evaluators).

## Cómo explicaría el cambio de proceso del segundo proyecto

Describo una comparación conceptual, pendiente de implementación y medición. No afirmo que haya cronometrado lectores ni demostrado ahorro.

```mermaid
flowchart TD
  A["Planteo una pregunta de cobertura"] --> B["Identifico productos y versiones públicas"]
  B --> C["Compararía la lectura manual con mi RAG"]
  C --> D["Comprobaría cláusulas y citas"]
  D --> E{"¿Encuentro evidencia suficiente?"}
  E -->|Sí| F["Respondería con límites y fuentes"]
  E -->|No| G["Reconocería la falta de evidencia"]
  F --> H["Mediría calidad tiempo y coste"]
  G --> H
```

Como ejemplo de pregunta prepararía una comparación de asistencia en viaje entre dos productos identificados. Separaría vehículo y ocupantes, distancia de inicio, límites y exclusiones cuando aparezcan en los documentos. Construiré la respuesta de referencia a partir del corpus público; todavía no atribuyo ninguna cobertura concreta a una entidad.

## Qué priorizo para no ampliar innecesariamente el alcance

Primero incorporo este mapa de conexiones a mi documentación y a mi relato de defensa. Después completaré el catálogo de condicionados y la evaluación mínima del RAG. Prepararé una tabla ejecutiva con resultados, supuestos y limitaciones; estudiaré un panel solo si aporta una lectura más clara y dispongo de tiempo.

Mantengo como mejoras futuras el retorno económico real, la atribución de campañas y las conversiones por compañía. Necesitarían observaciones adicionales que no tengo en este TFM. Tampoco añado Kafka, Spark, un lago de datos ni procesamiento continuo solo por haberlos estudiado: justificaría cualquier tecnología por una necesidad concreta.

## Qué reviso antes de reutilizar una idea

En mi ejercicio de estadística trabajé un intervalo para una media. En el TFM estimo valores futuros de una serie temporal; no transfiero automáticamente aquel intervalo ni sus supuestos. En mi ejercicio de IA Empresarial planteé metas de automatización, rapidez y atención multilingüe. Las conservo como antecedentes de diseño, no como resultados demostrados ni como nuevos requisitos del comparador.

Algunos ejercicios mezclan razonamientos académicos con referencias a experiencia profesional. Recupero únicamente los conceptos generales; excluyo relatos internos, datos de clientes y detalles operativos. Además, verifico de nuevo las afirmaciones técnicas antes de incorporarlas: que una frase esté en un ejercicio anterior no demuestra que sea correcta.

## Cómo lo contaría en mi defensa

Mi TFM conecta mi trayectoria en seguros con mi formación de dirección de empresas, analítica e IA. De ENEB recupero una forma de pensar el problema: destinatario, decisión, proceso, indicador y riesgo. En BIG school concreto esa perspectiva mediante datos públicos, código reproducible y evaluación. Distingo lo que he implementado en la previsión, lo que desarrollaré en el RAG y lo que planteo como evolución futura.
