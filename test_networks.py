import csv
import unittest
from pathlib import Path
from networks import graph, overlap, team

class NetworkTests(unittest.TestCase):
    def test_repetition_and_solo(self):
        r=graph([('a','b','c'),('b','c'),('d',)])
        self.assertEqual((r['degree'],r['edges'],r['giant']),(1.5,3,75))
        self.assertAlmostEqual(r['repeat'],100/3)

    def test_returners(self):
        r=overlap([('a','b','c'),('a','d')],[('a','b'),('c','e')])
        self.assertEqual((r['returners'],r['pairs_both_return'],r['reunited']),(3,3,1))

    def test_profiles(self):
        for s in ('','~A1;~A1','~B1;missing'):
            self.assertFalse(team(dict(authorids=s),'authorids'))

    def test_published(self):
        def load(name):
            return list(csv.DictReader(Path('results/network_'+name+'.csv').read_text().splitlines()))
        self.assertEqual(len(load('coverage')),12)
        self.assertFalse(any(r['year']=='2027' for r in load('annual')))
        for r in load('links'):
            self.assertEqual(int(r['later_pairs']),int(r['new_pairs'])+int(r['reunited']))
            self.assertAlmostEqual(float(r['conditional_pct']),100*int(r['reunited'])/int(r['pairs_both_return']),places=4)
        for r in load('matched'):
            self.assertLessEqual(float(r['giant_min']),float(r['giant_median']))
            self.assertLessEqual(float(r['giant_median']),float(r['giant_max']))
