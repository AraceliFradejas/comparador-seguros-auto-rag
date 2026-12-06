# Cómo explico mis procesos con Mermaid

Soy Araceli Fradejas Muñoz. Conservo estos flujos editables como documentación técnica de mi prototipo. Distingo lo implementado de las mejoras futuras; no presento los diagramas como evidencia de ejecución.

## Cómo preparo mis datos

```mermaid
flowchart TD
  A[Registro URL, producto, edición y hash] --> B[Compruebo bytes y páginas del PDF]
  B --> C[Extraigo por página con Poppler]
  C --> D[Normalizo espacios y palabras partidas]
  D --> E[Conservo 311 páginas en mi extracción local]
  E --> F[Fragmento a 220 palabras con solapamiento de 40]
  F --> G[Guardo 811 fragmentos y procedencia local]
  H[Leo HTML, JSON, CSV y Markdown] --> I[Distingo cláusulas, metadatos y guía]
  E --> I
  I --> J[Unifico representaciones repetidas]
  J --> K[Conservo 330 registros normalizados]
  G --> L[Comparo hash con mi corpus evaluado]
  L --> M[Si difiere, identifico la extracción como otra demostración]
```

## Cómo respondo por producto en mi versión base V1

```mermaid
flowchart TD
  U[Escribo mi pregunta en Streamlit] --> P[Identifico productos por alias]
  P --> B[Recupero localmente con BM25 y equilibro páginas]
  C[Corpus público versionado: páginas y fragmentos] --> B
  B --> E{¿Tengo evidencias?}
  E -->|No| A[Me abstengo localmente sin API]
  E -->|Sí| O[Envío pregunta e instrucciones y hasta cinco evidencias a OpenAI]
  O --> T{¿Timeout, conexión, HTTP 429 o 5xx?}
  T -->|Sí, y Gemini configurado| G[Intento Gemini con las mismas evidencias]
  T -->|Sí, sin alternativa| X[Muestro incidencia técnica]
  T -->|No| V[Compruebo respuesta completa, JSON y citas E1 a E5]
  G --> V
  G -->|Fallo técnico| X
  V -->|Inválida o error no transitorio| X
  V -->|Válida| R[Muestro respuesta o abstención y fuentes citadas]
  A --> R
  R --> H[Reviso el respaldo contractual de las afirmaciones]
```

No utilizo fallback para sustituir una abstención válida, errores de credenciales o una respuesta semánticamente insatisfactoria. Mi validación estructural no certifica el contenido contractual.

## Cómo separo evaluación y demostración

```mermaid
flowchart TD
  A[Desarrollo con preguntas conocidas] --> B[Diagnostico errores de recuperación y alcance]
  B --> C[Reservo páginas de referencia diferentes]
  C --> D[Fijo preguntas y rúbrica antes de ejecutar]
  D --> E[Congelo código y protocolo en Git]
  E --> F[Ejecuto el test mediante la ruta de Streamlit]
  F --> G[Registro respuestas, intentos, tokens y hashes]
  G --> H[Contrasto criterios de forma asistida]
  H --> I[Conservo T02, T08 y T11 como fallos]
  I --> J[Explico resultados y límites en mi memoria]
  J --> K[Demuestro búsqueda y registros en notebook]
  K --> L[Distingo Colab 812 fragmentos de mi test local 811]
```

No uso las salidas del test para ajustar el sistema y seguir presentando esa misma ejecución como prueba final. Si decido corregirlo, necesitaré una nueva reserva antes de medir otra versión final.

## Cómo preparo mi servidor público

```mermaid
flowchart TD
  A[Leo mi repositorio main en Streamlit Cloud] --> B[Instalo Streamlit y cryptography]
  C[Guardo clave de transporte y APIs en Secrets] --> D[Descifro el paquete Fernet en el servidor]
  B --> D
  D --> E[Verifico SHA-256 del ZIP y de los tres JSONL]
  E -->|Correctos| F[Abro cloud_app.py y la interfaz existente]
  E -->|Incorrectos| G[Detengo la demo sin exponer claves]
  F --> H[Consulto el corpus local con BM25]
  H --> I[Genero con OpenAI y alternativa Gemini según el flujo anterior]
```

