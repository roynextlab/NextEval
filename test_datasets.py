import json
from pathlib import Path
import subprocess
import sys
import unittest

from prompts import export


class DatasetTests(unittest.TestCase):
    def test_public_inputs(self):
        seen = set()
        for file in ("cases.json", "approvals.json", "conditions.json"):
            path = Path(__file__).with_name(file)
            data = json.loads(path.read_text(encoding="utf-8"))
            inputs = export(path)
            self.assertEqual(len(set(inputs.values())), 12)
            self.assertFalse(seen.intersection(inputs))
            seen.update(inputs)
            for key, case in data["cases"].items():
                self.assertEqual(inputs[key], data["prompt"] + "\n" + case["note"])
            for pair in range(1, 7):
                labels = [c["label"] for c in data["cases"].values() if c["pair"] == pair]
                self.assertCountEqual(labels, ["pending", "decided"])

    def test_invalid_submissions(self):
        path = Path(__file__).with_name("conditions.json")
        answers = dict.fromkeys(export(path), "pending")
        for invalid in [{}, dict(answers, extra="pending"), dict(answers, s01="unknown")]:
            result = subprocess.run([sys.executable, str(path.with_name("evaluate.py")),
                                     "--dataset", str(path), "/dev/stdin"],
                                    capture_output=True, input=json.dumps(invalid).encode())
            self.assertEqual(result.returncode, 2)
