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

# 3. score each strategy with hit@3
for name, ch in strategies.items():
    hits = 0
    print(f"\n===== {name} ({len(ch)} chunks) =====")
    for item in questions:
        q_vec = model.encode(item["question"])
        scores = util.cos_sim(q_vec, vectors[name])[0]
        top3 = scores.topk(3).indices.tolist()
        found = any(item["keyword"].lower() in ch[i].lower() for i in top3)
        hits += found
        print("HIT " if found else "MISS", "|", item["question"])
    print(f"hit@3 = {hits}/{len(questions)}")