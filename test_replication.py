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

    def test_iclr_worked_equation(self):
        # Recover the printed fit independently from the four pre-policy points.
        d = self.data['ICLR']
        years = range(2023, 2027)
        b, a = statistics.linear_regression([y-2027 for y in years],
                                           [math.log(d[y]) for y in years])
        tau = math.log(d[2027]) - a
        text = (OUT/'numbers.tex').read_text()
        for label, val in [('LogBase',a), ('LogSlope',b), ('LogJump',tau)]:
            self.assertIn(rf'\newcommand{{\{label}}}{{{val:.5f}}}',text)
        self.assertAlmostEqual(math.exp(a+tau),d[2027],places=7)
        self.assertEqual(round(100*math.expm1(tau),1),40.6)
        self.assertEqual(round(100*(d[2027]/d[2026]-1),1),115.8)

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

class CoverageTests(unittest.TestCase):
    def test_full_panel(self):
        with (OUT/'coverage.csv').open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual({r['venue'] for r in rows}, set(load())-{'ICLR_OA'})
        self.assertEqual(len(rows),18)
        self.assertEqual(sum(float(r['change_pct'])>0 for r in rows),17)
        self.assertEqual(sum(float(r['gap_pct'])>0 for r in rows),12)
        for r in rows:
            years = list(map(int, r['fit_years'].split()))
            self.assertEqual(len(set(years)),4)
            self.assertLess(max(years),int(r['latest']))
            self.assertEqual(max(years),int(r['previous']))
            self.assertEqual(int(r['latest_count']),load()[r['venue']][int(r['latest'])])

    def test_coverage_audit(self):
        rows = read('source_audit.csv')
        self.assertEqual(len(rows),175)
        self.assertEqual(sum(r['check']=='match' for r in rows),165)
        self.assertEqual(sum(r['check']=='number_present' for r in rows),10)
        index = {(r['file'],r['venue'],r['year'],r['field']):r for r in rows}
        for name in ('counts','iclr','status'):
            for r in read(name+'.csv'):
                for field in (['withdrawn','desk_rejected'] if name=='status' else ['total']):
                    row = index[name,r.get('venue','ICLR'),r['year'],field]
                    self.assertEqual(row['frozen'],r.get(field) or r['count'])
                    self.assertEqual(row['source'],r['source'])
                    if row['check']=='match':
                        self.assertEqual(row['extracted'],row['frozen'])

    def test_public_tables(self):
        from audit_sources import extract
        src = '<tr><td><a>2025</a></td><td>2,955</td></tr><tr><td>2025</td><td>816</td></tr>'
        self.assertEqual(extract(src,'OpenAccept')[2025,'total'],2955)
        pc = '<tr><td>ICLR 2027</td><td>42762<br>min: 1</td>'+'<td>-</td>'*6
        pc += '<td>7422 (17%)</td><td>-</td><td>2204</td></tr>'
        self.assertEqual(extract(pc,'Paper Copilot'),
                         {(2027,'total'):42762,(2027,'withdrawn'):7422,(2027,'desk_rejected'):2204})


class FixedEffectsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from fixed_effects import estimate
        cls.data = load()
        cls.fits, cls.sample, cls.unadjusted = estimate(cls.data)
        cls.main = [r for r in cls.fits if r['design']=='main']

    def test_balanced_samples(self):
        self.assertEqual([r['n_peers'] for r in self.main], [1,13,8,8,8,1])
        self.assertEqual(len(self.sample),225)
        for r in self.main:
            panel = [z for z in self.sample if z['event']==r['event']]
            self.assertEqual(len(panel),r['n'])
            self.assertEqual(sum(z['focal']*z['post'] for z in panel),1)
            self.assertEqual(set(z['venue'] for z in panel),
                             set(r['peers'].split('|')) | {r['event']})
            self.assertFalse({'ICLR','ICLR_OA'} <= {z['venue'] for z in panel})

    def test_same_sample_decomposition(self):
        for r in self.main:
            own = {z['venue']:z['tau'] for z in self.unadjusted if z['event']==r['event']}
            focal = own.pop(r['event'])
            self.assertAlmostEqual(r['tau'],focal-statistics.mean(own.values()),places=10)
        self.assertAlmostEqual(self.main[0]['pct'],-3.72832435,places=6)
        self.assertEqual(self.main[0]['peers'],'AAAI')

    def test_absorbs_common_shocks_and_venue_levels(self):
        from fixed_effects import ols_twfe
        for r in self.main:
            c,v,peers = r['cutoff'],r['event'],r['peers'].split('|')
            changes = [1.2,.7,1.5,.9,2.4]
            alt = {w:{t: self.data[w][t]*changes[t-c+4]*(j+1)
                      for t in range(c-4,c+1)} for j,w in enumerate([v]+peers)}
            self.assertAlmostEqual(ols_twfe(alt,v,peers,c),r['tau'],places=10)
            alt[v][c] *= 1.1
            self.assertAlmostEqual(ols_twfe(alt,v,peers,c),r['tau']+math.log(1.1),places=10)

    def test_rejects_no_peer(self):
        from fixed_effects import ols_twfe
        with self.assertRaises(ValueError):
            ols_twfe(self.data,'ICLR',[],2027)

    def test_saved_estimates(self):
        for filename, generated in [('fixed_effects',self.fits),('panel_rows',self.sample),
                                    ('unadjusted',self.unadjusted)]:
            with (OUT/(filename+'.csv')).open() as f:
                frozen = list(csv.DictReader(f))
            self.assertEqual(len(frozen),len(generated))
            for a,b in zip(frozen,generated):
                for k,v in b.items():
                    if isinstance(v,str):
                        self.assertEqual(a[k],v)
                    else:
                        self.assertAlmostEqual(float(a[k]),v,delta=1e-6)


