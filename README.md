# ✦ Research Lens

Upload a research paper and get answers with page-numbered sources.

**Live app:** https://research-lenss.streamlit.app/

## Why I built this
- I've published two research papers, and reading through related work always felt hectic. So I built Research Lens, a friendly tool for myself and for people who are interested in research but don't know where to start. Upload a paper, ask questions, and check every answer against its source.

## Features

- **Ask:** answers only from retrieved passages, or says "I don't know"
- **Sources:** page numbers, and whether meaning or keyword search found each passage
- **Paper snapshot:** problem, method, result and limitation
- **Fact check:** Supported, Contradicted or Not found, with proof
- **Viva mode:** get a question on the paper and a grade for your answer

## How it works

1. Read the PDF with pypdf, then clean and chunk it page by page by sentences
2. Search by meaning (all-MiniLM-L6-v2 + FAISS) and by keyword (BM25)
3. Merge both with Reciprocal Rank Fusion
4. Rerank the top 10 with a cross-encoder and keep 3
5. Answer with gpt-oss-120b on Groq

## Early evaluation

hit@3 on 8 questions about one paper (sentence chunking):

| Search | hit@3 |
|---|---|
| Meaning | 7/8 |
| Keyword | 7/8 |
| Hybrid | 7/8 |
| Hybrid + rerank | 8/8 |

Treat this as a hint, not proof: the test is very small, one question was reworded to improve its score, and it was run before page-by-page chunking. A 50+ question test is planned.

## Run locally

```
pip install -r requirements.txt
```

Create a `.env` file containing `GROQ_API_KEY=your_key`, then run:

```
streamlit run src/app.py
```

## Limitations

- Scanned PDFs have no readable text and are not supported
- Tables and figures may be read poorly
- AI answers, verdicts and grades can be wrong, so check the sources
- Parts of your PDF are sent to Groq, so avoid private files

## Screenshots

![Home page](reasearch-lenss.png)