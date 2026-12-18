# Choose the next question

| Evidence in the answer | Next move |
| --- | --- |
| Names a pattern without explaining it | Ask for the effect of one specific input on stored state or output. |
| Correctly traces the happy path | Change an input, retry, ordering or dependency result supported by the code. |
| Spots a failure | Ask for one test that distinguishes the current behavior from the proposed fix. |
| Makes a plausible but unsupported claim | Show the narrowest conflicting branch and ask what additional evidence would settle it. |
| Gets stuck | Offer a single clue pointing to a decision. If still stuck, explain briefly and try a different input. |
| Gives a correct design alternative | Distinguish the proposal from the implementation and probe its cost. |

Example for a synthetic search service. The candidate says reranking will recover a missing policy. Check what enters the reranker. If it receives only retrieved candidates, ask how they would determine where the policy disappeared. If they propose logging intermediate IDs, introduce a case where the document entered the candidate set but missed the final cutoff.

Report oral reasoning, source navigation and tested implementation separately. Record unobserved skills as untested. A test present in a repository does not establish who wrote it or whether it passed.
