"""Output deterministic predictions or unlabeled prompts for the approval pilot."""
import argparse
import json
from pathlib import Path


def predict(note, rule):
    if rule == "abstain":
        return "pending"
    if rule == "field":
        values = [part.split("：", 1)[1] for part in note.split("｜")
                  if part.startswith("审批栏：")]
        return "decided" if values == ["同意付款"] else "pending"
    if rule == "keyword":
        return "decided" if "同意付款" in note else "pending"
    raise ValueError(rule)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["keyword", "abstain", "field", "prompts"])
    mode = parser.parse_args().mode
    data = json.loads(Path(__file__).with_name("approvals.json").read_text(encoding="utf-8"))
    notes = {k: v["note"] for k, v in data["cases"].items()}
    if mode == "prompts":
        output = {k: data["prompt"] + "\n" + note for k, note in notes.items()}
    else:
        output = {k: predict(note, mode) for k, note in notes.items()}
    print(json.dumps(output, ensure_ascii=False, indent=2))
