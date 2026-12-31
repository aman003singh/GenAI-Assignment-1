# Scientific conflict detection
**Aman Kumar Singh · Matriculation 436226** · Engineering with Generative AI, WS 2026/27

## Setup
```bash
pip install -r requirements.txt
export GROQ_API_KEY=...   # your own key; never commit it
```

## Assignment 1: prompting
```bash
python fetch_abstracts.py
python run_experiments.py
python evaluate.py
```

## Assignment 2: RAG
```bash
python fetch_papers.py
python rag.py --retrieve-only          # inspect the passages first
python rag.py --chunking fixed         # baseline
python rag.py --chunking section       # improvement
python evaluate_rag.py
```
PyMuPDF is not needed: parsing uses pdfplumber. Embeddings: BAAI/bge-small-en-v1.5. Store: Chroma.
Outputs are in `outputs_rag/<setting>/`, including `citation_check.csv`.
Retrieved tables are labelled `Table` with a page number, not the paper's table number.



