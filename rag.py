"""Assignment 2: RAG over full papers.  Usage: python rag.py --chunking section --k 5"""
import argparse, csv, json, os, re, time
from pathlib import Path

HEADING = re.compile(
    r"^\s*(?:(?:\d{1,2}(?:\.\d{1,2}){0,2}|[IVX]{1,4})\.?\s+[A-Z][^\n]{2,70}(?<![.,;:])"
    r"|(?:Abstract|ABSTRACT|Introduction|INTRODUCTION|Methods?|Results?|Discussion|Conclusions?|References|REFERENCES|Appendix)\b[^\n]{0,30}(?<![.,;:]))\s*$")

def read_pdf(path):
    """Yield (page, line) for body text, plus a list of (page, table_text)."""
    import pdfplumber
    lines, tables = [], []
    with pdfplumber.open(path) as pdf:
        for n, page in enumerate(pdf.pages, 1):
            # Two-column pages: read the left half first. Heuristic, so inspect chunks.jsonl.
            mid = page.width / 2
            words = page.extract_words()
            crossing = sum(w["x0"] < mid - 5 and w["x1"] > mid + 5 for w in words)
            if words and crossing / len(words) < 0.01:
                parts = [page.crop((0, 0, mid, page.height)), page.crop((mid, 0, page.width, page.height))]
            else:
                parts = [page]
            for part in parts:
                lines += [(n, l) for l in (part.extract_text() or "").split("\n")]
            for t in page.extract_tables():
                text = "\n".join(" | ".join(c or "" for c in row) for row in t)
                if len(text) > 40:
                    tables.append((n, text))
    return lines, tables

def chunk(lines, mode, size=220, overlap=40):
    """mode='fixed' ignores headings; mode='section' never crosses one."""
    out, buf, section, start = [], [], "Front matter", 1
    first = section
    def flush():
        if buf:
            out.append({"section": first, "page": start, "text": " ".join(buf)})
    fresh = 0
    for page, line in lines:
        if HEADING.match(line):
            if mode == "section":
                if fresh: flush()
                buf, fresh = [], 0
            if re.match(r"(?i)\s*(\d+\.?\s+)?references", line):
                break
            section = line.strip()
        if not buf: start, first = page, section
        words = line.split()
        buf += words; fresh += len(words)
        if len(buf) >= size:
            flush(); buf, start, first, fresh = buf[-overlap:], page, section, 0
    if fresh: flush()
    return out

def build_chunks(pdf_path, paper, mode):
    lines, tables = read_pdf(pdf_path)
    chunks = chunk(lines, mode)
    chunks += [{"section": "Table", "page": p, "text": t[:3000]} for p, t in tables]
    for i, c in enumerate(chunks):
        c["label"] = f"Paper {paper}, {c['section'].replace('[','(').replace(']',')')}, p.{c['page']}, #{i}"
    return chunks

QUESTIONS = {  # neutral research questions; deliberately NOT taken from the gold labels
    "singh-pair1": "Do large language models show emergent abilities as they are scaled up?",
    "singh-pair2": "How does training with human feedback affect the truthfulness of language models?",
    "singh-pair3": "What happens to generative models that are trained on model-generated data?",
}
TYPES = ["contradictory_results", "methodological_disagreement", "replication_failure",
         "definition_scope_mismatch", "effect_size_disagreement", "outdated_information"]

# Assignment 1 structured_comparison prompt; abstracts replaced by passages, citation rule added.
PROMPT = """Compare two papers step by step before answering.

=== PAPER A ===
Title: {title_a}
Passages:
{paper_a}

=== PAPER B ===
Title: {title_b}
Passages:
{paper_b}

Step 1: State Paper A's main claim and the evidence/metric/setup it relies on.
Step 2: State Paper B's main claim and the evidence/metric/setup it relies on.
Step 3: Decide whether they truly contradict each other, or differ in method, scope/definition, effect size, or recency.
Step 4: Put your reasoning inside a key "reasoning" and then the final fields.

Return ONLY a JSON object with keys:
"conflicting_claim": the main claim on which the two papers disagree (one sentence),
"conflict_type": exactly one of {types},
"explanation": 2-4 sentences explaining the disagreement. Use only the passages above. End every
sentence with the label(s) of the passage(s) it relies on, copied exactly, including square brackets.
Also include a "reasoning" key (steps 1-3, brief)."""

