import csv
import math
import statistics
import unittest
from reproduce import OUT, fit, load, models, read


class ReplicationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load()
        cls.rows = list(models(cls.data))

    def test_sources(self):
        self.assertEqual(len(read('counts.csv')), 165)
        self.assertEqual(len(self.data), 19)  # two ICLR series
        self.assertEqual(len(read('policies.csv')), 26)
        self.assertEqual(len(self.rows), 114)
        for name in ['counts', 'iclr', 'events', 'policies', 'status']:
            for r in read(name+'.csv'):
                self.assertTrue(r['source'].startswith('https://'))

    def test_known_step(self):
        series = {i: math.exp(5+.12*i+.25*(i>=0)) for i in range(-5,2)}
        self.assertAlmostEqual(fit(series,0,4,2)['tau'], .25)

    def test_unidentified_slope(self):
        with self.assertRaisesRegex(ValueError, 'Rank-deficient'):
            fit(self.data['ICLR'],2027,4,1,'split')

    def test_forecast_identity(self):
        for r in self.rows:
            if r['spec'] != 'linear' or r['post'] != 1:
                continue
            d = self.data[r['venue']]
            c = r['cutoff']
            x = list(range(-r['pre'],0))
            y = [math.log(d[c+i]) for i in x]
            slope, intercept = statistics.linear_regression(x,y)
            self.assertAlmostEqual(math.log(d[c])-intercept, r['tau'], places=10)
            self.assertAlmostEqual(slope, r['slope'], places=10)

    def test_placebo_windows(self):
        cutoffs = {r['venue']:int(r['cutoff']) for r in read('events.csv')}
        for r in self.rows:
            if r['test']=='placebo':
                self.assertLess(r['cutoff']+r['post']-1, cutoffs[r['venue']])

    def test_paper_values(self):
        d = self.data['ICLR']
        m = fit(d,2027)
        self.assertEqual(round(m['baseline']),30410)
        self.assertEqual(round(m['gap_pct'],1),40.6)
        self.assertEqual(round(m['lower95'],1),.1)
        self.assertEqual(round(m['upper95'],1),97.6)
        self.assertEqual(round(fit(d,2027,spec='quadratic')['gap_pct'],1),17.9)
        self.assertEqual(round(fit(d,2026)['gap_pct'],1),16.2)
        with (OUT/'status.csv').open() as f:
            self.assertEqual([round(float(r['pct']),1) for r in csv.DictReader(f)],
                             [115.8,114.5,141.9])

    def test_frozen_estimates(self):
        with (OUT/'estimates.csv').open() as f:
            frozen = list(csv.DictReader(f))
        self.assertEqual(len(frozen),len(self.rows))
        for a,b in zip(frozen,self.rows):
            for k,v in b.items():
                if isinstance(v,str):
                    self.assertEqual(a[k],v)
                else:
                    self.assertAlmostEqual(float(a[k]),v,delta=1e-6)
