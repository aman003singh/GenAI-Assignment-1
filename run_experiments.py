"""Run every strategy on every pair -> outputs/<pair>__<strategy>.json
Usage:
  export GROQ_API_KEY=...        (Windows PowerShell: $env:GROQ_API_KEY="...")
  python run_experiments.py      (optional: MODEL env var, default llama-3.3-70b-versatile)"""
import json, os, re, time
from groq import Groq
from prompts.strategies import STRATEGIES, SYSTEM

MODEL = os.environ.get("MODEL", "openai/gpt-oss-120b")
client = Groq(api_key=os.environ["GROQ_API_KEY"])  # key is read from the environment, never hard-coded
pairs = json.load(open("pairs.json"))
os.makedirs("outputs", exist_ok=True)

def parse(text):
    m = re.search(r"\{.*\}", text, re.S)
    try:
        return json.loads(m.group(0)) if m else {"parse_error": text}
    except json.JSONDecodeError:
        return {"parse_error": text}

for p in pairs:
    a = json.load(open(f"data/{p['paper_a']['arxiv']}.json"))
    b = json.load(open(f"data/{p['paper_b']['arxiv']}.json"))
    for name, build in STRATEGIES.items():
        prompt = build(a, b)
        resp = client.chat.completions.create(
            model=MODEL, temperature=0, max_tokens=1000,
            response_format={"type": "json_object"},
            messages=[{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}])
        raw = resp.choices[0].message.content
        out = {"pair_id": p["pair_id"], "strategy": name, "model": MODEL, "prompt": prompt,
               "raw": raw, "parsed": parse(raw)}
        json.dump(out, open(f"outputs/{p['pair_id']}__{name}.json", "w"), indent=1)
        print("done", p["pair_id"], name)
        time.sleep(2)  # stay under free-tier rate limits
