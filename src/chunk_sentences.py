import re
from pypdf import PdfReader

# 1. Load the paper's text
reader = PdfReader("papers/paper1.pdf")
full_text = ""
for page in reader.pages:
    full_text += page.extract_text() or ""

# 2. Split into sentences
sentences = re.split(r"(?<=[.!?])\s+", full_text)

# Fix 1: break any oversized "sentence" into pieces of at most max_size
max_size = 500
safe_sentences = []
for s in sentences:
    while len(s) > max_size:
        safe_sentences.append(s[:max_size])
        s = s[max_size:]
    safe_sentences.append(s)
sentences = safe_sentences

# 3. Pack whole sentences into cards of about 500 characters
chunks = []
current = ""

for sentence in sentences:
    if len(current) + len(sentence) <= max_size:
        current += sentence + " "
    else:
        chunks.append(current.strip())
        current = sentence + " "

if current:
    chunks.append(current.strip())

# Fix 2: merge tiny chunks into the previous one   👈 YOUR SNIPPET GOES HERE
min_size = 100
merged = []
for c in chunks:
    if merged and len(c) < min_size:
        merged[-1] += " " + c
    else:
        merged.append(c)
chunks = merged

# 4. Check the result
print("chunks:", len(chunks))
print("longest chunk:", max(len(c) for c in chunks))
print("shortest chunk:", min(len(c) for c in chunks))
print("\n--- chunk 5 ---")
print(chunks[5])