"""Merge annual graphs before counting people, edges or returning partners."""
import csv, sys, re, hashlib, subprocess, json, html
from xml.etree import ElementTree as ET
from collections import defaultdict, Counter
from pathlib import Path
from statistics import mean,variance
from math import sqrt
from networks import read,team,ACCEPT,graph,overlap,save,REV
from effects import partners,paired,h
YEARS=(2024,2026)
ACL='e338cafdb85b80593a280a03b1a7ad5ba6a8764d'
TRIO=['ICLR','ICML','NeurIPS']
EXTRA=['ACL','EMNLP','IJCAI','NDSS','USENIX']
def url(v,y):
    if v in ('ACL','EMNLP'):
        return f'https://raw.githubusercontent.com/acl-org/acl-anthology/{ACL}/data/xml/{y}.{v.lower()}.xml'
    return {'IJCAI':f'https://www.ijcai.org/proceedings/{y}/','NDSS':f'https://www.ndss-symposium.org/ndss{y}/accepted-papers/','USENIX':f'https://www.usenix.org/conference/usenixsecurity{y%100}/technical-sessions'}[v]

def parse(v,s):
    if v in ('ACL','EMNLP'):
        for vol in ET.fromstring(s).findall('volume'):
            if vol.get('id') not in (['long','short'] if v=='ACL' else ['main']):continue
            for p in vol.findall('paper'):
                if p.get('id')=='0':continue
                yield [' '.join(a.findtext(k,'') for k in ('first','last')) for a in p.findall('author')]
    elif v=='IJCAI':
        for sec in s.split('<h2 class="volume-section">')[1:]:
            if sec.startswith('Survey Track'):break
            for r in re.findall(r'class="authors">(.*?)</div>',sec,re.S):
                yield re.findall(r'<a [^>]*>([^<]+)</a>',r)
    else:
        tag='ctf-display_authors' if v=='NDSS' else 'field-name-field-paper-people-text'
        for r in re.findall(tag+r'.*?<p[^>]*>(.*?)</p>',s,re.S):
            if v=='USENIX': r=re.sub(r'<em.*?</em>',',',r,flags=re.S|re.I)
            r=html.unescape(re.sub('<[^>]*>','',r))
            while re.search(r'\([^()]*\)',r):r=re.sub(r'\([^()]*\)','',r)
            yield [t.strip() for t in re.split(r'[,;]|\s+and\s+',r) if t.strip() and t.strip()!='and']

def normalized(names):
    if names and names[0].startswith(("Originally presented","Author list under embargo")):return ()
    t=tuple(sorted(' '.join(html.unescape(n).split()).casefold() for n in names))
    return t if t and len(t)==len(set(t)) and all(0<len(n)<80 for n in t) else ()

def summarize(label,pools):
    pools=list(pools)
    ts=[[t for v in p.values() for t in v] for p in pools]
    g=list(map(graph,ts))
    net=list(map(partners,ts))
    both=set(net[0])&set(net[1])
    stable=set().union(*(set(partners(pools[0][v]))&set(partners(pools[1][v])) for v in pools[0]))
    r=dict(panel=label,venues=len(pools[0]),switch_only=len(both-stable),**overlap(*ts))
    effects=[]
    def add(metric,a,b,scale='',size=None,med=None,up=None,down=None):
        effects.append(dict(panel=label,metric=metric,y2024=a,y2026=b,difference=b-a,relative_pct=100*(b/a-1) if a else None,scale=scale,effect=size,median=med,increase_pct=up,decrease_pct=down))
    for k in g[0]:
        a,b=[i[k] for i in g]
        if k in ['giant','repeat','multi']:add(k,a,b,'h',h(a,b))
        elif k=='team':
            sd=sqrt(sum((len(p)-1)*variance(map(len,p)) for p in ts)/(sum(map(len,ts))-2))
            add(k,a,b,'d',(b-a)/sd)
        else:add(k,a,b)
    for key in ('all','inside','outside'):
        a,b=[[len(d[x] if key=='all' else d[x]&both if key=='inside' else d[x]-both) for x in sorted(both)] for d in net]
        add(key,mean(a),mean(b),'dz',*paired(a,b))
    r['outside_share_pct']=100*effects[-1]['difference']/effects[-3]['difference']
    assert abs(effects[-1]['difference']+effects[-2]['difference']-effects[-3]['difference'])<1e-7
    assert len(both)==r['returners']
    signatures=[defaultdict(list),defaultdict(list)]
    for z in range(2):
        for t in ts[z]:
            for x in t:
                signatures[z][x].append(len(t))
    fixed=sorted(x for x in both if sorted(signatures[0][x])==sorted(signatures[1][x]))
    r['same_sizes_n']=len(fixed)
    if len(fixed)>1:
        for key in ('all','inside','outside'):
            a,b=[[len(d[x] if key=='all' else d[x]&both if key=='inside' else d[x]-both) for x in fixed] for d in net]
            if variance([y-x for x,y in zip(a,b)])>0:
                add('same_sizes_'+key,mean(a),mean(b),'dz',*paired(a,b))
    return r,effects

