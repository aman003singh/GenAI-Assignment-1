# Assignment 2: Grounding Conflict Detection with RAG
Aman Kumar Singh · 436226 · Code: https://github.com/aman003singh/GenAI-Assignment-1

## 1. Setup
Parser: pdfplumber. Chunks: about 220 words with 40 overlap, plus extracted tables. Embeddings: BAAI/bge-small-en-v1.5.
Vector DB: Chroma (cosine). Retrieved: 5 passages per paper, one neutral question per pair.
LLM: openai/gpt-oss-120b (Groq), temperature 0. Prompt: my Assignment 1 structured comparison, plus a citation rule.

## 2. Results
| Pair | Method | Type | Type correct | Claim | Score |
|---|---|---|---|---|---|
| 1 | A1 structured | methodological | yes | yes | 4 |
| 1 | RAG fixed | | | | |
| 1 | RAG section | | | | |
| 2 | A1 structured | scope mismatch | yes | yes | 4 |
| 2 | RAG fixed | | | | |
| 2 | RAG section | | | | |
| 3 | A1 structured | contradictory | no | yes | 3 |
| 3 | RAG fixed | | | | |
| 3 | RAG section | | | | |

Gold evidence retrieved (evidence_a / evidence_b): [fill per pair and setting]

## 3. Citation check
[n] of [m] citations support their statement.

## 4. Improvement: section-aware chunking
[effect on type, score, evidence found and citations]

## 5. Where retrieval helped and where it did not
[one example each, from the outputs]

## 6. When does retrieval make the answer worse?
[answer from what the retrieved passages show]

## 7. AI tools used
I used Claude to write the pipeline code and this report template. [add anything else]
