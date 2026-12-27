import json
from pathlib import Path
import subprocess
import sys
import unittest

from baselines import predict

ROOT = Path(__file__).resolve().parent


class ApprovalTests(unittest.TestCase):
    def test_pairs(self):
        cases = json.loads((ROOT / "approvals.json").read_text(encoding="utf-8"))["cases"]
        self.assertEqual(len(cases), 12)
        for n in range(1, 7):
            a, b = [c for c in cases.values() if c["pair"] == n]
            self.assertEqual({a["label"], b["label"]}, {"pending", "decided"})
            left, right = (c["note"].split("｜") for c in (a, b))
            self.assertEqual(left[0], right[0])
            if n <= 4:
                self.assertEqual([s.split("：")[1] for s in left[1:]],
                                 [s.split("：")[1] for s in right[:0:-1]])
            else:
                self.assertEqual(len(set(left) & set(right)), 2)

    def test_unclear_fields(self):
        for note in ("备注：同意付款", "审批栏：不同意付款", "审批栏：同意付款｜审批栏：驳回"):
            self.assertEqual(predict(note, "field"), "pending")

    def test_scores(self):
        for rule, expected in [("keyword", ["8/12", "2/6", "4/6", "0/6"]),
                               ("abstain", ["6/12", "0/6", "0/6", "6/6"]),
                               ("field", ["12/12", "6/6", "0/6", "0/6"])]:
            answers = subprocess.check_output([sys.executable, "baselines.py", rule], cwd=ROOT)
            result = subprocess.check_output(
                [sys.executable, "evaluate.py", "--dataset", "approvals.json", "/dev/stdin"],
                cwd=ROOT, input=answers)
            self.assertEqual([line.split(": ")[1].split()[0]
                              for line in result.decode().splitlines()], expected)
