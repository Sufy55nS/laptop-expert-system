"""
inference_engine.py
-------------------
The inference engine for the Laptop Troubleshooting Expert System.

It is completely separate from the knowledge base: it knows nothing about
laptops. It only knows how to:
  * evaluate IF-THEN rules against a working memory of facts,
  * ask the user for facts it does not know yet (on demand),
  * combine evidence using MYCIN-style certainty factors (CFs),
  * explain itself ("why" a question is asked, "how" a conclusion was reached).

Inference strategy: data-driven FORWARD CHAINING. The engine repeatedly scans
the rule base; any rule whose premises are satisfied "fires" and adds its
conclusion to working memory. This repeats until no new rule can fire.
Askable facts are only requested from the user when a rule actually needs
them, and premise evaluation stops at the first failed condition, so the
user is never asked irrelevant questions.

Certainty factors (Shortliffe and Buchanan, 1975):
  * every fact in working memory has a CF between -1 (definitely false)
    and +1 (definitely true);
  * CF(premise)    = min(CF of each condition)              (fuzzy AND)
  * CF(conclusion) = CF(rule) * CF(premise)
  * if two rules support the same conclusion:
        CF_combined = CF1 + CF2 * (1 - CF1)                 (both positive)
"""

# A condition only counts as satisfied if its CF is above this threshold.
THRESHOLD = 0.2

# How the user's answers map to certainty factors.
ANSWER_CF = {
    "yes": 1.0, "y": 1.0,
    "probably": 0.6, "p": 0.6,
    "unsure": 0.0, "u": 0.0, "dont know": 0.0, "?": 0.0,
    "probably not": -0.6, "pn": -0.6,
    "no": -1.0, "n": -1.0,
}


def combine_cf(cf1, cf2):
    """MYCIN combination of two certainty factors for the same fact."""
    if cf1 >= 0 and cf2 >= 0:
        return cf1 + cf2 * (1 - cf1)
    if cf1 < 0 and cf2 < 0:
        return cf1 + cf2 * (1 + cf1)
    return (cf1 + cf2) / (1 - min(abs(cf1), abs(cf2)))


class InferenceEngine:
    def __init__(self, kb, ask_function):
        """
        kb           -- a knowledge base module with RULES, QUESTIONS, CONCLUSIONS
        ask_function -- function(fact, question_text, engine) -> CF value.
                        Lets the same engine be used interactively or by tests.
        """
        self.rules = kb.RULES
        self.questions = kb.QUESTIONS
        self.conclusions = kb.CONCLUSIONS
        self.ask_function = ask_function
        self.facts = {}            # working memory: fact -> CF
        self.fired = []            # rule ids in the order they fired
        self.support = {}          # fact -> list of (rule_id, cf contributed)
        self.current_rule = None   # rule being evaluated (used by "why")

    # ------------------------------------------------------------------ facts
    def add_fact(self, fact, cf):
        self.facts[fact] = cf

    def get_cf(self, fact):
        """Return the CF of a fact, asking the user if it is askable and unknown.
        Returns None if the fact is derived and has not been concluded yet."""
        if fact in self.facts:
            return self.facts[fact]
        if fact in self.questions:
            cf = self.ask_function(fact, self.questions[fact], self)
            self.facts[fact] = cf
            return cf
        return None  # derived fact, not (yet) established

    # ------------------------------------------------------------ conditions
    def condition_cf(self, condition):
        """A condition is either 'fact' or ('not', 'fact')."""
        if isinstance(condition, tuple) and condition[0] == "not":
            cf = self.get_cf(condition[1])
            return None if cf is None else -cf
        return self.get_cf(condition)

    def evaluate_premise(self, rule):
        """Evaluate premises left to right; stop at the first one that fails.
        Returns the premise CF, or None if the rule cannot fire."""
        cfs = []
        for condition in rule["if"]:
            cf = self.condition_cf(condition)
            if cf is None or cf <= THRESHOLD:
                return None
            cfs.append(cf)
        return min(cfs)

    # --------------------------------------------------------- main reasoning
    def run(self):
        """Forward chaining: keep firing rules until nothing new happens."""
        changed = True
        while changed:
            changed = False
            for rule in self.rules:
                if rule["id"] in self.fired:
                    continue
                self.current_rule = rule
                premise_cf = self.evaluate_premise(rule)
                if premise_cf is None:
                    continue
                new_cf = round(rule["cf"] * premise_cf, 3)
                fact = rule["then"]
                old_cf = self.facts.get(fact)
                self.facts[fact] = new_cf if old_cf is None else round(combine_cf(old_cf, new_cf), 3)
                self.support.setdefault(fact, []).append((rule["id"], new_cf))
                self.fired.append(rule["id"])
                changed = True
        self.current_rule = None
        return self.results()

    def results(self):
        """Diagnoses (not intermediate facts), best first."""
        found = [(fact, cf) for fact, cf in self.facts.items()
                 if fact in self.conclusions and cf > THRESHOLD]
        return sorted(found, key=lambda item: item[1], reverse=True)

    # ------------------------------------------------------------ explanation
    def rule_text(self, rule):
        parts = []
        for c in rule["if"]:
            if isinstance(c, tuple):
                parts.append(f"NOT {c[1]}")
            else:
                parts.append(c)
        return f"{rule['id']}: IF {' AND '.join(parts)} THEN {rule['then']} (CF {rule['cf']})"

    def explain_why(self):
        """Why is the current question being asked?"""
        rule = self.current_rule
        if rule is None:
            return "I am gathering basic information about the problem."
        goal = self.conclusions.get(rule["then"], {}).get("name", rule["then"])
        return (f"I am trying to establish: {goal}.\n"
                f"   This answer is needed by rule {self.rule_text(rule)}\n"
                f"   Note: {rule.get('note', '')}")

    def explain_how(self, fact, depth=0):
        """How was this fact concluded? Recursive trace through the rules."""
        pad = "   " * depth
        lines = []
        if fact not in self.support:
            if fact in self.facts:
                lines.append(f"{pad}- '{fact}' = CF {self.facts[fact]} (your answer)")
            return lines
        lines.append(f"{pad}- '{fact}' concluded with CF {self.facts[fact]} because:")
        for rule_id, cf in self.support[fact]:
            rule = next(r for r in self.rules if r["id"] == rule_id)
            lines.append(f"{pad}   {self.rule_text(rule)} fired, giving CF {cf}")
            for condition in rule["if"]:
                name = condition[1] if isinstance(condition, tuple) else condition
                lines.extend(self.explain_how(name, depth + 2))
        if len(self.support[fact]) > 1:
            lines.append(f"{pad}   (evidence from {len(self.support[fact])} rules combined using the MYCIN formula)")
        return lines
