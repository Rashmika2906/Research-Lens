import faiss
from utils import model

def build_index(chunks):
    vectors = model.encode(chunks, normalize_embeddings=True)
    index = faiss.IndexFlatIP(vectors.shape[1])
    index.add(vectors)
    return index

def search(index, question, k=3):
    q = model.encode([question], normalize_embeddings=True)
    scores, ids = index.search(q, min(k, index.ntotal))
    return ids[0].tolist()