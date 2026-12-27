"""Event-specific balanced panels. One outcome series per venue."""
from math import exp, expm1, fsum, log, isclose
from reproduce import OUT, read, save, fit, inverse, dot


def ols_twfe(data, focal, peers, year, k=4, trend=True):
    """Explicit reference-coded venue and edition effects. Last regressor is the jump."""
    if not peers:
        raise ValueError('No contemporaneous comparison')
    X, y = [], []
    for v in [focal]+peers:
        for x in range(-k,1):
            row = [1]+[int(v == w) for w in peers]+[int(x == t) for t in range(1-k,1)]
            if trend:
                row.append(x*int(v == focal))
            row.append(int(v == focal and x == 0))
            X.append(row)
            y.append(log(data[v][year+x]))
    cols = list(zip(*X))
    gram = [[sum(i*j for i,j in zip(a,b)) for b in cols] for a in cols]
    return dot(inverse(gram)[-1], [dot(col,y) for col in cols])


def comparison(data, focal, peers, c, k=4, spec='linear'):
    if not peers:
        raise ValueError('No contemporaneous comparison')
    ratios = {t:data[focal][t]/exp(fsum(log(data[v][t]) for v in peers)/len(peers))
              for t in range(c-k,c+1)}
    return fit(ratios,c,k,spec=spec)


def estimate(data):
    events = {e['venue']:int(e['cutoff']) for e in read('events.csv')}
    rows, sample, standalone = [], [], []
    for focal,c in events.items():
        peers = sorted(v for v in data if v != 'ICLR_OA' and v != focal
                       and events.get(v,9999)>c
                       and all(t in data[v] for t in range(c-4,c+1)))
        if not peers:
            raise ValueError(f'Unidentified event at {focal}')
        for v in [focal]+peers:
            standalone.append(dict(event=focal,venue=v,**fit(data[v],c)))
            for t in range(c-4,c+1):
                sample.append(dict(event=focal,cutoff=c,venue=v,year=t,count=data[v][t],
                                   focal=int(v==focal),post=int(t==c)))
        def row(name, group, k=4, spec='linear', cutoff=c):
            r = comparison(data,focal,group,cutoff,k,spec)
            if name=='main':
                direct = ols_twfe(data,focal,group,c)
                if not isclose(direct,r['tau'],abs_tol=1e-10):
                    raise ArithmeticError('Panel regression and contrast disagree')
            return dict(event=focal,design=name,cutoff=cutoff,pre=k,peers='|'.join(group),
                        n_peers=len(group),n=(k+1)*(len(group)+1),tau=r['tau'],pct=r['gap_pct'],
                        lower95=r['lower95'],upper95=r['upper95'],se=r['se'],df=r['df'],
                        ratio_intercept=r['alpha'],ratio_slope=r['slope'],curvature=r['extra'])
        rows.append(row('main',peers))
        rows.append(row('short',peers,3))
        rows.append(row('curved',peers,spec='quadratic'))
        rows.append(row('prior_placebo',peers,3,cutoff=c-1))
        b = ols_twfe(data,focal,peers,c,trend=False)
        rows.append(dict(event=focal,design='no_relative_trend',cutoff=c,pre=4,
                         peers='|'.join(peers),n_peers=len(peers),n=5*(len(peers)+1),
                         tau=b,pct=100*expm1(b)))
        if len(peers)>1:
            for omit in peers:
                rows.append(row('omit_'+omit,[v for v in peers if v!=omit]))
    return rows,sample,standalone


def render(data):
    rows,sample,standalone = estimate(data)
    save('fixed_effects.csv', rows)
    save('panel_rows.csv',sample)
    save('unadjusted.csv',standalone)
    write_tex(data, rows)
    return rows


def write_tex(data, rows):
    table, sensitivity, values = [], [], []
    main = [r for r in rows if r['design']=='main']
    for r in main:
        v = r['event']
        label = {'S&P':r'S\&P', 'ICLR_OA':'ICLR (OA)'}.get(v,v)
        table.append(' & '.join([label, str(r['cutoff']), str(r['n_peers']), str(r['n']),
                                f"$%+.3f$"%r['tau'], f"$%+.1f$"%r['pct'],
                                "$[%+.1f,%+.1f]$"%(r['lower95'],r['upper95'])])+r' \\')
        specs = {z['design']:z['pct'] for z in rows if z['event']==v}
        loo = [p for key,p in specs.items() if key.startswith('omit_')]
        cells = [label]+['$%+.1f$'%specs[s] for s in
                         ('main','short','curved','no_relative_trend','prior_placebo')]
        cells.append('$[%+.1f,%+.1f]$'%(min(loo),max(loo)) if loo else '---')
        sensitivity.append(' & '.join(cells)+r' \\')
    for key,field in [('RatioBase','ratio_intercept'),('RatioSlope','ratio_slope'),('RatioJump','tau')]:
        values.append(r'\newcommand{\%s}{%.5f}'%(key,main[0][field]))
    values.append(r'\newcommand{\RelativeGap}{%.1f\%%}'%main[0]['pct'])
    chart = [r'\begin{tikzpicture}[x=1cm,y=1cm,font=\sffamily\footnotesize]']
    for j,r in enumerate(main[:2]):
        v,c = r['event'],r['cutoff']
        group = r['peers'].split('|')
        def X(x): return 1.2+1.4*(x+4)
        def Y(z): return 1.95+z/15
        chart.append(r'\begin{scope}[xshift='+str(8.2*j)+'cm]')
        chart.append(r'\node[anchor=west,font=\sffamily\bfseries] at (0,4.3) {'+
                     ('a    ICLR vs AAAI' if not j else 'b    CVPR vs 13 peers')+'};')
        for level in (-20,0,20):
            chart.append(rf'\draw[black!18] (1,{Y(level)}) -- (7.2,{Y(level)});')
            chart.append(rf'\node[left] at (1,{Y(level)}) {{{level}\%}};')
        for x in range(-4,1):
            geo = exp(fsum(log(data[u][c+x]) for u in group)/len(group))
            z = 100*expm1(log(data[v][c+x]/geo)-r['ratio_intercept']-x*r['ratio_slope'])
            chart.append(rf'\node at ({X(x)},-.24) {{{c+x}}};')
            if x==0:
                chart.append(rf'\draw[rust,thick] ({X(x)},1.95) -- ({X(x)},{Y(z):.5f});')
                chart.append(rf'\node[below] at ({X(x)},{Y(z):.5f}) {{{z:.1f}\%}};')
            chart.append(rf'\fill[{"rust" if x==0 else "tealblue"}] ({X(x)},{Y(z):.5f}) circle (3pt);')
        chart.append(r'\end{scope}')
    chart.append(r'\end{tikzpicture}')
    for name,lines in [('twfe',table), ('checks',sensitivity), ('coefficients',values),('relative',chart)]:
        (OUT/(name+'.tex')).write_text('\n'.join(lines)+'\n')