def balanced(panel,d,vs,reps=30):
    import random
    rng=random.Random(20261228)
    groups=defaultdict(list)
    for v in vs:
        for y in YEARS:
            for t in d[v,y]: groups[v,len(t),y].append(t)
    sizes={(v,n):min(len(groups.get((v,n,y),[])) for y in YEARS) for v,n,_ in sorted(groups)}
    for trial in range(reps):
        ps=[[t for (v,n),m in sizes.items() for t in rng.sample(groups[v,n,y],m)] for y in YEARS]
        a,b=map(partners,ps)
        both=a.keys()&b.keys()
        total=[len(b[x])-len(a[x]) for x in both]
        outside=[len(b[x]-both)-len(a[x]-both) for x in both]
        yield dict(panel=panel,trial=trial,papers_each=len(ps[0]),returners=len(both),
                   total=mean(total),outside=mean(outside),inside=mean(total)-mean(outside),
                   dz_outside=mean(outside)/sqrt(variance(outside)))

def run(cache):
    cache.mkdir(exist_ok=True,parents=True)
    ids,names,common,coverage={},{},{},[]
    idcommon={}
    manifest={i['file']:i for i in csv.DictReader(Path('data/network_sources.csv').read_text().splitlines())}
    manifest.update({i['file']:i for i in csv.DictReader(Path('data/pool_early.csv').read_text().splitlines())})
    for v in TRIO+EXTRA:
        for y in ((2022,)+YEARS if v in TRIO else YEARS):
            if v in TRIO:
                f=('nips' if v=='NeurIPS' else v.lower())+str(y)+'.json'
                src=f'https://github.com/papercopilot/paperlists/blob/{REV}/{f[:-9]}/{f}'
                raw={x['id']:x for x in read(cache,manifest[f])}
                rows=[x for x in raw.values() if x['status'] in ACCEPT|{'Accept'}]
                ids[v,y]=[t for x in rows if (t:=team(x,'authorids'))]
                idcommon[v,y]=[team(x,'authorids') for x in rows if team(x,'authorids') and team(x,'author')]
                common[v,y]=[t for x in rows if team(x,'authorids') and (t:=team(x,'author'))]
                names[v,y]=[t for x in rows if (t:=team(x,'author'))]
            else:
                src=url(v,y)
                path=cache/(v+str(y)+'.source')
                if not path.exists():
                    path.write_bytes(subprocess.check_output(['curl','-fLsS','--retry','3',src]))
                rows=list(parse(v,path.read_text()))
                names[v,y]=[t for x in rows if (t:=normalized(x))]
            assert len(names[v,y])>90
            digest=hashlib.sha256(json.dumps(sorted(names[v,y])).encode()).hexdigest()
            coverage.append(dict(venue=v,year=y,listed=len(rows),name_papers=len(names[v,y]),id_papers=len(ids.get((v,y),[])),name_team_sha256=digest,url=src))
    save('pool_sources',coverage)
    links,eff=[],[]
    for key,d,vs in [('ID3',ids,TRIO),('ID3_same',idcommon,TRIO),('Name3_same',common,TRIO),('Name3',names,TRIO),('Name6',names,TRIO+EXTRA[:3]),('Name8',names,TRIO+EXTRA)]+[('ID_without_'+v,ids,[w for w in TRIO if w!=v]) for v in TRIO]:
        r,e=summarize(key,({v:d[v,y] for v in vs} for y in YEARS))
        links.append(r)
        eff.extend(e)
    save('pool_links',links)
    save('pool_effects',eff)
    windows=[]
    for y in [2022,2024]:
        windows.append(dict(start=y,end=y+2,**overlap(*[[t for v in TRIO for t in names[v,z]] for z in [y,y+2]])))
    save('pool_windows',windows)
    save('pool_balanced',list(balanced('ID3',ids,TRIO))+list(balanced('Name8',names,TRIO+EXTRA)))
if __name__=='__main__':
    run(Path(sys.argv[1] if len(sys.argv)>1 else 'downloads'))
