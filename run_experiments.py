"""Run every strategy on every pair -> outputs/<pair>__<strategy>.json
Usage: export ANTHROPIC_API_KEY=...; python run_experiments.py   (MODEL env var optional)"""
import json, os, re
import anthropic
from prompts.strategies import STRATEGIES, SYSTEM

MODEL = os.environ.get("MODEL", "claude-sonnet-4-6")
client = anthropic.Anthropic()
pairs = json.load(open("pairs.json"))
os.makedirs("outputs", exist_ok=True)

def parse(text):
    m = re.search(r"\{.*\}", text, re.S)
    return json.loads(m.group(0)) if m else {"parse_error": text}

for p in pairs:
    a = json.load(open(f"data/{p['paper_a']['arxiv']}.json"))
    b = json.load(open(f"data/{p['paper_b']['arxiv']}.json"))
    for name, build in STRATEGIES.items():
        prompt = build(a, b)
        resp = client.messages.create(model=MODEL, max_tokens=1000, temperature=0, system=SYSTEM,
                                      messages=[{"role": "user", "content": prompt}])
        raw = resp.content[0].text
        out = {"pair_id": p["pair_id"], "strategy": name, "model": MODEL, "prompt": prompt,
               "raw": raw, "parsed": parse(raw)}
        json.dump(out, open(f"outputs/{p['pair_id']}__{name}.json", "w"), indent=1)
        print("done", p["pair_id"], name)
