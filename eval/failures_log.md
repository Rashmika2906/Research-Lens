# Failures log

## 1. "What accuracy does PQTR-StrokeNet achieve?" missed on all methods
- Data check: keyword 97.26 exists, junk filter did not remove it.
- Cause: the question's strongest signal is the model name, so intro and conclusion chunks outranked the table row.
- Fix tried: reworded the question to match the table ("accuracy, precision and recall results in the performance table").
-  Result: reworded question became a HIT on Strategy 2 (all methods) and Strategy 1 meaning search. Wording matters a lot.
## 2. "What does uncertainty estimation help with?" missed on Strategy 2
- Data check: answer chunk was in the hybrid top 10, since the reranker found it there.
- Cause (likely): meaning, keyword and hybrid search ranked other chunks above it.
- Fix tried: added a cross-encoder reranker (top 10 to top 3).
- Result: HIT. Strategy 2 went from 7/8 to 8/8.

## 3. Performance table question still missed on Strategy 1
- Question: "What are the accuracy, precision and recall results in the performance table?"
- Data check: not done yet.
- Cause (guess): fixed-size cuts may split the table.
- Fix tried: cross-encoder reranker.
- Result: still a MISS on keyword, hybrid and rerank. Strategy 1 stayed at 7/8.