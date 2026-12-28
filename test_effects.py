import unittest
from effects import rows, paired, h

class EffectTests(unittest.TestCase):
    def test_direction(self):
        self.assertAlmostEqual(h(10,20),-h(20,10))
        self.assertEqual(paired([1,2,3],[1,3,5])[:2],(1,1))
    def test_decomposition(self):
        d=rows('network_effects')
        for r in d:
            if r['metric']=='all_partners':
                parts=[x for x in d if x['scope']==r['scope'] and x['venue']==r['venue'] and x['metric'].endswith('_returners')]
                self.assertEqual(len(parts),2)
                for k in ('y2024','y2026','delta'):
                    self.assertAlmostEqual(sum(float(x[k]) for x in parts),float(r[k]),places=4)
    def test_model_blocks(self):
        self.assertEqual([r['model'] for r in rows('network_model_effects') if float(r['cv_rmse_change_pct'])<0],['tools90'])
