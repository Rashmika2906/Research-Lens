from sentence_transformers import CrossEncoder

model = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")

def rerank(question, chunks, top_k=3):
    pairs = [[question, chunk] for chunk in chunks]
    scores = model.predict(pairs)
    ranked = sorted(zip(scores, chunks), key=lambda x: x[0], reverse=True)
    return [chunk for score, chunk in ranked[:top_k]]

if __name__ == "__main__":
    question = "How do plants make food?"
    chunks = [
        "Bananas are rich in potassium.",
        "Photosynthesis lets plants turn sunlight into glucose.",
        "Plants are often kept indoors.",
    ]
    print(rerank(question, chunks, top_k=2))