He comprobado mi URL pública y acceso sin sesión el 5 de diciembre de 2026. Conservo el paquete en claro y su clave fuera de GitHub. Documento también las respuestas incompletas y abstenciones de mi comparación de kilometraje; publicar el prototipo no acredita exactitud universal.

## Cómo respondo a preguntas de kilometraje en mi versión V2

```mermaid
flowchart TD
 A[Mi pregunta de asistencia y distancia] --> B[Acoto el producto]
 B --> C[Expando cuatro consultas BM25 y fusiono rangos]
 D[Corpus base y lectura por columnas con hash] --> C
 C --> E[Hasta doce páginas con continuaciones y remisiones]
 E --> F[Borrador OpenAI Luna con anclas literales]
 F --> G[Valido JSON, citas y distancias en evidencia]
 G -->|Rechazo| H[Reparo contenido una sola vez y registro intento]
 H --> G2[Valido reparación]
 G -->|Válido sin abstención| I[Reviso con OpenAI Sol y la misma evidencia]
 G2 -->|Válido sin abstención| I
 I --> J[Valido revisión y permito una reparación acotada]
 J --> K[Presento resultado, abstención o incidencia y fuentes]
 F -. Fallo técnico transitorio .-> L[Intento Gemini si está configurado]
 I -. Fallo técnico transitorio .-> L
 L --> G
```

Mi flujo representa la secuencia principal. Valido también la salida de Gemini en la fase correspondiente; no vuelvo de una revisión fallida a un borrador sin revisar. Una abstención válida puede finalizar sin revisión. La revisión de Sol no es independiente, las anclas no certifican interpretación y los umbrales no resumidos son avisos de diagnóstico. Detallo límites e intentos en [mi corrección V2](memoria_comparador_rag.md#anexo-e-corrección-v2-y-comprobación-pública).


## Selección de la prestación concreta en el cierre V3

```mermaid
flowchart TD
  A[Pregunta sobre una prestación concreta] --> B[Acoto el producto y el documento]
  B --> C[Priorizo hasta tres páginas BM25 de la pregunta específica]
  C --> D[Amplío con distancias, continuaciones y remisiones]
  D --> E[Conservo el límite de doce páginas]
  E --> F[Genero y reviso respetando la prestación preguntada]
  F --> G[Valido citas y anclas]
  G --> H[Registro respuesta, abstención o fallo técnico]
  H --> I[Contrasto la ejecución con el PDF y la rúbrica]
```

La prioridad específica permite localizar expresiones como destino más próximo, aunque no incluyan kilómetros numéricos. Conservo el fallo V208 de V2 y su regresión corregida por separado. Tras fijar otra reserva antes de ejecutarla, obtuve 7/8 casos en V3: seis documentales, una abstención y un fallo de ambos proveedores. No sumo versiones ni elimino el fallo operativo. Documento protocolos y límites en el Anexo F de la memoria.


## Mi comparativa visual V4

```mermaid
flowchart TD
    A[Mi consulta] --> B[Respuesta por producto: ruta histórica]
    C[Mi tema y productos] --> D[Recupero páginas por producto y criterio]
    D --> E[OpenAI: hecho estructurado]
    E -->|Fallo técnico elegible| F[Gemini: alternativa acotada]
    E --> G[Valido identidad, estructura y cita literal]
    F --> G
    G --> H[Conservo estado, condiciones, fuentes e incidencias]
    H --> I[Tabla semáforo]
    H --> J[Mapa de calor y barras]
    H --> K[Exporto el mismo resultado]
```

No interpreto una cita literal como prueba suficiente de significado. No utilizo el color para confirmar una contratación ni para recomendar una compañía. La visualización reutiliza datos sin nuevas llamadas API.
