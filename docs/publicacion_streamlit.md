# Cómo preparo una URL pública para mi demostración

Soy Araceli Fradejas Muñoz. Preparo el despliegue en Streamlit Community Cloud desde mi repositorio `AraceliFradejas/comparador-seguros-auto-rag`, rama `main`, archivo principal `cloud_app.py` y Python 3.12. No afirmo haber publicado todavía la aplicación ni haber reservado una URL.

## Qué dejo preparado

Conservo `streamlit_app.py` como interfaz evaluada. Mi envoltorio `cloud_app.py` verifica el corpus y después abre esa misma interfaz. Instalo las dependencias con `requirements.txt`. No entreno modelos en el arranque ni necesito E5 o Qdrant para esta ruta BM25.

Genero el paquete con `python src/corpus_despliegue.py`: incluyo únicamente mis dos JSONL evaluados y compruebo sus hashes contra `docs/preparacion_corpus_v1.json`. El ZIP queda en `results/`, fuera de GitHub. No contiene PDF, claves ni respuestas del test. Contiene texto contractual extraído: que su origen sea público no convierte su redistribución en libre.

Antes de publicar necesito alojar ese ZIP en almacenamiento que controle, con descarga HTTPS directa accesible para el servidor. Mantengo la URL o firma en Secrets, nunca en el repositorio. Debo renovar una URL firmada si caduca; una página de vista previa de Drive no equivale a una descarga directa. Mantengo el almacenamiento privado y reviso los derechos de uso del contenido. No subo automáticamente los textos completos al repositorio público.

## Cómo publico desde mi cuenta

1. Accedo a Streamlit Community Cloud y conecto mi GitHub.
2. Elijo Create app, mi repositorio, `main` y `cloud_app.py`.
3. En Advanced settings selecciono Python 3.12 y copio como TOML los campos de `.streamlit/secrets.toml.example`, sustituyendo allí las claves, URL y SHA-256 reales. No copio mis secretos en GitHub ni en capturas.
4. Solicito un subdominio disponible, por ejemplo `comparador-seguros-auto-araceli.streamlit.app`. Ese nombre es una propuesta, no una URL ya publicada.
5. Pulso Deploy. Compruebo una pregunta con fuente, una abstención y el comportamiento sin configuración. Verifico que las fuentes se abren y que los registros no exponen secretos.
6. Anoto URL, fecha, commit y captura de la ejecución remota en mi memoria. Hasta entonces mis capturas actuales prueban la ejecución local.

Las claves del servidor pagan las consultas realizadas por los visitantes. Antes de compartir ampliamente fijo el presupuesto de mis proveedores y decido si mantengo la demo restringida a la evaluación. La ejecución local y el test no sustituyen la comprobación en Cloud.

## Cómo preservo mi corpus

Verifico SHA-256 del ZIP y de ambos archivos; rechazo nombres inesperados o duplicados y paquetes grandes. Valido todo antes de reemplazar archivos. Si falla la preparación, detengo la interfaz y muestro un mensaje sin URL privada ni detalle de credenciales. Este transporte evita depender de que MAPFRE permita una descarga nueva, pero no elimina los requisitos de acceso al almacenamiento.

## En qué documentación oficial me apoyo

[Streamlit: despliegue y selección de URL](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy)

[Streamlit: dependencias de la aplicación](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies)

[Streamlit: secretos en Community Cloud](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/secrets-management)

Consulto estas referencias el 5 de diciembre de 2026. Distingo mi preparación local de la publicación y prueba remota pendientes.
