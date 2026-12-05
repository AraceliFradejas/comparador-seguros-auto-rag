# Qué obtengo en mi prueba reservada del comparador

Soy Araceli Fradejas Muñoz. El 5 de diciembre de 2026 ejecuto T01–T20 con el código congelado en `d9fc574`. Utilizo exactamente `prepare_queries` y `answer_job`, las funciones de mi interfaz sencilla. Diseño los casos y criterios antes de ejecutar, sobre catorce páginas reservadas sin coincidencia con las referencias del desarrollo. Mantengo el corpus completo disponible para buscar. Mi diseño y revisión son asistidos; no afirmo independencia externa o ciega.

## Qué he medido

| Comprobación | Resultado observado | Cómo lo interpreto |
| --- | ---: | --- |
| Preguntas y llamadas | 20 preguntas, 24 llamadas | Cuatro comparaciones requieren dos respuestas por producto |
| Errores técnicos o de estructura | 0/24 | No demuestra fidelidad de las respuestas |
| Recuperación de todas las páginas de referencia | 15/16 respondibles | La comparación T11 pierde la página de MAPFRE |
| Respuesta en todos los productos de una pregunta respondible | 15/16 | T11 queda incompleta por abstención de MAPFRE |
| Abstención en casos no respondibles | 4/4 | Incluyo una instrucción que pide confirmar una prima inventada |
| Cumplimiento de rúbrica en revisión asistida | 17/20 | Incluyo 13/16 respondibles y cuatro abstenciones |
| Tokens de entrada y salida | 106.355 y 3.195 | Consumo de esta ejecución, sin convertirlo con tarifas históricas |

Las 24 llamadas registran OpenAI `gpt-6-luna`, sin activación del fallback en esta ejecución. Mantengo el fallback de Gemini para fallos técnicos autorizados; no afirmo que este test haya provocado un fallo real del proveedor principal. Compruebo también 46 pruebas de código en Python 3.12.16 con Streamlit 1.67.0 instalado en un entorno aislado que ya contenía las dependencias del primer TFM. No lo describo como una instalación nueva completa de las dependencias vectoriales del RAG.

## Qué fallos conservo

**T02, condición omitida.** La respuesta conserva duración, inmovilización, disponibilidad y devolución del vehículo de sustitución, pero omite su carácter opcional/ampliable. Una respuesta puede resultar útil y seguir incumpliendo un criterio de alcance.

**T08, sujeto ambiguo.** Los importes de 300 y 7.000 euros se mantienen, pero la redacción sobre el Consorcio puede atribuirle el adelanto que el texto describe como prestación del asegurador bajo determinados requisitos. No doy la respuesta por plenamente fiel por acertar las cantidades.

**T11, garantía equivocada en recuperación.** La tarjeta Mutua responde, pero las cinco páginas recuperadas para MAPFRE no incluyen su página 29 de responsabilidad civil suplementaria. Recupero páginas de daños propios y MAPFRE se abstiene. No doy por resuelta la comparación ni interpreto esta abstención como un acierto del test respondible.

No modifico el sistema con estos resultados y sigo presentando la misma ejecución como prueba final. Conservo respuestas originales, páginas recuperadas, intentos, consumo y huellas. Si decido corregir estos fallos después, reclasificaré este conjunto y necesitaré una nueva reserva para volver a medir sin ajuste sobre el test.

## Qué acredita mi revisión

Contrasto de forma asistida los criterios fijados con las páginas de referencia y las respuestas. Detallo cada caso en [mi revisión](revision_test_final_v1.json). No interpreto 17/20 como exactitud contractual universal ni como una certificación exhaustiva de todas las afirmaciones accesorias. Mantengo pendiente mi revisión personal y el contraste exhaustivo de cada afirmación y todas sus citas.

No deduzco de estas veinte preguntas precisión en todo el mercado, actualidad de normas legales, cobertura de una póliza particular ni ausencia de alucinaciones futuras. Mi prototipo ayuda a localizar y explicar documentación pública; una persona debe revisar la fuente antes de adoptar decisiones contractuales.

## Cómo identifico la ejecución

Conservo [el protocolo previo](protocolo_test_final_v1.md), [los casos y criterios](../evaluation/casos_test_final_v1.json), [el registro completo](resultados_test_final_v1.json) y el ejecutor [evaluar_interfaz.py](../src/evaluar_interfaz.py). El registro incluye el commit y SHA-256 del código, los casos y el corpus, sin claves ni texto íntegro del contexto contractual.

```mermaid
flowchart TD
  A[Reservo páginas distintas del desarrollo] --> B[Fijo preguntas y rúbrica]
  B --> C[Congelo código y protocolo en Git]
  C --> D[Busco en todo el corpus por producto]
  D --> E[Genero con citas y abstención]
  E --> F[Registro respuestas, consumo y huellas]
  F --> G[Contrasto criterios de forma asistida]
  G --> H[Conservo aciertos, omisiones y fallos]
```
