from typing import List, Dict
import os, json
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
from ..settings import settings

_model = None
_index = None
_meta: List[Dict] = []

def _load_model():
    global _model
    if _model is None:
        _model = SentenceTransformer(settings.EMBEDDING_MODEL)
    return _model

def _load_index():
    global _index, _meta
    if _index is not None:
        return _index
    index_path = os.path.join(settings.INDEX_PATH, "index.faiss")
    meta_path = os.path.join(settings.INDEX_PATH, "meta.json")
    if not (os.path.exists(index_path) and os.path.exists(meta_path)):
        # empty index
        _index = faiss.IndexFlatL2(384)
        _meta = []
        return _index
    _index = faiss.read_index(index_path)
    with open(meta_path, "r", encoding="utf-8") as f:
        _meta = json.load(f)
    return _index

def search(query: str, k: int = 4) -> List[Dict]:
    model = _load_model()
    index = _load_index()
    if index.ntotal == 0:
        return []
    q_emb = model.encode([query])
    D, I = index.search(np.array(q_emb).astype('float32'), k)
    out = []
    for idx in I[0]:
        if idx < 0 or idx >= len(_meta): 
            continue
        out.append(_meta[idx])
    return out
