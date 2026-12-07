# Assignment 1 – Detecting Scientific Conflicts with Prompting
**Aman Kumar Singh · Matriculation 436226** · Engineering with Generative AI, WS 2026/27

## Reproduce
```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=sk-...        # optional: export MODEL=claude-sonnet-4-6
python fetch_abstracts.py              # downloads the 6 abstracts into data/ (identical text for all strategies)
python run_experiments.py              # 3 strategies x 3 pairs -> outputs/*.json
python evaluate.py                     # -> results.csv (fill manual columns: claim correct, explanation 1-5)
```
- `pairs.json` – the three paper pairs (arXiv IDs)
- `gold/` – my gold-label JSON per pair
- `prompts/strategies.py` – zero_shot, few_shot (worked example from a non-evaluation pair), structured_comparison
- Temperature 0 for reproducibility.

## Report
`report/build_report.py` builds `report/report_436226.pdf` (1 page). Fill in the bracketed fields and the table
from `results.csv` after running the experiments, then run `python report/build_report.py`.
