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

# 3. score each strategy with three search methods
from retrieve import Retriever

for name, ch in strategies.items():
    r = Retriever(ch)
    print(f"\n===== {name} ({len(ch)} chunks) =====")
    for method in ["meaning_search", "keyword_search", "hybrid_search"]:
        hits = 0
        for item in questions:
            top3 = getattr(r, method)(item["question"], 3)
            found = any(item["keyword"].lower() in ch[i].lower() for i in top3)
            hits += found
            if not found:
                print("  MISS |", method, "|", item["question"])
        print(f"{method}: hit@3 = {hits}/{len(questions)}")