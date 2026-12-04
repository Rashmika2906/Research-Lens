from pypdf import PdfReader

reader = PdfReader("papers/paper1.pdf")
print("Pages:", len(reader.pages))
print(reader.pages[0].extract_text()[:500])