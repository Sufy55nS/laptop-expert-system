"""
main.py
-------
User interface for the Laptop Troubleshooting Expert System.
Run with:  python main.py

While answering questions you can type:
  yes / probably / unsure / probably not / no   (or y / p / u / pn / n)
  why    - explain why the question is being asked
  help   - show the answer options
  quit   - exit
After the diagnosis you can type 'how <number>' to see how it was reached.
"""
import knowledge_base as kb
from inference_engine import InferenceEngine, ANSWER_CF

LINE = "=" * 70


def ask_user(fact, question, engine):
    """Called by the inference engine whenever it needs a fact from the user."""
    while True:
        answer = input(f"\n{question}\n  [yes / probably / unsure / probably not / no / why] > ").strip().lower()
        if answer in ANSWER_CF:
            return ANSWER_CF[answer]
        if answer == "why":
            print("\n  WHY: " + engine.explain_why())
        elif answer in ("help", "h"):
            print("  Answer yes, probably, unsure, probably not or no. Type 'why' to see my reasoning.")
        elif answer in ("quit", "exit", "q"):
            raise SystemExit("\nGoodbye.")
        else:
            print("  Sorry, I didn't understand. Type 'help' for options.")


def choose_category():
    print("\nWhat is the main problem?")
    for key, (_, label) in kb.CATEGORIES.items():
        print(f"  {key}. {label}")
    while True:
        choice = input("Enter a number > ").strip()
        if choice in kb.CATEGORIES:
            return kb.CATEGORIES[choice][0]
        if choice.lower() in ("quit", "q"):
            raise SystemExit("\nGoodbye.")
        print("  Please enter a number from the list.")


def show_results(engine, results):
    print("\n" + LINE + "\nDIAGNOSIS\n" + LINE)
    if not results:
        print("I could not reach a confident diagnosis from your answers.\n"
              "This may be outside my knowledge - please contact the manufacturer's support.")
        return
    for i, (fact, cf) in enumerate(results, 1):
        c = kb.CONCLUSIONS[fact]
        print(f"\n{i}. {c['name']}   (confidence {cf * 100:.0f}%)")
        for step in c["advice"]:
            print(f"     - {step}")
        print(f"     Source: {kb.SOURCES[c['source']]}")
    print("\nType 'how <number>' to see how a diagnosis was reached, or press Enter to finish.")
    while True:
        command = input("> ").strip().lower()
        if not command:
            break
        parts = command.split()
        if parts[0] == "how" and len(parts) == 2 and parts[1].isdigit() and 1 <= int(parts[1]) <= len(results):
            fact = results[int(parts[1]) - 1][0]
            print("\n  HOW: " + kb.CONCLUSIONS[fact]["name"])
            print("\n".join("  " + line for line in engine.explain_how(fact)))
        else:
            print(f"  Type 'how 1' to 'how {len(results)}', or press Enter to finish.")


def main():
    print(LINE)
    print("  LAPTOP TROUBLESHOOTING EXPERT SYSTEM")
    print(f"  {len(kb.RULES)} rules | forward chaining | certainty factors")
    print(LINE)
    print("Answer each question with yes / probably / unsure / probably not / no.")
    print("Type 'why' at any question to see why I am asking it.")
    while True:
        engine = InferenceEngine(kb, ask_user)
        engine.add_fact(choose_category(), 1.0)
        show_results(engine, engine.run())
        if input("\nDiagnose another problem? (y/n) > ").strip().lower() not in ("y", "yes"):
            print("Goodbye.")
            break


if __name__ == "__main__":
    main()
