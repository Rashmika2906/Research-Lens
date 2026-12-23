import re
import numpy as np
from rank_bm25 import BM25Okapi
from sentence_transformers import util
from utils import model

def tokenize(text):
    # lowercase words and numbers; keeps 97.26 and pqtr-strokenet as single tokens
    return re.findall(r"[a-z0-9][a-z0-9.\-]*[a-z0-9]|[a-z0-9]", text.lower())

class Retriever:
    def __init__(self, chunks):
        self.chunks = chunks
        self.vectors = model.encode(chunks)                       # meaning index
        self.bm25 = BM25Okapi([tokenize(c) for c in chunks])      # keyword index

    def meaning_search(self, question, k=3):
        scores = util.cos_sim(model.encode(question), self.vectors)[0]
        return scores.topk(k).indices.tolist()

    def keyword_search(self, question, k=3):
        scores = self.bm25.get_scores(tokenize(question))
        return np.argsort(scores)[::-1][:k].tolist()

    def hybrid_search(self, question, k=3, rrf_k=60):
        # Reciprocal Rank Fusion: reward chunks that rank high in either list
        n = len(self.chunks)
        meaning = self.meaning_search(question, n)
        keyword = self.keyword_search(question, n)
        fused = {}
        for ranking in (meaning, keyword):
            for rank, idx in enumerate(ranking):
                fused[idx] = fused.get(idx, 0) + 1 / (rrf_k + rank + 1)
        return sorted(fused, key=fused.get, reverse=True)[:k]