from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import cm

ss = getSampleStyleSheet()
body = ParagraphStyle("b", parent=ss["Normal"], fontName="Helvetica", fontSize=10.5, leading=15, spaceAfter=8)
h = ParagraphStyle("h", parent=ss["Title"], fontSize=15, alignment=0, spaceAfter=2)
sub = ParagraphStyle("s", parent=ss["Normal"], fontSize=10, textColor=colors.grey, spaceAfter=12)

# ---- EDIT THESE after running experiments (replace every [bracketed] field) ----
RESULTS = [  # pair, strategy, type correct, claim correct, explanation score 1-5
    ("1", "zero-shot", "[ ]", "[ ]", "[ ]"), ("1", "few-shot", "[ ]", "[ ]", "[ ]"), ("1", "structured", "[ ]", "[ ]", "[ ]"),
    ("2", "zero-shot", "[ ]", "[ ]", "[ ]"), ("2", "few-shot", "[ ]", "[ ]", "[ ]"), ("2", "structured", "[ ]", "[ ]", "[ ]"),
    ("3", "zero-shot", "[ ]", "[ ]", "[ ]"), ("3", "few-shot", "[ ]", "[ ]", "[ ]"), ("3", "structured", "[ ]", "[ ]", "[ ]"),
]
P1 = ("I picked three pairs where a well-known generative AI claim was later challenged: emergent abilities "
      "(Wei et al. vs. Schaeffer et al., a dispute about metrics), RLHF quality vs. sycophancy (Ouyang et al. vs. "
      "Sharma et al., a scope mismatch rather than a hard contradiction), and model collapse (Shumailov et al. vs. "
      "Kazdan et al., replacing vs. accumulating data).")
P2 = ("I ran three prompts on identical abstracts at temperature 0: a plain zero-shot instruction, a few-shot prompt "
      "with one worked example from an unrelated pair, and a structured comparison that asks for each paper's claim "
      "and evidence first. The exact prompts are in prompts/strategies.py.")
P3 = ("<b>Failure case:</b> on [pair, strategy] the model answered [its type/claim], but my gold label says [gold]. "
      "I think [likely cause].")
P4 = ("<b>Abstracts alone:</b> [your honest verdict]. What was missing: metric choices, table values and setup details "
      "such as how synthetic data was mixed in. Assignment 2 should retrieve these from the full papers.")
P5 = ("<b>AI tools:</b> I used Claude to scaffold the code and draft this report; I checked the gold labels against "
      "the papers and scored every output myself.")
# ---------------------------------------------------------------------------------

doc = SimpleDocTemplate("report/report_436226.pdf", pagesize=A4, leftMargin=2.2*cm, rightMargin=2.2*cm,
                        topMargin=2*cm, bottomMargin=1.8*cm, title="Assignment 1 Report", author="Aman Kumar Singh")
t = Table([["Pair", "Strategy", "Type correct", "Claim correct", "Expl. (1-5)"]] + RESULTS,
          colWidths=[1.6*cm, 3.6*cm, 3.2*cm, 3.2*cm, 2.8*cm], repeatRows=1)
t.setStyle(TableStyle([("FONTSIZE", (0, 0), (-1, -1), 9), ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e8e8e8")),
                       ("GRID", (0, 0), (-1, -1), 0.4, colors.grey), ("ALIGN", (2, 0), (-1, -1), "CENTER"),
                       ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]))
doc.build([Paragraph("Assignment 1: Detecting Scientific Conflicts with Prompting", h),
           Paragraph("Aman Kumar Singh &middot; Matriculation 436226", sub),
           Paragraph(P1, body), Paragraph(P2, body), t, Spacer(1, 10),
           Paragraph(P3, body), Paragraph(P4, body), Paragraph(P5, body)])
