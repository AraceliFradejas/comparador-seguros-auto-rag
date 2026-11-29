"""Descargo una revisión pública fija de E5 small ONNX para calcular embeddings en local."""
import argparse
from pathlib import Path


if __name__=='__main__':
    from huggingface_hub import snapshot_download
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--destino',type=Path,default=Path('data/index/modelos'))
    args=parser.parse_args()
    model=snapshot_download('Xenova/multilingual-e5-small',revision='761b726dd34fb83930e26aab4e9ac3899aa1fa78',
          cache_dir=str(args.destino),allow_patterns=['onnx/model_quantized.onnx','tokenizer.json',
          'tokenizer_config.json','config.json','special_tokens_map.json','README.md'])
    print(model)
