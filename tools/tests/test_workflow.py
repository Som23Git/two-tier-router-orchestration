"""The rendered finance-router workflow, and its amount patterns run in Python.

The workflow runs these regexes in JavaScript. The patterns use only syntax
that behaves the same in Python's re module, so this checks them offline.
"""

import json
import re
import unittest
from pathlib import Path

import yaml

import labels
import setup

HERE = Path(__file__).resolve()
# data/ sits next to tools/ in the repo, and at /app/data inside the containers.
DATA = next(p / "data" / "messages.jsonl" for p in (HERE.parents[2], HERE.parents[1])
            if (p / "data" / "messages.jsonl").exists())


def find_step(steps, name):
    for step in steps:
        if step.get("name") == name:
            return step
        for child in [step.get("steps") or [], step.get("default") or []] + \
                     [c.get("steps") or [] for c in step.get("cases") or []]:
            found = find_step(child, name)
            if found:
                return found
    return None


class WorkflowTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = setup.render_workflow()
        cls.workflow = yaml.safe_load(cls.text)

    def test_no_leftover_tokens(self):
        self.assertEqual(re.findall(r"__[A-Z_]+__", self.text), [])

    def test_label_check_lists_every_option(self):
        check = find_step(self.workflow["steps"], "check_labels")["with"]["labels_ok"]
        for options in (labels.INTENTS, labels.CATEGORIES, labels.PERIODS):
            self.assertIn("|" + "|".join(options) + "|", check)

    def amount(self, text):
        """The workflow's amount: the first pattern that matches, in the workflow's order."""
        for name in ("amount_currency", "amount_decimal", "amount_keyword", "amount_any"):
            step = find_step(self.workflow["steps"], name)
            flags = re.I if "i" in step["with"].get("flags", "") else 0
            match = re.search(step["with"]["pattern"], text, flags)
            if match:
                return match.group(1)
        return None

    def test_amount_prefers_the_price(self):
        cases = {
            "bought 2 lattes for 9.40": "9.40",
            "3 coffees, $12": "12",
            "Uber on the 5th, 48.30": "48.30",
            "I paid $1,000 for coffee at Starbucks": "1,000",
            "Spent 250 on lunch": "250",
            "2 coffees for 9": "9",
            "paid 12.50 for lunch at Chipotle": "12.50",
            "remind me to pay rent": None,
        }
        for text, expected in cases.items():
            self.assertEqual(self.amount(text), expected, text)

    def test_amount_on_every_labeled_purchase(self):
        messages = [json.loads(line) for line in DATA.read_text().splitlines() if line.strip()]
        for m in messages:
            if m["intent"] == "index" and m.get("amount") is not None:
                got = self.amount(m["text"])
                self.assertIsNotNone(got, m["text"])
                self.assertAlmostEqual(float(got.replace(",", "")), float(m["amount"]), msg=m["text"])


if __name__ == "__main__":
    unittest.main()
