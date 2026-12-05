"""Compruebo el transporte del corpus sin llamadas ni credenciales."""
import hashlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from corpus_despliegue import restore

class CorpusDeploymentTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        (self.root / 'docs').mkdir()
        self.contents = {'paginas.jsonl': b'pages', 'fragmentos.jsonl': b'chunks'}
        (self.root / 'docs/preparacion_corpus_v1.json').write_text(json.dumps({
            'paginas_sha256': hashlib.sha256(b'pages').hexdigest(),
            'fragmentos_sha256': hashlib.sha256(b'chunks').hexdigest()}))

    def archive(self, contents=None):
        output = io.BytesIO()
        with zipfile.ZipFile(output, 'w') as archive:
            for name, value in (contents or self.contents).items():
                archive.writestr(name, value)
        return output.getvalue()

    def test_valid(self):
        payload = self.archive()
        restore(payload, hashlib.sha256(payload).hexdigest(), self.root)
        for name, data in self.contents.items():
            self.assertEqual((self.root / 'data/processed' / name).read_bytes(), data)

    def test_wrong_package_hash(self):
        with self.assertRaises(ValueError):
            restore(self.archive(), '0' * 64, self.root)
        self.assertFalse((self.root / 'data').exists())

    def test_wrong_content_preserves_existing_files(self):
        target = self.root / 'data/processed'
        target.mkdir(parents=True)
        (target / 'paginas.jsonl').write_bytes(b'existing')
        payload = self.archive(dict(self.contents, **{'fragmentos.jsonl': b'bad'}))
        with self.assertRaises(ValueError):
            restore(payload, hashlib.sha256(payload).hexdigest(), self.root)
        self.assertEqual((target / 'paginas.jsonl').read_bytes(), b'existing')

    def test_unexpected_path(self):
        payload = self.archive(dict(self.contents, **{'../escape': b'bad'}))
        with self.assertRaises(ValueError):
            restore(payload, hashlib.sha256(payload).hexdigest(), self.root)
        self.assertFalse((self.root / 'data').exists())

class EncryptedCorpusTests(unittest.TestCase):
    setUp = CorpusDeploymentTests.setUp
    archive = CorpusDeploymentTests.archive

    def encrypted_fixture(self):
        from cryptography.fernet import Fernet
        key = Fernet.generate_key()
        payload = self.archive()
        encrypted = Fernet(key).encrypt(payload)
        folder = self.root / 'deployment'
        folder.mkdir()
        (folder / 'corpus_v1.fernet').write_bytes(encrypted)
        (folder / 'corpus_manifest.json').write_text(json.dumps({
            'zip_sha256': hashlib.sha256(payload).hexdigest(),
            'encrypted_sha256': hashlib.sha256(encrypted).hexdigest()}))
        return key

    def test_decrypt_and_verify(self):
        from corpus_despliegue import prepare_encrypted
        key = self.encrypted_fixture()
        prepare_encrypted(key.decode(), self.root)
        self.assertEqual((self.root / 'data/processed/paginas.jsonl').read_bytes(), b'pages')

    def test_wrong_key(self):
        from cryptography.fernet import Fernet, InvalidToken
        from corpus_despliegue import prepare_encrypted
        self.encrypted_fixture()
        with self.assertRaises(InvalidToken):
            prepare_encrypted(Fernet.generate_key().decode(), self.root)
        self.assertFalse((self.root / 'data').exists())

    def test_tampered_transport(self):
        from corpus_despliegue import prepare_encrypted
        key = self.encrypted_fixture()
        p = self.root / 'deployment/corpus_v1.fernet'
        p.write_bytes(p.read_bytes() + b'x')
        with self.assertRaises(ValueError):
            prepare_encrypted(key.decode(), self.root)
        self.assertFalse((self.root / 'data').exists())

class ColumnCorpusTransportTests(unittest.TestCase):
    setUp = CorpusDeploymentTests.setUp
    archive = CorpusDeploymentTests.archive

    def test_layout_overlay_is_required_and_restored_when_registered(self):
        data=b'layout corrected by columns'
        (self.root/'docs/preparacion_lectura_columnas_v2.json').write_text(json.dumps({
            'lectura_columnas_sha256':hashlib.sha256(data).hexdigest()}))
        payload=self.archive(dict(self.contents,**{'lectura_columnas_v2.jsonl':data}))
        restore(payload,hashlib.sha256(payload).hexdigest(),self.root)
        self.assertEqual((self.root/'data/processed/lectura_columnas_v2.jsonl').read_bytes(),data)
