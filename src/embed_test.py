from sentence_transformers import SentenceTransformer, util

model = SentenceTransformer("all-MiniLM-L6-v2")

sentences = [
    "The model achieves high accuracy on the test set.",
    "Our classifier performs very well on unseen data.",
    "I ate a banana for breakfast.",
]

vectors = model.encode(sentences)
print(vectors.shape)

print(util.cos_sim(vectors[0], vectors[1]))
print(util.cos_sim(vectors[0], vectors[2]))