"""Transporto mi corpus evaluado sin incorporar PDF ni credenciales al paquete."""
import hashlib
import io
import json
from pathlib import Path
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]
LIMIT = 20 * 1024 * 1024

def expected(root=ROOT):
    meta = json.loads((root / "docs/preparacion_corpus_v1.json").read_text())
    hashes={"paginas.jsonl": meta["paginas_sha256"], "fragmentos.jsonl": meta["fragmentos_sha256"]}
    layout=root/'docs/preparacion_lectura_columnas_v2.json'
    if layout.exists():hashes['lectura_columnas_v2.jsonl']=json.loads(layout.read_text())['lectura_columnas_sha256']
    return hashes

def restore(payload, sha256, root=ROOT):
    if len(payload) > LIMIT or hashlib.sha256(payload).hexdigest() != sha256:
        raise ValueError("El paquete no coincide con su SHA-256 o excede el límite.")
    hashes = expected(root)
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        if sorted(archive.namelist()) != sorted(hashes):
            raise ValueError("El paquete contiene nombres inesperados o duplicados.")
        contents = {}
        for name, digest in hashes.items():
            if archive.getinfo(name).file_size > LIMIT:
                raise ValueError("El contenido excede el límite.")
            data = archive.read(name)
            if hashlib.sha256(data).hexdigest() != digest:
                raise ValueError("El corpus no coincide con mi versión evaluada.")
            contents[name] = data
    target = root / "data/processed"
    target.mkdir(parents=True, exist_ok=True)
    for name, data in contents.items():
        temporary = target / (name + ".tmp")
        temporary.write_bytes(data)
        temporary.replace(target / name)

def prepare(url, sha256, root=ROOT):
    hashes = expected(root)
    if all((root / "data/processed" / n).exists() and hashlib.sha256((root / "data/processed" / n).read_bytes()).hexdigest() == h for n,h in hashes.items()):
        return
    if not url.startswith("https://"):
        raise ValueError("Necesito una URL HTTPS para mi corpus.")
    with urllib.request.urlopen(url, timeout=45) as response:
        payload = response.read(LIMIT + 1)
    restore(payload, sha256, root)

def prepare_encrypted(key, root=ROOT):
    """Descifro mi paquete de transporte; mantengo la clave fuera del repositorio."""
    from cryptography.fernet import Fernet
    hashes = expected(root)
    if all((root / "data/processed" / n).exists() and hashlib.sha256((root / "data/processed" / n).read_bytes()).hexdigest() == h for n,h in hashes.items()):
        return
    manifest = json.loads((root / "deployment/corpus_manifest.json").read_text())
    encrypted = (root / "deployment/corpus_v1.fernet").read_bytes()
    if len(encrypted) > LIMIT or hashlib.sha256(encrypted).hexdigest() != manifest["encrypted_sha256"]:
        raise ValueError("El transporte cifrado no coincide con su registro.")
    payload = Fernet(key.encode()).decrypt(encrypted)
    restore(payload, manifest["zip_sha256"], root)


def pack(root=ROOT):
    target = root / "results/corpus_despliegue_v1.zip"
    target.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, digest in expected(root).items():
            data = (root / "data/processed" / name).read_bytes()
            if hashlib.sha256(data).hexdigest() != digest:
                raise ValueError("Mi corpus local difiere del evaluado.")
            archive.writestr(name, data)
    return target, hashlib.sha256(target.read_bytes()).hexdigest()

if __name__ == "__main__":
    path, digest = pack()
    print(path)
    print("RAG_CORPUS_SHA256=" + digest)
