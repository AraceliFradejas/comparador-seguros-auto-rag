# Cómo mejoro la recuperación y lo demuestro

Soy Araceli Fradejas Muñoz. El 4 de diciembre de 2026 he conectado una mejora de recuperación con mi generador, mi demo Streamlit y mi notebook. No presento esta mejora como cierre del TFM ni como test independiente.

## Qué he cambiado

En mi versión básica selecciono los cinco fragmentos mejor puntuados con BM25 en todo el corpus. Esa selección puede mezclar productos o repetir páginas y dejar fuera una fuente necesaria para una comparación.

En mi versión mejorada identifico productos mediante un diccionario explícito de alias, busco dentro de sus documentos, elimino páginas duplicadas y selecciono por turnos. Aporto el texto de cada página recuperada, con un límite de 1.200 palabras y una marca si lo recorto. No inyecto páginas gold, no consulto la respuesta esperada y no equiparo una marca con todos los productos de su grupo. Si no reconozco un producto utilizo la búsqueda general y lo registro. Mi selector no es un clasificador general de todas las aseguradoras.

Distingo generales y complementarias de Línea Directa cuando la pregunta lo especifica. No confundo Mi Coche Direct con Línea Directa ni asumo que cualquier referencia a Generali signifique Génesis Auto.

Modifico selección por producto, reparto y tamaño del contexto conjuntamente. No atribuyo causalmente el resultado a un componente aislado. Aumentar contexto también aumenta tokens y puede añadir cláusulas de alcance distinto.

## Cómo he comparado las versiones

He fijado código y protocolo en el commit `6533c26` antes de llamar. Ejecuto ambas versiones sobre los mismos veinte casos conocidos, alterno el orden por caso y mantengo Luna, prompt, razonamiento bajo, límite de salida y ausencia de fallback. Realizo cuarenta llamadas nuevas, veinte por versión. No comparo una ejecución nueva con respuestas históricas como si fueran simultáneas.

| Qué comparo | Mi versión básica | Mi versión mejorada |
| --- | --- | --- |
| Todas las páginas de referencia entre cinco evidencias | 13/17 | 16/17 |
| Cobertura media de páginas por pregunta | 82,35 % | 97,06 % |
| Respondo preguntas respondibles | 14/17 | 17/17 |
| Me abstengo en preguntas no respondibles | 3/3 | 3/3 |
| Estructura válida | 20/20 | 20/20 |
| Tokens de entrada totales | 44.068 | 75.254 |
| Latencia media del recorrido | 1,51 s | 1,55 s |

No interpreto 17 respuestas como 17 respuestas semánticamente correctas. Las latencias son descriptivas con concurrencia dos y una llamada por caso y versión. No infiero superioridad estadística. Registro tokens sin inventar coste monetario ni reutilizar tarifas históricas como precio vigente.

Conservo [resultados y hashes](resultados_mejora_rag_completo_v1.json), [salidas parafraseadas y citas](respuestas_comparacion_mejora_v1.json) y la [comparación de recuperación sin API](resultados_mejora_recuperacion_v1.json). Mantengo originales completos y claves fuera de Git.

## Qué no he resuelto todavía

En **E16** sigo sin recuperar la página 49 de MAPFRE: la respuesta usa envío de recambios de la página 52 para contestar sobre reparación inmediata. El hecho de aportar una página completa no resuelve por sí solo elegir la prestación adecuada. Registro esta comparación como incompleta.

En **E19** recupero las dos fuentes y respondo donde antes me abstenía, pero la respuesta omite la salvedad expresa de Línea Directa sobre supuestos distintos. En **E05** sigue faltando la remisión de la indemnización a particulares. En **E12** añado una afirmación de ausencia de importe fijo que debo delimitar al contexto, sin extrapolar a todo el contrato.

He inspeccionado las salidas y sus citas con asistencia. Mantengo pendiente completar el contraste exhaustivo y mi revisión personal. No publico una tasa global de fidelidad ni considero un acierto de recuperación como validación contractual.

## Cómo lo ejecuto en mi demostración

En Streamlit abro «Hago una consulta nueva», elijo «Mejorada: productos y páginas equilibradas» y envío la pregunta. Primero puedo buscar sin API; solo genero al marcar la opción de pago. Mantengo disponible la versión básica para contrastarlas. Los ejemplos registrados anteriores conservan su ejecución original.

En `notebooks/01_rag_guiado_y_demostracion.ipynb` ejecuto el nuevo bloque de comparación de búsquedas. Veo qué páginas selecciona cada método y las métricas registradas. He vuelto a ejecutar el notebook localmente sin API. La ejecución de Colab sigue pendiente; no confundo el enlace de apertura con una ejecución remota verificada.

Desde terminal puedo usar:

```bash
python src/evaluar_mejora_recuperacion.py
python src/generacion.py "Compara el territorio de asistencia al vehículo de las complementarias de Línea Directa y Génesis Auto" --recuperacion mejorada --perfil luna
```

La primera orden no consume API; la segunda sí. Para repetir la comparación completa de cuarenta llamadas ejecuto `python src/comparar_rag_completo.py`, tras revisar el protocolo y mis claves locales.

## Qué sigue para la entrega

Completaré el contraste semántico, resolveré o delimitaré los fallos pendientes y congelaré un test con temas y páginas distintos antes de ejecutarlo con la configuración final. No utilizaré sus resultados para ajustar y seguir llamándolo test. Conectaré esta evidencia con mi memoria, presentación y vídeo; no necesito añadir complejidad que no pueda explicar.
