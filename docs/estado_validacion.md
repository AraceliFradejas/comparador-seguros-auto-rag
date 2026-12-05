# Mi estado de validación

**Araceli Fradejas Muñoz · 5 de diciembre de 2026**

He conectado ingesta de cinco formatos, recuperación BM25, vectorial e híbrida, generación con citas y abstención y fallback técnico. He preparado notebook, CLI y demo Streamlit. He comprobado 80 pruebas de código; ese recuento no acredita fidelidad contractual.

He realizado un piloto de generación de 24 llamadas, una evaluación completa inicial de 20 consultas y una comparación de versiones de 40 llamadas nuevas. En esta última recupero todas las páginas de referencia en 13/17 frente a 16/17 casos y respondo 14/17 frente a 17/17 preguntas respondibles. No interpreto esos recuentos como 17 respuestas semánticamente correctas.

He trabajado sobre los fallos conocidos E05, E12, E16 y E19 con diagnósticos reales de la ruta por producto. Separo la consulta comercial de cada producto del enunciado de comparación y retiro nombres de marca de la consulta léxica una vez fijado el ámbito. No atribuyo a esta versión las métricas históricas de desarrollo.

He congelado código y veinte casos nuevos antes de ejecutar mi prueba reservada: 24 llamadas reales, 15/16 consultas respondibles con todas sus páginas de referencia y 4/4 abstenciones esperadas. Mi revisión asistida de criterios obtiene 17/20, con fallos conservados de T02, T08 y T11. Documento el método y los límites en [mi evaluación final](evaluacion_test_final_v1.md). No doy por completados el contraste semántico exhaustivo de todas las afirmaciones accesorias, mi revisión personal. He preparado mi memoria técnica con método, cálculos, resultados y capturas reales. La prueba está separada del desarrollo por páginas de referencia, pero no cuenta con evaluador externo o ciego.

He ejecutado las trece celdas de código del notebook localmente, sin sus ramas opcionales de reconstrucción vectorial y generación. He reconstruido corpus en una copia aislada: seis PDF redescargados y verificados, más la copia pública histórica de MAPFRE verificada ante HTTP 403 de su enlace. Los hashes de páginas y fragmentos coinciden y vuelvo a ejecutar las trece celdas. Registro la procedencia en [mi comprobación de reproducción](reproduccion_publica_v1.json). He completado trece celdas también en Colab con Python 3.13.18, carga del PDF público histórico de MAPFRE y Poppler 24.02.0. Obtengo 812 fragmentos: MAPFRE página PDF 53 pasa de dos a tres ventanas frente al entorno local de Poppler 26.10.0. Muestro que los hashes difieren y no presento esa demostración como reproducción exacta del test. Mantengo pendiente una instalación completamente nueva y reconstrucción vectorial con todas sus dependencias en este cierre. La interfaz sencilla por producto es posterior a la comparación de 40 llamadas y no hereda automáticamente sus métricas.

Mantengo mis claves y originales completos fuera de Git. He publicado y comprobado [mi aplicación Streamlit](https://comparador-seguros-auto-araceli.streamlit.app), incluida una consulta en navegación privada sin sesión iniciada. No he entregado el TFM al campus. Conservo la preparación audiovisual fuera de este repositorio.

Documento también [mi comparación diagnóstica de asistencia en viaje](demostracion_asistencia_km.md), con capturas de los seis productos y trece páginas originales. Conservo dos abstenciones por recuperación, un error semántico de MAPFRE y respuestas incompletas. No recalculo las métricas del test reservado con este caso posterior.

He implementado [mi corrección V2 de asistencia](correccion_distancias_v2.md): recuperación de cláusulas relacionadas, lectura por columnas, citas literales y revisión de Sol tras el borrador de Luna. Conservo el test reservado y las capturas originales de V1. Esta regresión conocida no acredita una nueva métrica de generalización.

Después de reiniciar Cloud, compruebo una comparación pública V2 con seis respuestas, cero abstenciones y cero incidencias visibles. Reviso los umbrales centrales frente al caso conocido, sin convertirlo en exactitud general. Conservo siete capturas nuevas y sus hashes.
