"""Descriptive effect sizes. Use the same pinned data as networks.py."""
import csv, sys
from math import asin, sqrt
from statistics import mean, stdev, variance, median
from pathlib import Path
from collections import defaultdict
from networks import read, team, ACCEPT, save

def rows(name):
    return list(csv.DictReader(Path('results/'+name+'.csv').read_text().splitlines()))

def h(a,b):
    return 2*(asin(sqrt(b/100))-asin(sqrt(a/100)))

def paired(a,b):
    diff=[y-x for x,y in zip(a,b,strict=True)]
    return mean(diff)/stdev(diff),median(diff),100*sum(x>0 for x in diff)/len(diff),100*sum(x<0 for x in diff)/len(diff)

def partners(ts):
    d=defaultdict(set)
    for t in ts:
        for a in t:
            d[a].update(t)
            d[a].discard(a)
    return d

def run(cache):
    source={r['file']:r for r in csv.DictReader(Path('data/network_sources.csv').read_text().splitlines())}
    annual=rows('network_annual')
    effects=[]
    for venue,slug,scope in [('ICLR','iclr','all'),('ICLR','iclr','accepted'),('ICML','icml','accepted'),('NeurIPS','nips','accepted')]:
        ts=[]
        annuals=[]
        for year in [2024,2026]:
            raw=read(cache,source[f'{slug}{year}.json'])
            papers={x['id']:x for x in raw}
            ts.append([t for x in papers.values() if (scope=='all' or x['status'] in ACCEPT) and (t:=team(x,'authorids'))])
            annuals.append(next(r for r in annual if (r['venue'],r['year'],r['scope'],r['key'])==(venue,str(year),scope,'authorids')))
            assert len(ts[-1])==int(annuals[-1]['papers'])
        def add(metric,a,b,kind='',size=None,n=None,med=None,up=None,down=None):
            effects.append(dict(venue=venue,scope=scope,metric=metric,y2024=a,y2026=b,delta=b-a,
                                relative_pct=100*(b/a-1),standard=kind,effect=size,paired_n=n,
                                median_difference=med,increased_pct=up,decreased_pct=down))
        for k in ('papers','nodes','edges','degree','giant','multi','repeat'):
            a,b=[float(r[k]) for r in annuals]
            if k in ('giant','multi','repeat'):
                add(k,a,b,'h',h(a,b))
            else:
                add(k,a,b)
        u,v=[[len(t) for t in pool] for pool in ts]
        sd=sqrt(sum((len(w)-1)*variance(w) for w in [u,v])/(len(u)+len(v)-2))
        add('team',mean(u),mean(v),'d',(mean(v)-mean(u))/sd)
        before,after=map(partners,ts)
        same=before.keys() & after.keys()
        for k in ['all_partners','within_returners','outside_returners']:
            a,b=[[len(d[i] if k=='all_partners' else (d[i]&same if k=='within_returners' else d[i]-same)) for i in sorted(same)] for d in (before,after)]
            dz,med,up,down=paired(a,b)
            add(k,mean(a),mean(b),'dz',dz,len(a),med,up,down)
    save('effects',effects)
    rates=[]
    for r in rows('network_links'):
        if r['key']=='authorids' and r['venue']=='ICLR' and r['scope']=='all' and int(r['end'])-int(r['start'])==2:
            rates.append(r)
    changes=[]
    for k in ['old_pct','conditional_pct']:
        a,b=[float(r[k]) for r in rates]
        changes.append(dict(metric=k,early=a,late=b,delta_pp=b-a,relative_pct=100*(b/a-1),h=h(a,b)))
    save('window_effects',changes)
    models={r['model']:r for r in rows('joint_metrics')}
    blocks=[]
    for m in ('policies','tools0','tools30','tools90','tools180'):
        ref='base' if m=='policies' else 'policies'
        def ratio(k,base):return float(models[m][k])/float(models[base][k])
        blocks.append(dict(model=m,reference=ref,partial_r2=1-ratio('rmse',ref)**2,
                           cv_rmse_change_pct=100*(ratio('cv_rmse',ref)-1),
                           vs_base_cv_pct=100*(ratio('cv_rmse','base')-1)))
    save('model_effects',blocks)

if __name__=='__main__':
    run(Path(sys.argv[1] if len(sys.argv)>1 else 'downloads'))
