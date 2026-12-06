# Cómo preparo una URL pública para mi demostración

Soy Araceli Fradejas Muñoz. Preparo el despliegue en Streamlit Community Cloud desde mi repositorio `AraceliFradejas/comparador-seguros-auto-rag`, rama `main`, archivo principal `cloud_app.py` y Python 3.12. He publicado y comprobado mi aplicación el 5 de diciembre de 2026 en [mi URL pública](https://comparador-seguros-auto-araceli.streamlit.app). Registro capturas y alcance en `docs/evidencias/despliegue_2026_12_05/manifest.json`.

## Qué dejo preparado

Conservo `streamlit_app.py` como mi interfaz sencilla. Mi envoltorio `cloud_app.py` verifica el corpus y después abre esa misma interfaz. Instalo las dependencias con `requirements.txt`. No entreno modelos en el arranque ni necesito E5 o Qdrant para esta ruta BM25.

Genero el paquete con `python src/corpus_despliegue.py`: incluyo mis dos JSONL de V1 y el archivo `lectura_columnas_v2.jsonl`; compruebo sus hashes contra `docs/preparacion_corpus_v1.json` y `docs/preparacion_lectura_columnas_v2.json`. El ZIP queda en `results/`, fuera de GitHub. No contiene PDF, claves ni respuestas del test. Contiene texto contractual extraído: que su origen sea público no convierte su redistribución en libre.

Para este despliegue evito depender de un segundo almacenamiento: transporto el ZIP cifrado con Fernet en `deployment/corpus_v1.fernet`. Conservo la clave únicamente en `results/corpus_transport.key` y en Secrets, nunca en Git. Antes de extraer compruebo la integridad del cifrado, el hash del ZIP y los hashes de los tres JSONL. Este mecanismo protege el texto completo en tránsito por el repositorio; no sustituye la revisión de derechos ni la responsabilidad por los fragmentos que la aplicación muestra.

Puedo reconstruir el transporte con `python src/cifrar_corpus.py` después de preparar el corpus evaluado. La herramienta guarda su clave local sin imprimirla. Si pierdo o divulgo la clave, preparo una nueva versión y actualizo Secrets. Mantengo también la alternativa de URL HTTPS y SHA-256 para un almacenamiento controlado, pero no la necesito en esta configuración.

## Cómo publico desde mi cuenta

1. Accedo a Streamlit Community Cloud y conecto mi GitHub.
2. Elijo Create app, mi repositorio, `main` y `cloud_app.py`.
3. En Advanced settings selecciono Python 3.12 y copio como TOML los campos de `.streamlit/secrets.toml.example`, sustituyendo allí las claves de API y RAG_CORPUS_KEY reales. No copio mis secretos en GitHub ni en capturas.
4. Solicito un subdominio disponible, por ejemplo `comparador-seguros-auto-araceli.streamlit.app`. He asignado y comprobado ese nombre para esta aplicación.
5. Pulso Deploy. Compruebo una pregunta con fuente, una abstención y el comportamiento sin configuración. Verifico que las fuentes se abren y que los registros no exponen secretos.
6. Anoto URL, fecha, commit y captura de la ejecución remota en mi memoria. Conservo las capturas locales originales y añado las remotas con su procedencia.

Las claves del servidor pagan las consultas realizadas por los visitantes. Antes de compartir ampliamente fijo el presupuesto de mis proveedores y decido si mantengo la demo restringida a la evaluación. La ejecución local y el test no sustituyen la comprobación en Cloud.

## Cómo preservo mi corpus

Verifico SHA-256 del ZIP y de ambos archivos; rechazo nombres inesperados o duplicados y paquetes grandes. Valido todo antes de reemplazar archivos. Descifro con cryptography 47.0.0 y verifico la autenticidad con Fernet antes de abrir el ZIP. Si falla la preparación, detengo la interfaz y muestro un mensaje sin URL privada ni detalle de credenciales. Este transporte evita depender de que MAPFRE permita una descarga nueva, y evita incorporar texto completo en claro al repositorio.

## En qué documentación oficial me apoyo

[Streamlit: despliegue y selección de URL](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy)

[Streamlit: dependencias de la aplicación](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies)

[Streamlit: secretos en Community Cloud](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/secrets-management)

Consulto estas referencias el 5 de diciembre de 2026. Distingo mi preparación local del despliegue remoto comprobado y de las limitaciones funcionales que conservo en mi demo de asistencia en viaje.

[Cryptography: Fernet, cifrado autenticado y gestión de su clave](https://cryptography.io/en/latest/fernet/)

Para reconstruir V2 preparo antes la lectura con `python src/preparar_lectura_columnas.py --directorio-originales RUTA_PDF`. Conservo mi clave de transporte existente al regenerar el paquete. Tras actualizar código compruebo la versión efectiva y reinicio la aplicación si el proceso conserva módulos importados de la versión anterior; recargar la pestaña puede no bastar. No muestro Secrets en las capturas.


## Mi actualización V4

Mantengo la rama main y cloud_app.py como entrada de la app existente. Esa entrada prepara el mismo corpus verificado y abre streamlit_app_v4.py; requirements.txt incluye las dependencias de la nueva vista. No necesito copiar claves al repositorio ni crear otra app. La consulta histórica sigue disponible en streamlit_app.py. Si la reconstrucción automática de Cloud falla, consulto el registro del despliegue y verifico requisitos, versión de Python y Secrets; no afirmo que el push por sí solo pruebe el funcionamiento público.
