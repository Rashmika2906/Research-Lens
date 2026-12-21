import re
from pypdf import PdfReader

# 1. Load the paper's text
reader = PdfReader("papers/paper1.pdf")
full_text = ""
for page in reader.pages:
    full_text += page.extract_text() or ""

# 2. Split into sentences (cut after . ? ! followed by spaces)
sentences = re.split(r"(?<=[.!?])\s+", full_text)

# 3. Pack whole sentences into cards of about 500 characters
max_size = 500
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

# 4. Check the result
print("chunks:", len(chunks))
print("longest chunk:", max(len(c) for c in chunks))
print("shortest chunk:", min(len(c) for c in chunks))
print("\n--- chunk 5 ---")
print(chunks[5])