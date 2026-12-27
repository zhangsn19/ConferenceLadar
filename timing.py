"""Retrieval-free exposure checks on conference deadlines, not adoption data."""
from datetime import date
from math import log, expm1
from reproduce import read, inverse, dot, save, OUT

RELEASES = ('chatgpt','gpt4','codex_cli','codex_cloud','codex_ga','codex_app')
SAMPLES = {'ICLR':(2027,['AAAI']), 'CVPR':(2025,['ICML','NeurIPS']),
           'IJCAI':(2026,['ICLR','ICML','NeurIPS'])}


def calendar(data):
    events = {r['event']:date.fromisoformat(r['date']) for r in read('milestones.csv')}
    for r in read('deadlines.csv'):
        v,t = r['venue'],int(r['edition'])
        d = date.fromisoformat(r['deadline'])
        offsets = {event:(d-release).days for event,release in events.items()}
        yield dict(venue=v,edition=t,deadline=d.isoformat(),count=data[v].get(t,''),
                   **offsets)


def gram_inv(cols):
    return inverse([[sum(x*y for x,y in zip(a,b)) for b in cols] for a in cols])


def design(records, focal, peers, c, lag, tools):
    sample = [r for r in records if r['venue'] in [focal]+peers and c-4<=r['edition']<=c]
    if len(set((r['venue'],r['edition']) for r in sample))!=len(sample) or len(sample)!=5*(1+len(peers)):
        raise ValueError('Incomplete deadline panel')
    n=len(sample)
    x=[r['edition']-c for r in sample]
    f=[int(r['venue']==focal) for r in sample]
    jump=[g*int(z==0) for g,z in zip(f,x)]
    cols=[[1]*n]+[[int(r['venue']==v) for r in sample] for v in peers]
    cols += [[int(z==t) for z in x] for t in range(-3,1)]
    cols += [[g*z for g,z in zip(f,x)]]
    kept,absorbed=[],[]
    for event in tools:
        candidate=[int(r[event]>=lag) for r in sample]
        try:
            gram_inv(cols+[candidate])
        except ValueError:
            absorbed.append(event)
        else:
            cols.append(candidate)
            kept.append(event)
    # Only estimate a focal contrast if independent of the full nuisance space.
    try:
        inv=gram_inv(cols+[jump])
    except ValueError:
        tau=pct=''
    else:
        y=[log(r['count']) for r in sample]
        tau=dot(inv[-1],[dot(col,y) for col in cols+[jump]])
        pct=100*expm1(tau)
    return dict(venue=focal,cutoff=c,peers='|'.join(peers),n=n,lag=lag,
                specification='tools' if tools else 'same_sample',independent='|'.join(kept),
                redundant='|'.join(absorbed),tau=tau,pct=pct,
                residual_df=n-len(cols)-int(tau!=''))


def run(data):
    records=list(calendar(data))
    save('deadline_offsets.csv',records)
    rows=[]
    for f,(c,peers) in SAMPLES.items():
        rows.append(design(records,f,peers,c,0,[]))
        for lag in (0,30,90,180):
            rows.append(design(records,f,peers,c,lag,RELEASES))
    save('timing.csv',rows)
    return rows


def render(data):
    rows=run(data)
    table=[]
    for v in SAMPLES:
        r=[z for z in rows if z['venue']==v]
        values=['---' if z['pct']=='' else '$%+.1f$'%z['pct'] for z in r]
        table.append(' & '.join([v,str(r[0]['n'])]+values)+r' \\')
    (OUT/'timing.tex').write_text('\n'.join(table)+'\n')
    offsets=list(calendar(data))
    flags=[]
    for event in ('ccf_draft','ccf_final'):
        for v,c in [('ICLR',2027),('IJCAI',2026)]:
            series=[r for r in offsets if r['venue']==v and c-4<=r['edition']<=c]
            rank=[int(r[event]>=0) for r in series]
            jump=[int(r['edition']==c) for r in series]
            state='same_as_policy' if rank==jump else 'all_zero' if not any(rank) else 'distinct'
            flags.append(dict(event=event,venue=v,cutoff=c,years='|'.join(str(r['edition']) for r in series),
                              rank_post='|'.join(map(str,rank)),policy_post='|'.join(map(str,jump)),
                              rank_design=state))
    save('rank_overlap.csv',flags)
    milestones=[]
    for r in read('milestones.csv'):
        if r['event']=='ccf_previous':
            continue
        label={'ccf_draft':'CCF consultation. ICLR listed A and IJCAI listed B',
               'ccf_final':'CCF final list. Both classifications retained'}.get(r['event'],r['meaning'])
        milestones.append(r'\href{'+r['source']+'}{'+r['date']+'} & '+label+r' \\')
    (OUT/'milestones.tex').write_text('\n'.join(milestones)+'\n')
