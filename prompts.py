"""Export input only. Keep the ID as metadata outside the model prompt."""
import argparse
import json
from pathlib import Path


def export(dataset):
    data = json.loads(dataset.read_text(encoding="utf-8"))
    return {key: data["prompt"] + "\n" + case["note"]
            for key, case in data["cases"].items()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path)
    print(json.dumps(export(parser.parse_args().dataset), ensure_ascii=False, indent=2))
