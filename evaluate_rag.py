"""Compare the A1 structured prompt with RAG -> results_rag.csv (fill manual columns)."""
import csv, glob, json

files = glob.glob("outputs/*__structured_comparison.json") + glob.glob("outputs_rag/*/singh-pair?.json")
rows = []
for f in sorted(files):
    o = json.load(open(f, encoding="utf-8"))
    g = json.load(open(f"gold/{o['pair_id']}.json", encoding="utf-8"))
    p = o["parsed"]
    rows.append([o["pair_id"], o["strategy"], g["conflict_type"], p.get("conflict_type", ""),
                 p.get("conflict_type") == g["conflict_type"], p.get("conflicting_claim", ""), "", "", "", ""])
with open("results_rag.csv", "w", newline="", encoding="utf-8-sig") as fh:
    w = csv.writer(fh)
    w.writerow(["pair", "method", "gold_type", "pred_type", "type_correct", "pred_claim",
                "claim_correct (manual)", "score 1-5 (manual)", "evidence_a found (manual)", "evidence_b found (manual)"])
    w.writerows(sorted(rows))
print("wrote results_rag.csv")
