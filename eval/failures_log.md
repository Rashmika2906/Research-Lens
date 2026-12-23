# Failures log

## 1. "What accuracy does PQTR-StrokeNet achieve?" missed on all methods
- Data check: keyword 97.26 exists, junk filter did not remove it.
- Cause: the question's strongest signal is the model name, so intro and conclusion chunks outranked the table row.
- Fix tried: reworded the question to match the table ("accuracy, precision and recall results in the performance table").
-  Result: reworded question became a HIT on Strategy 2 (all methods) and Strategy 1 meaning search. Wording matters a lot.