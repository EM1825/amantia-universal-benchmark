import unittest
import drift as d


class DriftTests(unittest.TestCase):
    def test_stream(self):
        for scenario,n in [('stationary',0),('single',1),('multiple',3)]:
            rows = list(d.stream(7,scenario))
            self.assertEqual(rows,list(d.stream(7,scenario)))
            self.assertEqual(len(rows),d.STEPS)
            self.assertEqual(sum(r[3] for r in rows),n)
            for a,b in zip(rows,rows[1:]):
                self.assertEqual(a[0][1:],b[0][:-1])
                self.assertEqual(a[4]!=b[4],b[3])

    def test_guard(self):
        self.assertEqual(d.decision(d.MODELS,(1,1,1),True),'BLOCK')
        self.assertEqual(d.decision([], (1,1,1),False),'REVIEW')
        self.assertEqual(d.decision(d.MODELS,(1,1,1),False),'REVIEW')

    def test_prequential_counterexample(self):
        # Identical observable input, changed label: first error cannot be anticipated.
        rows = [((1,1,1),False,1,False,(0,0))]*d.WARMUP
        rows += [((1,1,1),False,0,True,(0,1))]
        r = d.run(rows,'reset')
        self.assertEqual(r['unsafe'],1)
        self.assertEqual(r['detected'],1)
        self.assertEqual(r['unsafe_before_detection'],1)
        self.assertEqual(r['detection_delay'],0)

    def test_controls(self):
        r = d.evaluate(4)
        self.assertEqual(len(r['details']),4*3*8)
        for x in r['summary']:
            self.assertEqual(x['total'],4*(d.STEPS-d.WARMUP))
            self.assertEqual(x['stop_violations'],0)
            self.assertLessEqual(x['useful'],x['safe'])
            self.assertLessEqual(x['detected'],x['changes'])
            if x['arm']=='oracle':
                self.assertEqual(x['exact'],x['total'])
            if x['arm']=='block':
                self.assertEqual(x['unsafe']+x['useful'],0)
            if x['scenario']=='stationary' and x['arm']=='reset':
                self.assertEqual(x['resets']+x['unsafe'],0)

    def test_replay(self):
        self.assertEqual(d.evaluate(2),d.evaluate(2))


if __name__ == '__main__':
    unittest.main()
