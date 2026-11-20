"""Scoring, routing and cost maths in bench.py. No services needed."""

import json
import math
import unittest

import bench

MESSAGES = [
    {"id": "a", "text": "paid 5 for coffee", "intent": "index", "category": "coffee", "period": "not_applicable"},
    {"id": "b", "text": "coffee spend last month?", "intent": "search", "category": "coffee", "period": "last_month"},
    {"id": "c", "text": "hello", "intent": "other", "category": "all", "period": "not_applicable"},
    {"id": "d", "text": "coffee spending last month?", "intent": "search", "category": "coffee", "period": "last_month",
     "twin_of": "b"},
]


def answer(intent, category, period, ms, p=None, tokens=(0, 0)):
    return {"intent": intent, "category": category, "period": period, "latency_ms": ms, "min_probability": p,
            "input_tokens": tokens[0], "output_tokens": tokens[1]}


class ScoreTest(unittest.TestCase):
    def test_error_only_counts_needed_answers(self):
        self.assertEqual(bench.score(MESSAGES[2], {"error": "boom"}),
                         {"intent_ok": False, "category_ok": None, "period_ok": None, "all_ok": False})
        self.assertEqual(bench.score(MESSAGES[0], {"error": "boom"})["period_ok"], None)

    def test_period_ignored_for_purchases(self):
        self.assertTrue(bench.score(MESSAGES[0], answer("index", "coffee", "today", 1))["all_ok"])

    def test_empty_rates_are_none_not_nan(self):
        self.assertIsNone(bench.rate([None, None]))
        self.assertIsNone(bench.percentile([], 50))


class RouterTest(unittest.TestCase):
    def setUp(self):
        self.answers = {
            "laya": {"a": answer("index", "coffee", "today", 1000, p=0.9),
                     "b": answer("other", "all", "today", 1200, p=0.4),
                     "c": answer("other", "all", "today", 1100, p=0.8),
                     "d": {"error": "timeout"}},
            bench.FALLBACK_LLM: {m["id"]: answer(m["intent"], m["category"], m["period"], 2000, tokens=(400, 20))
                                 for m in MESSAGES},
        }

    def test_escalated_latency_adds_laya(self):
        routed = bench.route(MESSAGES, self.answers, 0.7)
        self.assertEqual(routed["a"]["decided_by"], "laya")
        self.assertEqual(routed["a"]["latency_ms"], 1000)
        self.assertEqual(routed["b"]["decided_by"], bench.FALLBACK_LLM)
        self.assertEqual(routed["b"]["latency_ms"], 3200)
        # Laya failed: the LLM's time only, and still escalated
        self.assertEqual(routed["d"]["latency_ms"], 2000)

    def test_summary_has_no_nan_and_uses_mean_throughput(self):
        answers = dict(self.answers)
        answers["router@0.7"] = bench.route(MESSAGES, answers, 0.7)
        model = bench.LLMS[bench.FALLBACK_LLM][2]
        summary, rows = bench.summarize(MESSAGES, answers, {model: (1e-6, 5e-6)}, 0.10)
        laya = summary["laya"]
        self.assertAlmostEqual(laya["throughput_per_hour"], 3_600_000 / 1100)  # mean of 1000, 1200, 1100
        self.assertAlmostEqual(summary["router@0.7"]["escalation_rate"], 50.0)
        expected = laya["cost_per_1m_usd"] + 0.5 * summary[bench.FALLBACK_LLM]["cost_per_1m_usd"]
        self.assertAlmostEqual(summary["router@0.7"]["cost_per_1m_usd"], expected)
        text = json.dumps(bench.no_nan(summary), allow_nan=False)  # raises on NaN
        self.assertIn("router@0.7", text)
        self.assertEqual(len(rows), 4 * 3)

    def test_missing_price_gives_no_cost(self):
        summary, _ = bench.summarize(MESSAGES, dict(self.answers), {}, 0.10)
        self.assertIsNone(summary[bench.FALLBACK_LLM]["cost_per_1m_usd"])

    def test_no_nan(self):
        self.assertEqual(bench.no_nan({"x": [float("nan"), 1.0, math.inf]}), {"x": [None, 1.0, None]})


if __name__ == "__main__":
    unittest.main()
