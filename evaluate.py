"""Builds results.csv: auto-checks conflict_type; claim_correct / explanation_score are filled MANUALLY."""
import csv, glob, json
rows = []
for f in sorted(glob.glob("outputs/*.json")):
    o = json.load(open(f, encoding="utf-8"))
    g = json.load(open(f"gold/{o['pair_id']}.json", encoding="utf-8"))
    pr = o["parsed"]
    rows.append({"pair": o["pair_id"], "strategy": o["strategy"],
                 "gold_type": g["conflict_type"], "pred_type": pr.get("conflict_type", ""),
                 "type_correct": pr.get("conflict_type") == g["conflict_type"],
                 "pred_claim": pr.get("conflicting_claim", ""),
                 "claim_correct (manual y/n)": "", "explanation_score (manual 1-5)": ""})
with open("results.csv", "w", newline="", encoding="utf-8-sig") as fh:
    w = csv.DictWriter(fh, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
print("wrote results.csv with", len(rows), "rows; now fill the manual columns")