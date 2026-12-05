# Cómo transporto mi corpus

Soy Araceli Fradejas Muñoz. Conservo aquí exclusivamente un paquete cifrado Fernet y su registro de hashes. No incluyo PDF, claves ni texto contractual completo en claro. Mi aplicación obtiene la clave desde Secrets, descifra en el servidor y verifica los dos JSONL base contra `docs/preparacion_corpus_v1.json` y la lectura por columnas de V2 contra `docs/preparacion_lectura_columnas_v2.json`.

Documento la preparación en [mi guía de publicación](../docs/publicacion_streamlit.md). El cifrado no convierte el contenido en una obra libre ni autoriza a redistribuirlo; mantengo su uso académico limitado y su procedencia pública.
