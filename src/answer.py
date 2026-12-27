import os
from dotenv import load_dotenv
from groq import Groq
from rerank import rerank

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def ask(rules, content):
    reply = client.chat.completions.create(
        model="openai/gpt-oss-120b", temperature=0,
        messages=[{"role": "system", "content": rules},
                  {"role": "user", "content": content}])
    text = reply.choices[0].message.content
    return text.replace("【", "[").replace("】", "]")

def answer(question, r):
    ids = r.hybrid_search(question, 10)
    texts = [r.chunks[i] for i in ids]
    top = rerank(question, texts, 3)
    top_ids = [ids[texts.index(t)] for t in top]
    context = "\n\n".join(f"[{n}] {t}" for n, t in enumerate(top, 1))
    rules = ("Answer only from the sources. Cite only as [1], [2] or [3]. "
             "If the answer is not there, say: I don't know.")
    return ask(rules, f"Sources:\n{context}\n\nQuestion: {question}"), top_ids