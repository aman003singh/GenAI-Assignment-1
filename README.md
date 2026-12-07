# Assignment 1 – Detecting Scientific Conflicts with Prompting
**Aman Kumar Singh · Matriculation 436226** · Engineering with Generative AI, WS 2026/27

## Reproduce
```bash
pip install -r requirements.txt
export GROQ_API_KEY=...                # your own key; never commit it. Optional: export MODEL=openai/gpt-oss-120b
python fetch_abstracts.py              # downloads the 6 abstracts into data/ (identical text for all strategies)
python run_experiments.py              # 3 strategies x 3 pairs -> outputs/*.json
python evaluate.py                     # -> results.csv (fill manual columns: claim correct, explanation 1-5)
```
- `pairs.json` – the three paper pairs (arXiv IDs)
- `gold/` – my gold-label JSON per pair
- `prompts/strategies.py` – zero_shot, few_shot (worked example from a non-evaluation pair), structured_comparison
- Model via Groq (default `openai/gpt-oss-120b`), temperature 0 for reproducibility. JSON mode is enabled.

## Report
`report/build_report.py` builds `report/report_436226.pdf` (1 page). Fill in the bracketed fields and the table
from `results.csv` after running the experiments, then run `python report/build_report.py`.


api_key = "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" 