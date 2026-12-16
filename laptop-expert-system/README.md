# Laptop Troubleshooting Expert System

A rule-based expert system in Python that diagnoses common laptop problems (power, slow performance, Wi-Fi, overheating, sound, display) and recommends fixes.

COM6008 Knowledge-based Systems in AI, CW1.

## Features
- **31 production rules** in a knowledge base kept separate from the inference engine
- **Forward chaining** with on-demand questioning: only relevant questions are asked
- **Certainty factors** (MYCIN-style), with answers from "yes" to "no", including "unsure"
- **Explanation facility**: type `why` during a question, or `how <n>` after a diagnosis
- **Rule chaining** via intermediate facts (e.g. `overheating`, `no_power_signs`)
- **Automated test suite** (21 cases) with a documented refinement from v1 to v2

## How to run
Requires Python 3.8+ and no extra libraries.

```
python main.py              # run the expert system
python test_system.py       # run the tests on the current rules (v2)
python test_system.py v1    # run the tests on the first draft (v1)
```

## Files
| File | Purpose |
|---|---|
| `knowledge_base.py` | Rules, questions, conclusions and sources (the domain knowledge) |
| `inference_engine.py` | Forward chaining, certainty factors, why/how explanations |
| `main.py` | Command-line user interface |
| `test_system.py` | Automated test cases |
| `versions/knowledge_base_v1.py` | First draft of the rules, before testing |
| `REFINEMENT_LOG.md` | What failed in testing and how the rules were refined |
| `test_results/` | Output of both test rounds |
