"""Calculo embeddings locales y conservo mis índices PDF y multiformato por separado."""
import argparse
import hashlib
import json
from pathlib import Path
import uuid
from recuperacion import ROOT, fragment_page

FILES = ['onnx/model_quantized.onnx','tokenizer.json','tokenizer_config.json','config.json','special_tokens_map.json']
COLLECTIONS = {'pdf':'pdf_e5_v1', 'multiformato':'multiformato_e5_v1'}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rrf(rankings, constant=60, limit=5):
    if constant <= 0 or limit <= 0:
        raise ValueError('Necesito constante y límite positivos')
    scores, records = {}, {}
    for ranking in rankings:
        seen = set()
        for rank, item in enumerate(ranking, 1):
            key = item['chunk_id']
            if key in seen:
                continue
            seen.add(key)
            scores[key] = scores.get(key, 0.) + 1 / (constant + rank)
            records[key] = item
    return [dict(records[k], score=scores[k]) for k in sorted(scores, key=lambda k:(-scores[k], k))[:limit]]


def create_model(path):
    from fastembed import TextEmbedding
    from fastembed.common.model_description import PoolingType, ModelSource
    alias = 'tfm/e5-small-onnx-q'
    if alias not in {r['model'] for r in TextEmbedding.list_supported_models()}:
        TextEmbedding.add_custom_model(alias, pooling=PoolingType.MEAN, normalization=True,
            sources=ModelSource(hf='Xenova/multilingual-e5-small'),dim=384,model_file='onnx/model_quantized.onnx')
    return TextEmbedding(alias, specific_model_path=str(path.resolve()),local_files_only=True,
                         cache_dir=str(ROOT/'data/index/model_cache'),threads=4,providers=['CPUExecutionProvider'])


def get_chunks(kind):
    if kind == 'pdf':
        return [json.loads(line) for line in (ROOT/'data/processed/fragmentos.jsonl').read_text().splitlines()]
    rows = [json.loads(line) for line in (ROOT/'data/processed/multiformato_v1.jsonl').read_text().splitlines()]
    chunks = []
    for record in rows:
        for i, text in enumerate(fragment_page(record['text']), 1):
            key = f"multi:{record['kind']}:{record['document_id']}:{record['page_pdf']}:{i}"
            chunks.append(dict(record, chunk_id=key,text=text))
    return chunks


def build(model_path):
    import numpy as np
    from qdrant_client import QdrantClient, models
    config = json.loads((ROOT/'docs/protocolo_vectorial_v1.json').read_text())
    model = create_model(model_path)
    db_dir = ROOT/'data/index/qdrant_e5_v1'
    db_dir.mkdir(parents=True,exist_ok=True)
    client = QdrantClient(path=str(db_dir))
    report = {'modelo_original':config['modelo_original'],'exportacion_onnx':config['exportacion_onnx'],
              'revision_modelo':config['revision_modelo'],'archivos_modelo_sha256':{name:sha(model_path/name) for name in FILES},
              'protocolo_sha256':sha(ROOT/'docs/protocolo_vectorial_v1.json'),'indices':{},'generacion_LLM':False}
    # Desactivo temporalmente el truncamiento solo para medir longitudes; lo restauro antes de inferencia.
    tokenizer = model.model.tokenizer
    for kind, collection in COLLECTIONS.items():
        chunks = get_chunks(kind)
        texts = ['passage: '+c['text'] for c in chunks]
        tokenizer.no_truncation()
        lengths = [sum(e.attention_mask) for e in tokenizer.encode_batch(texts)]
        tokenizer.enable_truncation(max_length=512, direction='right')
        print(f'Calculo {kind}: {len(chunks)} fragmentos',flush=True)
        vectors = np.asarray(list(model.embed(texts,batch_size=16)),dtype=np.float32)
        if vectors.shape != (len(chunks),384) or not np.isfinite(vectors).all():
            raise ValueError('No encuentro embeddings válidos')
        if not np.allclose(np.linalg.norm(vectors,axis=1),1,atol=1e-4):
            raise ValueError('No encuentro normalización L2')
        if client.collection_exists(collection):
            client.delete_collection(collection)
        client.create_collection(collection,vectors_config=models.VectorParams(size=384,distance=models.Distance.COSINE))
        for start in range(0,len(chunks),100):
            client.upsert(collection,points=[models.PointStruct(id=str(uuid.uuid5(uuid.NAMESPACE_URL,c['chunk_id'])),
                          vector=v.tolist(),payload=c) for c,v in zip(chunks[start:start+100],vectors[start:start+100])])
        vector_path=ROOT/f'data/index/embeddings_{kind}_v1.npy'
        np.save(vector_path,vectors)
        report['indices'][kind]={'collection':collection,'fragmentos':len(chunks),'dimension':384,
            'fragmentos_truncados':sum(n>512 for n in lengths),'tokens_maximos_sin_truncar':max(lengths),
            'sha256_vectores':sha(vector_path),
            'sha256_entrada':sha(ROOT/('data/processed/fragmentos.jsonl' if kind=='pdf' else 'data/processed/multiformato_v1.jsonl'))}
    client.close()
    (ROOT/'docs/indice_vectorial_v1.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(report['indices'],ensure_ascii=False,indent=2))


class VectorSearch:
    def __init__(self,model_path):
        from qdrant_client import QdrantClient
        self.model=create_model(model_path)
        self.client=QdrantClient(path=str(ROOT/'data/index/qdrant_e5_v1'))
        report=json.loads((ROOT/'docs/indice_vectorial_v1.json').read_text())
        if report['protocolo_sha256']!=sha(ROOT/'docs/protocolo_vectorial_v1.json'):
            raise ValueError('Necesito reconstruir el índice con el protocolo actual')
        for name,digest in report['archivos_modelo_sha256'].items():
            if sha(model_path/name)!=digest:raise ValueError('Modelo distinto al indexado')
        for kind,source in [('pdf','fragmentos.jsonl'),('multiformato','multiformato_v1.jsonl')]:
            if sha(ROOT/'data/processed'/source)!=report['indices'][kind]['sha256_entrada']:
                raise ValueError('Corpus distinto al indexado')

    def encode_queries(self,queries):
        return list(self.model.embed(['query: '+q for q in queries],batch_size=16))

    def search_vector(self,vector,kind='pdf',document_id=None,limit=20):
        from qdrant_client import models
        query_filter = models.Filter(must=[models.FieldCondition(key='document_id',match=models.MatchValue(value=document_id))]) if document_id else None
        hits=self.client.query_points(COLLECTIONS[kind],query=vector.tolist(),query_filter=query_filter,limit=limit,with_payload=True).points
        return sorted([dict(h.payload,score=float(h.score)) for h in hits],key=lambda r:(-r['score'],r['chunk_id']))

    def close(self):
        self.client.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--modelo-local',type=Path,required=True)
    parser.add_argument('--pregunta')
    parser.add_argument('--corpus',choices=list(COLLECTIONS),default='pdf')
    parser.add_argument('--documento')
    args=parser.parse_args()
    if not args.pregunta:build(args.modelo_local)
    else:
        index=VectorSearch(args.modelo_local)
        try:print(json.dumps(index.search_vector(index.encode_queries([args.pregunta])[0],args.corpus,args.documento,5),ensure_ascii=False,indent=2))
        finally:index.close()
