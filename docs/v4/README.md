# Mi evolución V4: comparación documental y decisión explicable

Soy Araceli Fradejas Muñoz. Con V4 amplío mi comparador para organizar hechos documentales y estudiar prioridades explícitas. Conservo el código y los resultados de V1–V3; esta ampliación utiliza entrypoints propios y no modifica el despliegue histórico.

Primero confirmo productos, modalidades y criterios. Después recupero las páginas pertinentes de cada producto y extraigo hechos estructurados. La matriz conserva incluidos, condicionados, opcionales, exclusiones explícitas, desconocidos, conflictos, incidencias técnicas y elementos no comparables. No convierto el silencio de una fuente en ausencia de cobertura.

## Cómo explico una decisión

Calculo una suma ponderada: `100 × suma(peso × utilidad) / suma(pesos)`. Los pesos van de cero a cinco. La utilidad de un hecho acreditado utiliza una regla del catálogo; un dato desconocido conserva el intervalo entre cero y uno. No elimino desconocidos del denominador ni les asigno automáticamente un valor intermedio.

Compruebo los requisitos obligatorios por separado, incluso cuando su peso es cero. Un incumplimiento excluye la opción; un requisito desconocido la deja pendiente. Solo identifico un ganador robusto si su límite inferior supera todos los límites superiores de las alternativas elegibles y pendientes potencialmente competitivas. Si los intervalos se solapan, explico la incertidumbre y muestro alternativas.

La cobertura de evidencia ponderada indica qué parte del peso tiene utilidad determinada bajo el contexto confirmado. No es una probabilidad de corrección. Confirmar una condición en esta demo tampoco acredita una contratación personal.

## Mi arquitectura

```mermaid
flowchart TD
  A[Confirmo pregunta, producto, modalidad y criterios] --> B[Recuperación existente por prestación]
  B --> C[Extractor OpenAI o Gemini]
  C --> D[Valido esquema, identidad, unidad y literalidad]
  D -->|rechazo| R[Una reparación con el mismo contexto]
  R --> D
  D --> E[Matriz completa con estados explícitos]
  E --> F[Ventajas, limitaciones y pendientes]
  E --> G[Preferencias y requisitos]
  G --> H[Suma ponderada e intervalos]
  H --> I[Sensibilidad y explicación]
  E --> J[Gráficos y exportación del snapshot]
  I --> J
```

El bucle de reparación está acotado a un intento adicional; el esquema no representa una repetición indefinida. La validación literal no certifica el significado contractual: necesito contrastar condiciones y ámbito frente al documento.

## Cómo lo ejecuto

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-v4.txt
streamlit run streamlit_app_v4.py --server.address 127.0.0.1 --server.port 8504
```

Preparo previamente el corpus con los procedimientos existentes y compruebo sus hashes. El ejemplo A/B/C funciona sin API y aparece rotulado como sintético. No representa aseguradoras ni sirve para medir calidad documental.

Para un despliegue independiente utilizo `cloud_app_v4.py`, el manifiesto y transporte cifrado existentes, con secretos configurados en el servidor. No publico ni sustituyo el despliegue V3 automáticamente. El retorno a V3 consiste en conservar su entrypoint y versión, sin migraciones destructivas.

## Mis pruebas y evaluación

```bash
pip install -r requirements-test-v4.txt
python -m pytest tests -m 'not live'
python -m pytest tests/v4 --cov=src/v4 --cov-report=term-missing
```

Separo tres clases de evidencia:

- Las pruebas de código comprueban identidades, estados, fórmulas, restricciones, proveedores simulados, gráficos y recorridos de interfaz.
- El benchmark documental utiliza preguntas y referencias fijadas. Comparo proveedores sobre el mismo contexto recuperado, sin darles las páginas gold como instrucciones de búsqueda.
- El contraste semántico revisa significado, condiciones y alcance. No lo sustituyo por una coincidencia de estado o una cita resoluble.

He preparado 30 consultas de desarrollo en seis grupos y 60 reservadas para extracción V4 en doce grupos. Cada grupo reúne cinco paráfrasis de una prestación: no son observaciones independientes. Varias cláusulas ya eran conocidas en versiones anteriores. Declaro esa limitación y la ausencia de segundo anotador humano; no describo esta evaluación como ciega o externa.

Los objetivos de aceptación del 95 % documental y del 90 % de cobertura de código son criterios por comprobar, no resultados garantizados. Registro la evaluación y bloqueo una afirmación de release aprobada si falta evidencia o falla un criterio crítico. Las cantidades medidas quedan en `resultados_offline.json` y en los informes documentales identificados por ejecución.

## Bibliotecas y fuentes de diseño

Utilizo Pydantic para contratos, Streamlit para interfaz, Plotly para gráficos y ReportLab para exportación PDF. Reutilizo mi recuperación BM25 y mis controles del corpus. El método de suma ponderada es una extensión propia de decisión multicriterio; no lo presento como aprendizaje supervisado ni como una predicción de calidad del seguro.

He tomado los patrones de autoría, redes y aviso académico de mis componentes públicos: [KelseTS Cars, SiteFooter](https://github.com/AraceliFradejas/RTC-PROYECTO13-FULL-STACK-REACT/blob/main/frontend/src/shared/components/SiteFooter.jsx), [KelseTS Talks, Footer](https://github.com/AraceliFradejas/RTC-PROYECTO10-FULL-STACK-JAVASCRIPT/blob/main/frontend/src/components/Footer.jsx) y [KelseTS Maison, Layout](https://github.com/AraceliFradejas/BigSchool-TFM_KelseTSMaison/blob/main/frontend/src/app/Layout.jsx). Adapto su organización a un proyecto independiente, sin copiar una identidad comercial ni afirmar afiliación.

He consultado las tarifas públicas de [OpenAI](https://developers.openai.com/api/docs/models/gpt-6-luna) y [Gemini](https://ai.google.dev/gemini-api/docs/pricing) el 6 de diciembre de 2026. El benchmark reserva un máximo conservador antes de llamar y conserva el consumo conocido; si falta usage, no lo contabilizo como gratuito. Las estimaciones no sustituyen una factura del proveedor.

He desarrollado esta ampliación con asistencia de IA. Mantengo mi responsabilidad de comprensión y revisión personal. Los guiones, locuciones y materiales de preparación de Canva y Synthesia permanecen solo en local.
