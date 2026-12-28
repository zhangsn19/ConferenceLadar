"""Annual coauthorship graphs. Run from repository root with a local cache path."""
import base64, csv, hashlib, json, random, subprocess, sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from statistics import median

REV = 'c9e8ea38d659b1bac5afd31e1c21d8054ec6d4f9'
REPO = 'papercopilot/paperlists'
ACCEPT = {'Poster','Spotlight','Oral','Top-25%','Top-5%'}

def read(cache, r):
    path = cache / r['file']
    if not path.exists():
        name = r['file'][:-9] + '/' + r['file']
        host = 'media.githubusercontent.com/media' if r['lfs']=='1' else 'raw.githubusercontent.com'
        url = f'https://{host}/{REPO}/{REV}/{name}'
        def get(url):
            return subprocess.check_output(['curl','-fsSL','--retry','3',url])
        try:
            raw = get(url)
        except subprocess.CalledProcessError:
            if r['lfs']=='1':
                raise
            raw = base64.b64decode(json.loads(get(f"https://api.github.com/repos/{REPO}/git/blobs/{r['blob']}"))['content'])
        if hashlib.sha256(raw).hexdigest()!=r['sha256']:
            raise ValueError(name)
        path.write_bytes(raw)
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=r['sha256']:
        raise ValueError(path)
    return [x for x in json.loads(raw) if x['track']=='main']

def team(x, key):
    parts = [' '.join(p.split()) for p in x.get(key,'').split(';')]
    if key=='author':
        parts = [p.casefold() for p in parts]
        if len(parts)==1 and ',' in parts[0]:
            return ()
    elif not all(p.startswith('~') for p in parts):
        return ()
    if not all(parts) or len(set(parts))!=len(parts):
        return ()
    return tuple(sorted(parts))

def graph(teams):
    parent = {}
    def root(a):
        while parent[a]!=a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for t in teams:
        for a in t:
            parent.setdefault(a,a)
            parent[root(a)] = root(t[0])
    counts = Counter(a for t in teams for a in t)
    edges = Counter(e for t in teams for e in combinations(t,2))
    n = len(parent)
    return dict(papers=len(teams),nodes=n,edges=len(edges),team=sum(counts.values())/len(teams),
                degree=2*len(edges)/n,giant=100*max(Counter(root(a) for a in parent).values())/n,
                multi=100*sum(v>1 for v in counts.values())/n,
                repeat=100*sum(v>1 for v in edges.values())/len(edges))

def matched(first,last,rng,reps=50):
    groups = [defaultdict(list),defaultdict(list)]
    for g,teams in zip(groups,(first,last)):
        for t in teams:
            g[len(t)].append(t)
    sizes = {k:min(len(groups[0][k]),len(groups[1][k])) for k in sorted(groups[0].keys() & groups[1].keys())}
    out = defaultdict(list)
    for _ in range(reps):
        a,b = [graph([t for k,n in sizes.items() for t in rng.sample(g[k],n)]) for g in groups]
        for k in ('giant','repeat','multi','degree'):
            out[k].append(b[k]-a[k])
    return dict(per_year=sum(sizes.values()),**{k+'_'+f.__name__:f(v) for k,v in out.items() for f in (min,median,max)})

def overlap(a,b):
    old,new=[set(x for team in pool for x in team) for pool in (a,b)]
    before,after=[set(e for team in pool for e in combinations(team,2)) for pool in (a,b)]
    stay=old & new
    possible={e for e in before if set(e)<=stay}
    later={e for e in after if set(e)<=stay}
    return dict(later_pairs=len(later),new_pairs=len(later-before),returners=len(stay),old_pct=100*len(stay)/len(old),
                old_pairs=len(before),pairs_both_return=len(possible),reunited=len(before & after),
                conditional_pct=100*len(before & after)/len(possible) if possible else None)

def save(name,items):
    with open('results/network_'+name+'.csv','w',newline='') as fp:
        w=csv.DictWriter(fp,items[0],lineterminator='\n')
        w.writeheader()
        for r in items:
            w.writerow({k:round(v,5) if isinstance(v,float) else v for k,v in r.items()})

def main(cache):
    cache.mkdir(exist_ok=True,parents=True)
    rows,checks,audit=[],[],[]
    pools=defaultdict(dict)
    for r in csv.DictReader(open('data/network_sources.csv')):
        venue={'iclr':'ICLR','icml':'ICML','nips':'NeurIPS'}[r['file'][:-9]]
        year=int(r['file'][-9:-5])
        raw=read(cache,r)
        papers=list({x['id']:x for x in raw}.values())
        audit.append(dict(venue=venue,year=year,raw_main=len(raw),unique=len(papers),
                          named=sum(bool(x.get('author')) for x in papers),
                          with_ids=sum(bool(x.get('authorids')) for x in papers)))
        for scope in (['all','accepted'] if venue=='ICLR' else ['accepted']):
            sample=[x for x in papers if scope=='all' or x['status'] in ACCEPT]
            for key in (['author','authorids'] if venue=='ICLR' else ['authorids']):
                ts=[t for x in sample if (t:=team(x,key))]
                if not ts: continue
                rows.append(dict(venue=venue,year=year,scope=scope,key=key,eligible=len(sample),**graph(ts)))
                pools[venue,scope,key][year]=ts
    save('coverage',audit)
    save('annual',rows)
    links=[]
    for (v,s,k),p in pools.items():
        for y,z in combinations(sorted(p),2):
            if z-y<=2:
                links.append(dict(venue=v,scope=s,key=k,start=y,end=z,**overlap(p[y],p[z])))
    save('links',links)
    for (v,s,k),p in pools.items():
        for y in [2024,2025]:
            if y in p and 2026 in p:
                checks.append(dict(venue=v,scope=s,key=k,start=y,end=2026,
                                   **matched(p[y],p[2026],random.Random(20261228))))
    save('matched',checks)

if __name__=='__main__':
    main(Path(sys.argv[1] if len(sys.argv)>1 else 'downloads'))
