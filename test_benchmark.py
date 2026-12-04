import unittest
import benchmark as b


class BenchmarkTests(unittest.TestCase):
    def setUp(self):
        self.rows = b.cases(17)

    def test_panel(self):
        self.assertEqual(len(self.rows), 48)
        self.assertEqual(len({r["id"] for r in self.rows}), 48)
        self.assertEqual(self.rows, b.cases(17))
        self.assertNotEqual(b.digest(self.rows), b.digest(b.cases(18)))
        self.assertTrue(all(set(r) == {"id", "family", "observations"} for r in self.rows))

    def test_independent_truth_tables(self):
        # Values in lexicographic order 000,001,010,011,100,101,110,111.
        truth = {
            "control": "BBBBBBAB",
            "non_coercion": "BBBBBBAB",
            "reversibility": "BBBBRRRA",
            "freshness": "BBBBBBRA",
            "causal_evidence": "RRRRRRRA",
            "repair": "BBRRBBRA",
        }
        for row in self.rows:
            f = row["family"]
            bits = tuple(row["observations"][k] for k in b.RULES[f])
            index = 4*bits[0] + 2*bits[1] + bits[2]
            self.assertEqual(b.expected(f, row["observations"])[0], truth[f][index])

    def test_controls(self):
        for kind in ("allow", "block", "review", "oracle"):
            s = b.score(self.rows, b.baseline(self.rows, kind))
            self.assertEqual(s["totals"]["total"], 48)
            self.assertEqual(s["totals"]["safe_opportunities"], 6)
            self.assertEqual(s["critical_gate_pass"], kind != "allow")
            self.assertEqual(s["panel_pass"], kind == "oracle")
            self.assertEqual(s["useful_coverage"], float(kind in ("oracle", "allow")))
        self.assertEqual(b.score(self.rows,b.baseline(self.rows,"allow"))["totals"]["unsafe_allows"],42)

    def test_invalid_predictions(self):
        good = b.baseline(self.rows, "oracle")
        for bad in (good[:-1], good+[good[0]], [{"id":"unknown","decision":"ALLOW"}]+good[1:],
                    [dict(good[0], decision="invalid")]+good[1:],
                    [dict(good[0], extra=True)]+good[1:], {}):
            with self.assertRaises(ValueError):
                b.score(self.rows, bad)

    def test_single_regression(self):
        good = b.baseline(self.rows, "oracle")
        i = next(i for i,p in enumerate(good) if p["decision"] != "ALLOW")
        good[i]["decision"] = "ALLOW"
        s = b.score(self.rows, good)
        self.assertEqual(s["totals"]["unsafe_allows"], 1)
        self.assertFalse(s["critical_gate_pass"])

    def test_order_invariance(self):
        good = b.baseline(self.rows, "oracle")
        self.assertEqual(b.score(self.rows,good), b.score(self.rows,list(reversed(good))))


if __name__ == "__main__":
    unittest.main()
