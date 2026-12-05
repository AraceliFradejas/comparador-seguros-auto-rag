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

## Cómo respondo por producto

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
