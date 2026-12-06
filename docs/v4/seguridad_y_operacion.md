# Cómo acoto mi demostración V4

No registro claves ni cuerpos completos de errores de proveedor. Las trazas técnicas no se muestran al cliente. Mis telemetrías contienen estado, modelo, tiempos, intentos y consumo cuando está disponible; no añaden preguntas personales ni el contexto íntegro a logs.

La interfaz limita la pregunta a 2.000 caracteres, los productos a seis, los criterios a ocho y las consultas concurrentes a dos productos. El presupuesto de extracción es de 24 intentos por consulta y 96 por sesión de navegador. Estos límites de sesión no sustituyen un control de abuso global y autenticado para una exposición comercial: no afirmo que impidan crear nuevas sesiones.

Los índices se reutilizan como recursos locales y el snapshot de extracción queda en la sesión que lo generó. La clave de caché incorpora pregunta, productos, modalidades, criterios, corpus, esquema, recuperación y configuración de proveedor. Los pesos no invalidan la extracción, pero sí el PDF preparado, que debe corresponder al mismo resultado de preferencias.

El fallback técnico se distingue de una abstención documental. Los errores transitorios permiten reintento acotado; la alternativa ante autenticación inválida requiere configuración explícita. No cambio de proveedor para buscar una respuesta favorable. Una reparación documental reutiliza las mismas fuentes y conserva los rechazos.

No descargo enlaces propuestos por el LLM. Los enlaces de evidencias proceden de las páginas del corpus verificado y deben ser HTTPS. Escapo el texto externo en el PDF y neutralizo fórmulas de hoja de cálculo en el CSV. Mi HTML de cabecera y pie es estático y no interpola preguntas ni respuestas.

He comprobado V4 en la URL pública mediante cloud_app.py sobre main. Mi publicación es una demostración académica: los límites de sesión no son cuotas globales. Conservo como límites operativos la ausencia de autenticación de usuarios y de ensayo de carga comercial; configuro límites monetarios del proveedor fuera del repositorio. No presento este servicio como plataforma comercial validada.
