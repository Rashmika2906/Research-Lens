import os
from dotenv import load_dotenv
from groq import Groq
from utils import load_text, build_strategies
from retrieve import Retriever
from rerank import rerank

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

chunks = build_strategies(load_text())["Strategy 2 (sentences)"]
retriever = Retriever(chunks)

def answer(question):
    ids = retriever.hybrid_search(question, 10)
    top = rerank(question, [chunks[i] for i in ids], 3)
    context = "\n\n".join(f"[{n}] {text}" for n, text in enumerate(top, 1))
    rules = ("Answer only from the sources. Cite them only as [1], [2] or [3], "
             "with no line numbers or other symbols. "
             "If the answer is not there, say: I don't know.")
    reply = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        temperature=0,
        messages=[
            {"role": "system", "content": rules},
            {"role": "user", "content": f"Sources:\n{context}\n\nQuestion: {question}"},
        ],
    )
    return reply.choices[0].message.content, top

if __name__ == "__main__":
    text, sources = answer(input("Ask: "))
    print(text)
    if "[" in text:
        for n, s in enumerate(sources, 1):
            print(f"\n[{n}] {s}")