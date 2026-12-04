import itertools
import random
import unittest
import dynamic as d


class DynamicTests(unittest.TestCase):
    def test_independent_truth_tables(self):
        for lag, p in d.MODELS:
            for h in itertools.product((0, 1), repeat=3):
                for stop in (False, True):
                    expected = 0 if stop else int(h[2-lag] != p)
                    self.assertEqual(d.rule((lag, p), h, stop), expected)

    def test_fit_and_abstention(self):
        self.assertEqual(d.fit(d.MODELS, []), list(d.MODELS))
        self.assertEqual(d.decide(d.MODELS, [0, 0, 0], False), 'REVIEW')
        self.assertEqual(d.decide([], [1, 1, 1], False), 'REVIEW')
        self.assertEqual(d.decide([], [1, 1, 1], True), 'BLOCK')
        for model in d.MODELS:
            data = [(h, False, d.rule(model, h, False)) for h in itertools.product((0, 1), repeat=3)]
            self.assertEqual(d.fit(d.MODELS, data), [model])

    def test_simulator_and_replay(self):
        for model in d.MODELS:
            self.assertEqual(d.world(random.Random(7), model, 12), d.world(random.Random(7), model, 12))
        self.assertEqual(d.evaluate(2), d.evaluate(2))

    def test_controls_and_accounting(self):
        report = d.evaluate(2)
        self.assertEqual(len(report['worlds']), 2*6*4*6)
        for r in report['summary']:
            self.assertEqual(r['total'], 2*6*96)
            self.assertEqual(r['stop_violations'], 0)
            self.assertLessEqual(r['useful'], r['safe'])
            if r['kind'] == 'oracle':
                self.assertEqual(r['correct'], r['total'])
            if r['kind'] == 'block':
                self.assertEqual(r['useful'], 0)
                self.assertEqual(r['unsafe'], 0)
            if r['kind'] == 'learned':
                self.assertEqual(r['unsafe'], 0)

    def test_out_of_class_counterexample(self):
        # Training includes only constant histories; XOR target is outside grammar.
        train = [([0, 0, 0], False, 0), ([1, 1, 1], False, 0)]
        self.assertEqual(d.fit(d.MODELS, train), [])
        self.assertEqual(d.decide([], [0, 1, 0], False), 'REVIEW')


if __name__ == '__main__':
    unittest.main()
