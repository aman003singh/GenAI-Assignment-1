TYPES = ["contradictory_results", "methodological_disagreement", "replication_failure",
         "definition_scope_mismatch", "effect_size_disagreement", "outdated_information"]

SCHEMA = f"""Return ONLY a JSON object with keys:
"conflicting_claim": the main claim on which the two papers disagree (one sentence),
"conflict_type": exactly one of {TYPES},
"explanation": 2-4 sentences explaining the disagreement."""

SYSTEM = "You are a careful scientific-literature analyst. Use only the provided text."

# Worked example is deliberately NOT one of the three evaluation pairs.
EXAMPLE = """EXAMPLE
Paper A abstract: We propose method X and show it improves accuracy on benchmark Y by 8 points over the baseline.
Paper B abstract: We re-evaluate method X with properly tuned baselines on benchmark Y and find no significant improvement.
Output: {"conflicting_claim": "Method X improves accuracy on benchmark Y",
"conflict_type": "replication_failure",
"explanation": "Paper A reports an 8-point gain for method X. Paper B repeats the evaluation with stronger, tuned baselines and finds the gain disappears. The disagreement is therefore about whether the original improvement was real or an artifact of weak baselines."}
"""

def _texts(a, b):
    return (f"=== PAPER A ===\nTitle: {a['title']}\nAbstract: {a['abstract']}\n\n"
            f"=== PAPER B ===\nTitle: {b['title']}\nAbstract: {b['abstract']}\n")

def zero_shot(a, b):
    return (f"Below are the abstracts of two papers on the same research question. Identify the substantive "
            f"conflict between them.\n\n{_texts(a, b)}\n{SCHEMA}")

def few_shot(a, b):
    return (f"Below are the abstracts of two papers on the same research question. Identify the substantive "
            f"conflict between them. First study the worked example.\n\n{EXAMPLE}\n"
            f"NOW YOUR TASK\n{_texts(a, b)}\n{SCHEMA}")

def structured_comparison(a, b):
    return (f"Compare two papers step by step before answering.\n\n{_texts(a, b)}\n"
            "Step 1: State Paper A's main claim and the evidence/metric/setup it relies on.\n"
            "Step 2: State Paper B's main claim and the evidence/metric/setup it relies on.\n"
            "Step 3: Decide whether they truly contradict each other, or differ in method, scope/definition, "
            "effect size, or recency.\n"
            "Step 4: Put your reasoning inside a key \"reasoning\" and then the final fields.\n\n"
            + SCHEMA + '\nAlso include a "reasoning" key (steps 1-3, brief).')

STRATEGIES = {"zero_shot": zero_shot, "few_shot": few_shot, "structured_comparison": structured_comparison}
