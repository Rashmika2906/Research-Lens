import re
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer

# ---------- load the model once ----------
model = SentenceTransformer("all-MiniLM-L6-v2")

# ---------- read and clean the PDF ----------
def load_text(path="papers/paper1.pdf"):
    reader = PdfReader(path)
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    return clean_text(text)

def clean_text(text):
    text = re.sub(r"(\w)-\n(?=[a-z])", r"\1", text)    # rejoin words split at line end
    text = re.sub(r"979-\d-\d{4}-\d{4}-\d/\d{2}/\$\d+\.\d{2}\s*©\d{4}\s*IEEE", "", text)  # page footer
    text = re.sub(r"\s*\n\s*", " ", text)               # new lines become spaces
    text = re.sub(r"\s{2,}", " ", text)                 # many spaces become one
    return text.strip()

# ---------- Strategy 1: fixed size with overlap ----------
def chunk_fixed(text, size=500, step=400):
    chunks = []
    for start in range(0, len(text), step):
        chunks.append(text[start:start + size])
    return chunks

# ---------- Strategy 2: sentence based ----------
def chunk_sentences(text, max_size=500, min_size=100):
    sentences = re.split(r"(?<=[.!?])\s+", text)

    safe = []
    for s in sentences:
        while len(s) > max_size:
            safe.append(s[:max_size])
            s = s[max_size:]
        safe.append(s)

    chunks = []
    current = ""
    for s in safe:
        if len(current) + len(s) <= max_size:
            current += s + " "
        else:
            chunks.append(current.strip())
            current = s + " "
    if current:
        chunks.append(current.strip())

    merged = []
    for c in chunks:
        if merged and len(c) < min_size:
            merged[-1] += " " + c
        else:
            merged.append(c)
    return merged

# ---------- remove junk chunks ----------
def is_junk(chunk):
    low = chunk.lower()
    if len(chunk) < 80:
        return True
    if low.count("et al") >= 2 or low.count("doi") >= 1 or "department of" in low:
        return True
    digits = sum(c.isdigit() for c in chunk)
    if digits / len(chunk) > 0.35:
        return True
    return False

def build_strategies(text):
    strategies = {
        "Strategy 1 (fixed)": chunk_fixed(text),
        "Strategy 2 (sentences)": chunk_sentences(text),
    }
    for name in strategies:
        strategies[name] = [c for c in strategies[name] if not is_junk(c)]
    return strategies