import sys, os, json
sys.path.append(os.path.join(os.path.dirname(__file__), "..", "src"))

from sentence_transformers import util
from utils import model, load_text, build_strategies

# 1. load the paper and build both strategies
strategies = build_strategies(load_text())
vectors = {name: model.encode(ch) for name, ch in strategies.items()}

# 2. load your questions
with open("eval/questions.json", encoding="utf-8") as f:
    questions = json.load(f)

from pypdf import PdfReader
from utils import clean_text

pages = []
for p in PdfReader("papers/paper1.pdf").pages:
    t = p.extract_text() or ""
    if t.strip():
        pages += build_strategies(clean_text(t))["Strategy 2 (sentences)"]
strategies["Page by page (app)"] = pages
# 3. score each strategy with four search methods
from retrieve import Retriever
from rerank import rerank

for name, ch in strategies.items():
    r = Retriever(ch)
    print(f"\n===== {name} ({len(ch)} chunks) =====")
    for method in ["meaning_search", "keyword_search", "hybrid_search", "hybrid_rerank"]:
        hits = 0
        for item in questions:
            if method == "hybrid_rerank":
                ids = r.hybrid_search(item["question"], 10)
                top3 = rerank(item["question"], [ch[i] for i in ids], 3)
            else:
                ids = getattr(r, method)(item["question"], 3)
                top3 = [ch[i] for i in ids]
            found = any(item["keyword"].lower() in text.lower() for text in top3)
            hits += found
            if not found:
                print("  MISS |", method, "|", item["question"])
        print(f"{method}: hit@3 = {hits}/{len(questions)}")