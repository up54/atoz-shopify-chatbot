# Build FAISS index from data/*
import os, csv, json
import numpy as np
from sentence_transformers import SentenceTransformer
import faiss
from backend.settings import settings

def iter_rows():
    # FAQs
    fpath = os.path.join(settings.DATA_DIR, 'faqs.csv')
    with open(fpath, newline='', encoding='utf-8') as f:
        r = csv.DictReader(f)
        for row in r:
            yield { 'text': f"Q: {row['question']}\nA: {row['answer']}", 'source': row.get('source','faqs.csv') }
    # Catalog
    cpath = os.path.join(settings.DATA_DIR, 'catalog.csv')
    with open(cpath, newline='', encoding='utf-8') as f:
        r = csv.DictReader(f)
        for row in r:
            txt = f"SKU {row['sku']} - {row['name']}\nCategory: {row['category']}\nPrice: ₹{row['price']}\nWarranty: {row['warranty']}\nStock: {row['stock']}"
            yield { 'text': txt, 'source': row.get('source','catalog.csv') }
    # Policies
    ppath = os.path.join(settings.DATA_DIR, 'policies.md')
    with open(ppath, 'r', encoding='utf-8') as f:
        content = f.read()
        for i, chunk_start in enumerate(range(0, len(content), 500)):
            chunk = content[chunk_start: chunk_start + 500]
            yield { 'text': chunk, 'source': 'policies.md' }

def main():
    os.makedirs(settings.INDEX_PATH, exist_ok=True)
    model = SentenceTransformer(settings.EMBEDDING_MODEL)
    docs = list(iter_rows())
    if not docs:
        print('No documents found.')
        return
    embs = model.encode([d['text'] for d in docs])
    embs = np.array(embs).astype('float32')
    index = faiss.IndexFlatL2(embs.shape[1])
    index.add(embs)
    faiss.write_index(index, os.path.join(settings.INDEX_PATH, 'index.faiss'))
    with open(os.path.join(settings.INDEX_PATH, 'meta.json'), 'w', encoding='utf-8') as f:
        json.dump(docs, f, ensure_ascii=False, indent=2)
    print(f'Indexed {len(docs)} chunks → {settings.INDEX_PATH}')

if __name__ == '__main__':
    main()
