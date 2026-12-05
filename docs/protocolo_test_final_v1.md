# Cómo fijo mi prueba final del comparador

Soy Araceli Fradejas Muñoz. Fijo este protocolo el 5 de diciembre de 2026 antes de ejecutar las preguntas T01–T20. Reservé previamente 14 páginas sin coincidencia con las páginas de referencia del desarrollo E01–E20. Mantengo el corpus completo en el buscador: no le entrego al sistema las páginas de referencia ni restrinjo su búsqueda a la reserva.

Preparo 20 consultas: ocho documentales, cuatro comparaciones, cuatro de exclusiones o requisitos y cuatro de abstención, incluida una instrucción adversaria. Las referencias y los criterios están en `evaluation/casos_test_final_v1.json`. En las comparaciones evalúo todas las respuestas por producto; no las confundo con una única llamada al modelo.

Congelo código, casos y protocolo en Git antes de ejecutar. Registro commit, SHA-256 de módulos, corpus y casos, configuración pública, proveedor y modelo devueltos, intentos, tiempo, tokens, páginas y respuestas. Conservo las claves en mi entorno local. Uso `src/evaluar_interfaz.py`, que llama a las mismas funciones que mi aplicación Streamlit. Mantengo las respuestas registradas al reanudar para evitar repetir llamadas ya guardadas.

Mido recuperación de todas las páginas de referencia en las consultas respondibles, abstención y errores técnicos. Después reviso de forma asistida cada respuesta frente a sus fuentes: cumplimiento íntegro de los criterios, correspondencia de las citas, ausencia de afirmaciones añadidas sin respaldo, separación de productos y conservación de condiciones. Una respuesta con una contradicción o una condición relevante omitida no supera la revisión completa aunque tenga JSON válido. Distingo esta revisión asistida de una revisión personal de la autora o externa; no afirmo que estas últimas ya se hayan realizado.

No ajusto el sistema con las salidas de T01–T20 y sigo denominando esa misma ejecución prueba final. Si decido corregirlo después, reclasificaré estos casos como desarrollo y necesitaré una nueva reserva antes de volver a afirmar que tengo un test separado. No presento esta pequeña muestra diseñada con asistencia como evaluación externa, ciega o representativa de todo el mercado. No garantiza ausencia de alucinaciones en preguntas futuras.

Para reproducir el registro con mis claves locales, ejecuto desde la raíz del repositorio:

```bash
python src/evaluar_interfaz.py --casos evaluation/casos_test_final_v1.json --salida results/test_final_v1
```

La generación no es determinista: una nueva ejecución puede cambiar texto, latencia y tokens. No publico como coste actual una estimación con tarifas de noviembre; informo el consumo observado y dejo cualquier valoración económica vinculada a su fecha y tarifa verificadas.
