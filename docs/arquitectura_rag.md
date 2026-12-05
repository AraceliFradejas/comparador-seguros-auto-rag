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
  A[Recibo mi pregunta académica] --> B[Identifico productos por alias]
  B --> C[Consulto cada producto por separado]
  C --> D[Retiro marcas de la consulta léxica ya acotada]
  D --> E[Recupero y equilibro páginas con BM25]
  E --> F{¿Tengo evidencias?}
  F -->|No| G[Me abstengo localmente sin API]
  F -->|Sí| H[Genero con OpenAI y fuentes E1 a E5]
  H --> I{¿Falla por timeout, conexión, 429 o 5xx?}
  I -->|Sí| J[Intento Gemini y registro el cambio]
  I -->|No| K[Valido JSON e identificadores citados]
  J --> K
  K --> L[Muestro respuesta o abstención y fuentes]
  L --> M[Reviso si cada afirmación está respaldada]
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
