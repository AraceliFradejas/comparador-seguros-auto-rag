# Cómo practico mi defensa con el notebook y Streamlit

Soy Araceli Fradejas Muñoz. He preparado dos recorridos complementarios: ejecuto el notebook para comprender el proceso y utilizo Streamlit para presentar consultas, evidencias y límites. Tomo como referencia mi experiencia anterior con un notebook, Gradio y Streamlit en mi capstone de Desarrollador 10X, sin copiar su código ni confundir sus resultados con los de este TFM.

## Cómo ejecuto mi demo local

Desde la raíz de este repositorio, con Python 3.12 y un entorno virtual:

```bash
python -m pip install -r requirements-demo.txt
python -m streamlit run streamlit_app.py --server.address 127.0.0.1 --browser.gatherUsageStats false
```

Abro la dirección local que muestra Streamlit. No he desplegado esta demo en un servicio público. Puedo examinar los ejemplos registrados sin PDF locales ni claves. Para búsquedas nuevas necesito preparar el corpus siguiendo mi notebook o el README. No incluyo originales ni índices en Git.

No necesito credenciales para abrir la demo o ejecutar BM25. Para generar una respuesta nueva marco la casilla de API y envío el formulario. Utilizo mi `.env` local o una entrada oculta de clave, sin escribirla en archivos. Conservo en la sesión solo el resultado y las evidencias identificadas; no añado una descarga que incluya secretos. Mi `.env` no viaja al repositorio.

En una consulta nueva elijo BM25 básico o mi versión mejorada por producto y contexto de página, ambos sobre el corpus PDF. Comparo la mejora también en el notebook; no presento esta interfaz como búsqueda vectorial o multiformato. Mi notebook incluye un bloque opcional para reconstruir y consultar embeddings locales. No doy por finalizada la mejora del RAG con la creación de la interfaz.

## Cómo utilizo mis tres pestañas

| Qué quiero mostrar | Qué hago | Qué aclaro |
| --- | --- | --- |
| Una cobertura con condiciones | Examino el ejemplo E03 | Es una respuesta de una ejecución registrada, no una consulta nueva. |
| Una abstención razonable | Examino E17 | No puedo conocer mi prima individual con condiciones generales. |
| Un fallo importante | Examino E16 | Citar una cláusula distinta puede dejar incompleta una comparación. |
| Una búsqueda nueva | Envío una pregunta sin marcar API | Ejecuto BM25 y muestro páginas y puntuaciones; no genero respuesta. |
| Una respuesta nueva | Marco API y envío | Consumo cuota y muestro proveedor, modelo, citas y latencia. |
| Mi evaluación | Abro la pestaña de resultados | Distingo desarrollo de test y estructura válida de calidad semántica. |

## Mi guion de demostración, de cinco a siete minutos

1. **Mi problema, un minuto.** Explico cómo mi trayectoria en seguros me lleva a querer consultar coberturas sin perder sus condiciones y exclusiones.
2. **Mis fuentes, un minuto.** Identifico producto, referencia, página y URL. Distingo documento público de cobertura contratada.
3. **Mi recorrido práctico, dos minutos.** Ejecuto una búsqueda nueva, enseño los cinco resultados y explico qué recibe el generador. Si decido usar API, genero una respuesta nueva.
4. **Mis límites, uno o dos minutos.** Muestro una abstención y el fallo de comparación E16. Explico por qué una cita existente no garantiza responder al supuesto correcto.
5. **Mi mejora pendiente, un minuto.** Planteo selección de producto, recuperación equilibrada de ambas fuentes y test por cláusulas y temas nuevos. No prometo una mejora que todavía no he medido.

La duración es mi propuesta para ensayar una demo, no una duración oficial confirmada de entrega.

## Cómo estudio con el notebook

Abro `notebooks/01_rag_guiado_y_demostracion.ipynb`, ejecuto las celdas de arriba abajo y respondo a los recuadros de defensa. He guardado salidas reales de una ejecución local en un kernel nuevo. No he ejecutado la rama Colab ni los bloques opcionales de descarga, reconstrucción vectorial o llamada API durante esa comprobación.

En Colab el cuaderno clona `main`, prepara dependencias y puede descargar los PDF públicos comprobando hashes. Si el documento remoto cambia, me detengo y reviso su versión. No afirmo compatibilidad remota verificada solo porque haya añadido un enlace «Abrir en Colab».

## Qué he comprobado y qué no

He ejecutado ambos cuadernos en kernels locales nuevos, conservando sus salidas. He comprobado con `AppTest` el inicio de la demo, la abstención y el fallo registrados, búsqueda nueva sin API, ausencia de llamada cuando falta una clave y disponibilidad de los ejemplos cuando no existe corpus local. No he realizado una revisión visual en navegador ni un despliegue público. Las comprobaciones de interfaz no sustituyen la evaluación del RAG.

Me apoyo en la [documentación oficial de AppTest](https://docs.streamlit.io/develop/api-reference/app-testing/st.testing.v1.apptest) para verificar interacciones y en la [entrada oculta de texto de Streamlit](https://docs.streamlit.io/develop/api-reference/widgets/st.text_input) para la clave opcional. No genero respuestas pagadas al abrir pestañas ni al cambiar un ejemplo.
