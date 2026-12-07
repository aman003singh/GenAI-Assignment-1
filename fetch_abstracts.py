"""Download abstracts from the arXiv API into data/<arxiv_id>.txt (run once)."""
import json, re, time, pathlib, requests
import xml.etree.ElementTree as ET
NS = {"a": "http://www.w3.org/2005/Atom"}
pairs = json.load(open("pairs.json"))
pathlib.Path("data").mkdir(exist_ok=True)
for p in pairs:
    for side in ("paper_a", "paper_b"):
        aid = p[side]["arxiv"]
        r = requests.get("http://export.arxiv.org/api/query", params={"id_list": aid}, timeout=30)
        r.raise_for_status()
        e = ET.fromstring(r.text).find("a:entry", NS)
        title = re.sub(r"\s+", " ", e.find("a:title", NS).text).strip()
        abstract = re.sub(r"\s+", " ", e.find("a:summary", NS).text).strip()
        authors = ", ".join(a.find("a:name", NS).text for a in e.findall("a:author", NS))
        year = e.find("a:published", NS).text[:4]
        json.dump({"arxiv": aid, "title": title, "authors": authors, "year": year, "abstract": abstract},
                  open(f"data/{aid}.json", "w"), indent=1)
        print("saved", aid, title)
        time.sleep(3)  # be polite to arXiv
