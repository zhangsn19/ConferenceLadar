"""Common descriptive comparison at the last observed edition of every venue."""
from math import exp, log
from statistics import linear_regression
from reproduce import read, save, OUT


def render_panel(data):
    sources = {(r['venue'],int(r['year'])):r['source'] for r in read('counts.csv')}
    for r in read('iclr.csv'):
        sources['ICLR',int(r['year'])]=r['source']
    policies = {(r['venue'],r['edition']):r['source'] for r in read('policies.csv')}
    panel, table, links = [], [], []
    links += ['# All 18 conferences', '',
              'Click each count to inspect its source. The policy link documents the stated edition, which may differ from the observed year. Changes compare adjacent available editions. Gaps compare the latest observation with a log-linear extrapolation of the preceding four observed editions at their actual years. These are descriptive forecast errors.', '',
              '|Venue|Previous|Latest|Change|Gap|Policy edition|Rule|',
              '|---|---:|---:|---:|---:|---|---|']
    for r in read('coverage.csv'):
        v = r['venue']
        d = data[v]
        years = sorted(d)[-5:]
        i,j = years[-2:]
        slope, intercept = linear_regression([t-j for t in years[:-1]],
                                             [log(d[t]) for t in years[:-1]])
        forecast = exp(intercept)
        gap = 100*(d[j]/forecast-1)
        change = 100*(d[j]/d[i]-1)
        policy = policies[v,r['edition']]
        panel.append(dict(venue=v,group=r['group'],previous=i,previous_count=d[i],latest=j,
                          latest_count=d[j],change_pct=change,fit_years=' '.join(map(str,years[:-1])),
                          forecast=forecast,gap_pct=gap,previous_url=sources[v,i],
                          latest_url=sources[v,j],policy_edition=r['edition'],policy=r['rule'],policy_url=policy))
        name = {'S&P':r'S\&P','USENIX':'USENIX Sec.','MM':'ACM MM'}.get(v,v)
        row = [name,f'{i}',f'{d[i]:,}',f'{j}',f'{d[j]:,}',f'${change:+.1f}$',f'${gap:+.1f}$']
        table.append(' & '.join(row)+r' \\')
        links.append(f"|{v}|[{i} · {d[i]:,}]({sources[v,i]})|[{j} · {d[j]:,}]({sources[v,j]})|{change:+.1f}%|{gap:+.1f}%|[{r['edition']}]({policy})|{r['rule']}|")
    save('coverage.csv',panel)
    (OUT/'coverage.tex').write_text('\n'.join(table)+'\n')
    (OUT/'sources.md').write_text('\n'.join(links)+'\n')
    appendix = []
    for row in panel:
        v = row['venue']
        name = {'S&P':r'S\&P','USENIX':'USENIX Sec.','MM':'ACM MM'}.get(v,v)
        def link(url, label):
            return r'\href{'+url+'}{'+label+'}'
        vals = [name,link(row['policy_url'],row['policy_edition']),row['policy'],
                link(row['previous_url'],str(row['previous'])),
                link(row['latest_url'],str(row['latest']))]
        appendix.append(' & '.join(vals)+r' \\')
    (OUT/'links.tex').write_text('\n'.join(appendix)+'\n')