def ask_llm(prompt, model):
    from groq import Groq
    try:
        from prompts.strategies import SYSTEM  # same system message as Assignment 1
        messages = [{"role": "system", "content": SYSTEM}]
    except ImportError:
        print("WARNING: prompts/strategies.py not found, running without the A1 system message")
        messages = []
    r = Groq(api_key=os.environ["GROQ_API_KEY"]).chat.completions.create(
        model=model, temperature=0, max_tokens=2000, response_format={"type": "json_object"},
        messages=messages + [{"role": "user", "content": prompt}])
    return r.choices[0].message.content

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--chunking", choices=["fixed", "section"], default="fixed")
    ap.add_argument("--k", type=int, default=5, help="passages per paper")
    ap.add_argument("--embed", default="BAAI/bge-small-en-v1.5")
    ap.add_argument("--retrieve-only", action="store_true")
    args = ap.parse_args()
    model_name = os.environ.get("MODEL", "openai/gpt-oss-120b")

    import chromadb
    from sentence_transformers import SentenceTransformer
    embedder = SentenceTransformer(args.embed)
    embed = lambda texts: embedder.encode(texts, normalize_embeddings=True).tolist()
    db = chromadb.PersistentClient(path="chroma")
    setting = f"{args.chunking}_k{args.k}"
    out = Path("outputs_rag") / setting
    out.mkdir(parents=True, exist_ok=True)
    checks = []

    for pair in json.loads(Path("pairs.json").read_text(encoding="utf-8")):
        pid = pair["pair_id"]
        passages, titles, labels = {}, {}, []
        for side in "AB":
            arxiv = pair[f"paper_{side.lower()}"]["arxiv"]
            titles[side] = json.loads(Path(f"data/{arxiv}.json").read_text(encoding="utf-8"))["title"]
            chunks = build_chunks(f"papers/{arxiv}.pdf", side, args.chunking)
            name = f"{pid}-{side}-{args.chunking}"
            col = db.get_or_create_collection(name, metadata={"hnsw:space": "cosine"})
            if col.count():
                db.delete_collection(name)
                col = db.create_collection(name, metadata={"hnsw:space": "cosine"})
            texts = [c["text"] for c in chunks]
            col.add(ids=[str(i) for i in range(len(chunks))], documents=texts, embeddings=embed(texts),
                    metadatas=[{"label": c["label"]} for c in chunks])
            hit = col.query(query_embeddings=embed([QUESTIONS[pid]]), n_results=min(args.k, len(chunks)))
            found = [(m["label"], d) for m, d in zip(hit["metadatas"][0], hit["documents"][0])]
            labels += [l for l, _ in found]
            passages[side] = "\n\n".join(f"[{l}]\n{d[:1500]}" for l, d in found)
        (out / f"{pid}_retrieved.txt").write_text(passages["A"] + "\n\n" + passages["B"], encoding="utf-8")
        if args.retrieve_only:
            continue
        prompt = PROMPT.format(title_a=titles["A"], title_b=titles["B"], paper_a=passages["A"],
                               paper_b=passages["B"], types=TYPES)
        raw = ask_llm(prompt, model_name)
        parsed = json.loads(raw)
        (out / f"{pid}.json").write_text(json.dumps(
            {"pair_id": pid, "strategy": "rag_" + setting, "model": model_name,
             "prompt": prompt, "raw": raw, "parsed": parsed}, indent=1), encoding="utf-8")
        text = str(parsed.get("explanation", ""))
        # one row per cited label; text = everything since the previous citation group
        start = 0
        for group in re.finditer(r"(?:\[Paper [AB][^\]]*\][\s,;.]*)+", text):
            claim = text[start:group.start()].strip()
            for cited in re.findall(r"\[(Paper [AB][^\]]*)\]", group.group()):
                checks.append([pid, claim, cited, cited in labels, ""])
            start = group.end()
        if text[start:].strip():
            checks.append([pid, text[start:].strip(), "NO CITATION", False, ""])
        time.sleep(60)  # free-tier token limit

    if not args.retrieve_only:
        with open(out / "citation_check.csv", "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(["pair_id", "text", "cited", "label_was_retrieved", "supports (fill in by hand)"])
            w.writerows(checks)

if __name__ == "__main__":
    main()