class CalendarTests(unittest.TestCase):
    def test_rank_timing(self):
        from timing import calendar
        offsets = {(r['venue'],r['edition']):r for r in calendar(load())}
        self.assertEqual(len(offsets),35)
        self.assertEqual(offsets["CVPR",2026]["deadline"],"2025-11-13")
        self.assertEqual(offsets['IJCAI',2026]['ccf_draft'],-45)
        self.assertEqual(offsets['IJCAI',2026]['ccf_final'],-71)
        self.assertEqual(offsets['IJCAI',2027]['count'],'')
        self.assertGreater(offsets['IJCAI',2027]['ccf_final'],0)
        for event in ('ccf_draft','ccf_final'):
            self.assertEqual([int(offsets['ICLR',i][event]>=0) for i in range(2023,2028)],
                             [0,0,0,0,1])
        self.assertEqual(offsets['ICLR',2026]['codex_cloud'],131)
        self.assertEqual(offsets['AAAI',2026]['codex_cloud'],77)

    def test_time_controls_and_rank(self):
        from timing import calendar, design, RELEASES, SAMPLES
        from fixed_effects import ols_twfe
        data = load()
        records = list(calendar(data))
        for f,(c,peers) in SAMPLES.items():
            baseline = design(records,f,peers,c,0,[])
            self.assertAlmostEqual(baseline['tau'],ols_twfe(data,f,peers,c),places=10)
            for lag in (0,30,90,180):
                r = design(records,f,peers,c,lag,RELEASES)
                self.assertEqual(r['n'],baseline['n'])
                rev = design(records,f,peers,c,lag,RELEASES[::-1])
                if (f,lag)==('ICLR',180):
                    self.assertEqual((r['pct'],rev['pct']),('',''))
                else:
                    self.assertAlmostEqual(r['pct'],rev['pct'],places=7)
        self.assertEqual(design(records,'ICLR',['AAAI'],2027,30,RELEASES)['independent'],'')
        self.assertEqual(round(design(records,'ICLR',['AAAI'],2027,90,RELEASES)['pct'],1),-30.1)

    def test_simultaneous_changes(self):
        from timing import calendar, design
        records=list(calendar(load()))
        for event in ('ccf_draft','ccf_final'):
            for row in records:
                row['specific'] = row[event] if row['venue']=='ICLR' else -1
            r=design(records,'ICLR',['AAAI'],2027,0,['specific'])
            self.assertEqual(r['pct'],'')


class JointTests(unittest.TestCase):
    def test_fixed_composition(self):
        from longitudinal import annual
        d=load()
        series=list(annual(d))
        self.assertEqual([round(r['median'],1) for r in series],[14.7,25.2,29.6,43.8])
        self.assertEqual(len(set(r['peers'] for r in series)),1)
        peers=series[0]['peers'].split('|')
        self.assertEqual(len(peers),12)
        self.assertEqual(sum(d[v][2026]*d[v][2024]>d[v][2025]**2 for v in peers),9)

    def test_joint_validation(self):
        from longitudinal import fit, calendar
        rows=sorted([r for r in calendar(load()) if r['count']!=''],key=lambda r:(r['venue'],r['edition']))
        self.assertEqual(len(rows),34)
        self.assertEqual(len({(r['venue'],r['edition']) for r in rows}),34)
        with (OUT/'joint_metrics.csv').open() as f:
            frozen={r['model']:r for r in csv.DictReader(f)}
        specs={'base':fit(rows),'policies':fit(rows,True)}
        for lag in (0,30,90,180):
            specs['tools'+str(lag)]=fit(rows,True,lag)
        specs['tools30_no_trends']=fit(rows,True,30,False)
        eligible=[i for i,r in enumerate(rows) if all(s[4][i]<1-1e-8 for s in specs.values())]
        self.assertEqual(len(eligible),25)
        self.assertTrue(all(rows[i]['edition']<2027 for i in eligible))
        for name,(m,b,p,e,h) in specs.items():
            self.assertAlmostEqual(sum(h),m['rank'],places=7)
            self.assertAlmostEqual(sum(e),0,places=7)
            self.assertAlmostEqual(float(frozen[name]['cv_rmse']),
                math.sqrt(statistics.mean((e[i]/(1-h[i]))**2 for i in eligible)),places=7)
