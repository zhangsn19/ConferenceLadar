import unittest
from effects import rows
from pooled import normalized,partners

class PoolTests(unittest.TestCase):
    def test_repeated_pairs(self):
        self.assertEqual(partners([('a','b'),('a','b','c')])['a'],{'b','c'})
        self.assertFalse(normalized(['Li Yu','li yu']))
        self.assertFalse(normalized(['Author list under embargo.']))

    def test_sums(self):
        d={(r['panel'],r['metric']):r for r in rows('network_pool_effects')}
        for panel,k in [('ID3','id_papers'),('Name8','name_papers')]:
            for y in ['2024','2026']:
                n=sum(int(x[k]) for x in rows('network_pool_sources') if x['year']==y)
                self.assertEqual(n,int(d[panel,'papers']['y'+y]))
            for prefix in ['','same_sizes_']:
                def val(m):
                    return float(d[panel,prefix+m]['difference'])
                self.assertAlmostEqual(val('all'),val('inside')+val('outside'),places=4)
            reps=[x for x in rows('network_pool_balanced') if x['panel']==panel]
            self.assertEqual(len(reps),30)
            self.assertEqual(len(set(x['papers_each'] for x in reps)),1)

    def test_switchers(self):
        r=rows('network_pool_links')[0]
        self.assertEqual(int(r['switch_only']),4570)
        self.assertLess(int(r['switch_only']),int(r['returners']))
        self.assertEqual(int(r['new_pairs'])+int(r['reunited']),int(r['later_pairs']))
