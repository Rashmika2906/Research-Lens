from pypdf import PdfReader

reader = PdfReader("papers/paper1.pdf")

full_text = ""
for page in reader.pages:
    full_text += page.extract_text()

chunks = []
# loop i from 0 to len(full_text), jumping by 400
for i in range(0, len(full_text), 400):
    chunks.append(full_text[i : i + 500])

print("Chunks:", len(chunks))
print(chunks[2])