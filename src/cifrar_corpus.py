"""Preparo mi transporte cifrado; nunca imprimo ni versiono su clave."""
import hashlib
import json
from pathlib import Path
from cryptography.fernet import Fernet
from corpus_despliegue import ROOT, pack


def main():
    path, digest = pack()
    target = ROOT / 'deployment'
    target.mkdir(exist_ok=True)
    key_path = ROOT / 'results/corpus_transport.key'
    key = key_path.read_bytes() if key_path.exists() else Fernet.generate_key()
    key_path.write_bytes(key)
    key_path.chmod(0o600)
    encrypted = Fernet(key).encrypt(path.read_bytes())
    (target / 'corpus_v1.fernet').write_bytes(encrypted)
    manifest = {
        'autora': 'Araceli Fradejas Muñoz',
        'metodo': 'Fernet mediante cryptography; clave separada en Secrets',
        'encrypted_sha256': hashlib.sha256(encrypted).hexdigest(),
        'zip_sha256': digest,
        'fuentes': 'Mis dos JSONL de información pública, identificados en docs/preparacion_corpus_v1.json',
        'contiene_pdf': False,
        'contiene_credenciales': False,
    }
    (target / 'corpus_manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
    print('Preparo deployment/corpus_v1.fernet y su registro. Conservo la clave únicamente en results/corpus_transport.key.')


if __name__ == '__main__':
    main()
