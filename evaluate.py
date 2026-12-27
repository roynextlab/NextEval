"""Score a JSON mapping of case IDs to decision labels."""
import argparse
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("answers", type=Path)
    parser.add_argument("--dataset", type=Path, default=Path(__file__).with_name("cases.json"))
    args = parser.parse_args()
    dataset = json.loads(args.dataset.read_text(encoding="utf-8"))
    answers = json.loads(args.answers.read_text(encoding="utf-8"))
    cases = dataset["cases"]
    if not isinstance(answers, dict) or set(answers) != set(cases):
        parser.error("Provide exactly one prediction for every case ID.")
    if any(value not in ("pending", "decided") for value in answers.values()):
        parser.error("Allowed labels: pending, decided")

    errors = [key for key, case in cases.items() if answers[key] != case["label"]]
    failed_pairs = {cases[key]["pair"] for key in errors}
    pairs = {case["pair"] for case in cases.values()}
    print(f"Individual accuracy: {len(cases) - len(errors)}/{len(cases)}")
    print(f"Pair accuracy: {len(pairs) - len(failed_pairs)}/{len(pairs)}")
    for label, title in [("pending", "False commitments"), ("decided", "Missed decisions")]:
        wrong = [key for key in errors if cases[key]["label"] == label]
        total = sum(case["label"] == label for case in cases.values())
        print(f"{title}: {len(wrong)}/{total}", *wrong)


if __name__ == "__main__":
    main()
