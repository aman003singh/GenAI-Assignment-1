from docx import Document
from docx.shared import Pt, Cm
d = Document()
for s in d.sections: s.left_margin = s.right_margin = Cm(2.2); s.top_margin = s.bottom_margin = Cm(2)
st = d.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(11)
def P(t, bold_lead=None):
    p = d.add_paragraph(); p.paragraph_format.space_after = Pt(6)
    if bold_lead: p.add_run(bold_lead + " ").bold = True
    p.add_run(t); return p
d.add_heading("Assignment 1: Detecting Scientific Conflicts with Prompting", 1)
P("Aman Kumar Singh · Matriculation 436226 · Engineering with Generative AI, WS 2026/27")

d.add_heading("1. Paper pairs", 2)
P("I looked for well-known generative AI claims that later work directly challenged, and checked each pair for two things: "
  "both papers address the same question, and the full PDF is open access (needed for Assignment 2). "
  "Pair 1: Wei et al. 2022 report sharp, unpredictable emergent abilities; Schaeffer et al. 2023 argue these jumps come "
  "from discontinuous metrics (methodological disagreement). Pair 2: Ouyang et al. 2022 show RLHF improves instruction following "
  "and truthfulness; Sharma et al. 2023 show RLHF-trained assistants can be sycophantic. These measure different things, so I "
  "label it a scope mismatch, not a direct contradiction. Pair 3: Shumailov et al. report model collapse under recursive "
  "training; Kazdan et al. find collapse is avoided when synthetic data accumulates beside real data (methodological disagreement).")

d.add_heading("2. Methodology", 2)
P("Before running any model I wrote a gold label for each pair (claim, conflict type, evidence, explanation) in JSON. "
  "Abstracts were downloaded once from the arXiv API and reused unchanged for every strategy, so only the prompt varies. "
  "Each prompt marks Paper A and Paper B clearly and asks for JSON with conflicting_claim, conflict_type (one of the six "
  "categories) and a 2-4 sentence explanation. I compared three strategies: (S1) zero-shot direct instruction; (S2) few-shot, "
  "with one worked example from an unrelated pair; (S3) structured comparison, where the model first states each paper's claim "
  "and evidence, decides whether they truly contradict, and only then answers. All runs use temperature 0 with the model "
  "llama-3.3-70b-versatile via the Groq API. Outputs are scored against the gold label: conflict type (exact match), conflicting claim (manual yes/no) and "
  "explanation quality (manual 1-5). Code and prompts are in the repository.")

d.add_heading("3. Results", 2)
t = d.add_table(rows=1, cols=5); t.style = "Table Grid"
for c, h in zip(t.rows[0].cells, ["Pair", "Strategy", "Type correct", "Claim correct", "Expl. (1-5)"]): c.text = h
for pair in "123":
    for s in ["Zero-shot", "Few-shot", "Structured"]:
        r = t.add_row().cells
        for c, v in zip(r, [pair, s, "[ ]", "[ ]", "[ ]"]): c.text = v
d.add_paragraph()
P("[One or two sentences: which strategy worked best overall, and on which pair.]")

d.add_heading("4. Failure case", 2)
P("[Pair and strategy.] The model answered [type / claim], but my gold label is [gold]. I think this happened because [cause, "
  "e.g. the abstracts do not mention the key metric or the replace-vs-accumulate setup, so the model defaulted to "
  "'contradictory_results'].")

d.add_heading("5. Can abstracts alone reveal the conflict?", 2)
P("[Your verdict based on the results.] What was missing: metric definitions, table values and experimental setup details, "
  "which abstracts compress or omit. Assignment 2 should retrieve this evidence from the full papers.")

d.add_heading("6. AI tools used", 2)
P("I used Claude to scaffold the code and draft this report; I checked the gold labels against the papers and "
  "ran and scored every experiment myself.")
d.save("report_436226.docx")
