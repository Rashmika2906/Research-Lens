import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), "..", "src"))
from utils import load_text, chunk_fixed, chunk_sentences, is_junk

text = load_text()
print("97.26 in cleaned text:", "97.26" in text)
print("dubious results in cleaned text:", "dubious results" in text)

for name, chunker in [("S1", chunk_fixed), ("S2", chunk_sentences)]:
    for kw in ["97.26", "dubious results"]:
        found = [(i, is_junk(c)) for i, c in enumerate(chunker(text)) if kw in c]
        print(name, kw, "-> (chunk, removed_as_junk):", found)
from retrieve import Retriever
ch = chunk_sentences(text)
ch = [c for c in ch if not is_junk(c)]
r = Retriever(ch)
q = "What accuracy does PQTR-StrokeNet achieve?"
for i in r.hybrid_search(q, 3):
    print("\n--- chunk", i, "---")
    print(ch[i][:300])