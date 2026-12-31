"""Download the six arXiv PDFs listed in pairs.json into papers/."""
import json, time, urllib.request
from pathlib import Path

Path("papers").mkdir(exist_ok=True)
for pair in json.loads(Path("pairs.json").read_text(encoding="utf-8")):
    for side in ("paper_a", "paper_b"):
        i = pair[side]["arxiv"]
        target = Path(f"papers/{i}.pdf")
        if not target.exists():
            urllib.request.urlretrieve(f"https://arxiv.org/pdf/{i}", target)
            print("downloaded", i)
            time.sleep(3)
