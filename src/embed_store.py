import json
import numpy as np
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer, util

# 1. Load the paper's text
reader = PdfReader("papers/paper1.pdf")
full_text = ""
for page in reader.pages:
    full_text += page.extract_text() or ""

# 2. Chunk (Strategy 1: size 500, step 400)
chunk_size = 500
step = 400
chunks = []
for start in range(0, len(full_text), step):
    chunks.append(full_text[start:start + chunk_size])
print("chunks:", len(chunks))

# 3. Embed every chunk
model = SentenceTransformer("all-MiniLM-L6-v2")
vectors = model.encode(chunks, show_progress_bar=True)
print("vectors shape:", vectors.shape)

# 4. Save vectors and the matching text
np.save("data/vectors.npy", vectors)
with open("data/chunks.json", "w", encoding="utf-8") as f:
    json.dump(chunks, f, ensure_ascii=False, indent=2)

# 5. Ask a question and find the closest chunks
question = "What is the main contribution of this paper?"
q_vec = model.encode(question)
scores = util.cos_sim(q_vec, vectors)[0]
top = scores.topk(3)

for score, idx in zip(top.values, top.indices):
    i = int(idx)
    print(f"\nChunk {i} | score {score:.3f}")
    print(chunks[i])