import io
import streamlit as st
from pypdf import PdfReader

st.set_page_config(page_title="Research Lens", page_icon="🔎")
st.markdown("""<style>
.stApp {background:radial-gradient(circle at top right,#B7A89A,#E8DCC6 55%);}
.hero {background:#722F37;border-radius:28px;padding:30px 20px;text-align:center;
 box-shadow:0 14px 30px #722F3755;margin-bottom:18px;}
.hero h1,.hero p {color:#E8DCC6;margin:0;}
.stButton button {border-radius:30px;border:2px solid #722F37;transition:.25s;}
.stButton button:hover {background:#722F37;color:#E8DCC6;transform:translateY(-3px);}
</style>
<div class="hero"><h1>✦ Research Lens</h1>
<p>Drop any research paper. Get answers with receipts.</p></div>""",
unsafe_allow_html=True)
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,700;1,700&display=swap');
.hero {background:linear-gradient(135deg,#722F37,#4a1c23,#8d4650,#722F37);
background-size:300% 300%;animation:flow 8s ease infinite;padding:55px 20px;}
.hero h1 {font-family:'Playfair Display',serif;font-size:3.2rem;}
.deco {position:fixed;color:#722F37;opacity:.3;font-size:3rem;pointer-events:none;animation:float 6s ease-in-out infinite;}
.ticker {overflow:hidden;white-space:nowrap;background:#B7A89A;border-radius:30px;padding:8px;margin-bottom:18px;}
.ticker span {display:inline-block;color:#3B1F22;animation:slide 16s linear infinite;}
.cards {display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:14px;margin:20px 0;}
.card {background:#F6EFE1;border:2px solid #B7A89A;border-radius:22px;padding:20px;text-align:center;color:#3B1F22;transition:.3s;}
.card:hover {transform:translateY(-8px) rotate(-1deg);border-color:#722F37;box-shadow:0 12px 24px #722F3740;}
.card div {font-size:2.4rem;}
[data-testid="stFileUploader"] section {border:2px dashed #722F37;border-radius:22px;background:#F6EFE1;}
.stTabs [data-baseweb="tab"] {font-size:1.1rem;font-weight:700;}
@keyframes flow {50% {background-position:100% 50%;}}
@keyframes float {50% {transform:translateY(-22px) rotate(25deg);}}
@keyframes slide {from {transform:translateX(60%);} to {transform:translateX(-100%);}}
</style>
<span class="deco" style="top:18%;left:6%">✦</span>
<span class="deco" style="top:35%;right:7%">☾</span>
<span class="deco" style="bottom:14%;left:9%">🍂</span>
<span class="deco" style="bottom:22%;right:10%">✧</span>
<div class="ticker"><span>✦ Upload ✦ Ask ✦ Fact check ✦ Face the viva ✦ Every answer shows its page ✦</span></div>""",
unsafe_allow_html=True)

@st.cache_resource(show_spinner="📖 Reading the paper...", max_entries=3)
def load(data):
    from utils import clean_text, build_strategies
    from retrieve import Retriever
    chunks, pages = [], []
    for number, page in enumerate(PdfReader(io.BytesIO(data)).pages, 1):
        text = page.extract_text() or ""
        if text.strip():
            found = build_strategies(clean_text(text))["Strategy 2 (sentences)"]
            chunks += found
            pages += [number] * len(found)
    if not chunks:
        return None
    r = Retriever(chunks)
    r.pages = pages
    return r

@st.cache_data(show_spinner="✨ Thinking of questions...")
def starters(data):
    from answer import ask
    text = "\n".join(load(data).chunks[:8])
    reply = ask("Write 3 short questions this paper answers. "
                "One per line, no numbering.", text)
    return [q.strip() for q in reply.splitlines() if q.strip()][:3]

@st.cache_data(show_spinner="📌 Summarising...")
def snapshot(data):
    from answer import ask
    r = load(data)
    extra = r.hybrid_search("limitations, drawbacks and future work", 5)
    text = "\n".join(r.chunks[:6] + [r.chunks[i] for i in extra])
    return ask("Using only this text, give Problem, Method, Result and "
               "Limitation as separate paragraphs. Use only limitations or "
               "future work the authors state, else write 'Not clearly stated'.", text)
@st.cache_data(show_spinner="☕ Brewing your answer...")
def cached_answer(data, question):
    from answer import answer
    return answer(question, load(data))

def reset():
    st.session_state.q = ""
    st.session_state.pop("viva", None)
def pick(q):
    st.session_state.q = q

pdf = st.file_uploader("📄 Upload your paper", type="pdf", on_change=reset)
st.caption("Based on selected parts of the paper.")
if not pdf:
    st.markdown("""<div class="cards">
<div class="card"><div>💬</div><b>Ask</b><br>Answers with page numbers</div>
<div class="card"><div>📌</div><b>Snapshot</b><br>The paper at a glance</div>
<div class="card"><div>🕵️</div><b>Fact check</b><br>Test any claim</div>
<div class="card"><div>🎤</div><b>Viva mode</b><br>Get quizzed and graded</div>
</div>""", unsafe_allow_html=True)
    st.stop()
data = pdf.getvalue()
r = load(data)
if r is None:
    st.error("No readable text. This PDF may be a scan.")
    st.stop()

if st.toggle("📌 Paper snapshot"):
    st.info(snapshot(data))
    st.caption("Based on the opening and closing parts only.")

for q in starters(data):
    st.button(q, on_click=pick, args=(q,), use_container_width=True)

question = st.text_input("Your question", key="q")
if question:
    text, ids = cached_answer(data, question)
    with st.container(border=True):
        st.markdown(text)
    if "[" in text:
        meaning = r.meaning_search(question, 10)
        keyword = r.keyword_search(question, 10)
        for n, i in enumerate(ids, 1):
            with st.expander(f"Source [{n}] · page {r.pages[i]}"):
                how = [name for name, found in
                       [("🧠 meaning", meaning), ("🔤 keyword", keyword)]
                       if i in found]
                st.caption("Search X-ray: found by " + " + ".join(how))
                st.write(r.chunks[i])
        notes = f"Q: {question}\n\nA: {text}\n\n" + "\n\n".join(
            f"[{n}] page {r.pages[i]}: {r.chunks[i]}" for n, i in enumerate(ids, 1))
        st.download_button("⬇️ Save notes", notes, "notes.txt")
def evidence(query):
    from rerank import rerank
    ids = r.hybrid_search(query, 10)
    texts = [r.chunks[i] for i in ids]
    return "\n\n".join(f"(page {r.pages[ids[texts.index(t)]]}) {t}"
                       for t in rerank(query, texts, 3))

st.divider()
check, viva = st.tabs(["🕵️ Fact check", "🎤 Viva mode"])

with check:
    claim = st.text_input("Paste a claim about this paper")
    if st.button("Check it") and claim:
        from answer import ask
        proof = evidence(claim)
        st.markdown(ask("Judge the claim using only the sources. Start with "
            "SUPPORTED, CONTRADICTED or NOT FOUND, then give a short reason "
            "with the page.", f"Sources:\n{proof}\n\nClaim: {claim}"))
        with st.expander("Proof"):
            st.write(proof)

with viva:
    if st.button("🎲 Ask me a question"):
        import random
        from answer import ask
        i = random.randrange(max(1, int(len(r.chunks) * 0.7)))
        part = "\n".join(r.chunks[i:i + 3])
        q = ask("Write one viva question answerable from this text. "
                "Return only the question.", part)
        st.session_state.viva = (q, part)
        st.session_state.pop("mine", None)
    if "viva" in st.session_state:
        q, part = st.session_state.viva
        st.info(q)
        mine = st.text_area("Your answer", key="mine")
        if st.button("Grade me") and mine:
            from answer import ask
            result = ask("Grade the answer using only the text. Start with a "
                "score like 7/10, then what was right and what was missed.",
                f"Text: {part}\nQuestion: {q}\nAnswer: {mine}")
            st.markdown(result)
            import re
            m = re.search(r"(\d+)\s*/\s*10", result)
            if m and int(m.group(1)) >= 8:
                st.balloons()