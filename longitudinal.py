"""Yearly summaries and joint model on the verified full-paper deadline panel."""
from math import log, exp, expm1, sqrt
from statistics import mean, median
from reproduce import dot, save, OUT
from timing import calendar, gram_inv, RELEASES

POLICIES = {'CVPR':2025,'IJCAI':2026,'ICLR':2027}


def annual(data):
    years = range(2022,2027)
    cohort = sorted(v for v,d in data.items() if v!='ICLR_OA' and all(t in d for t in years))
    for t in years[1:]:
        g = [100*(data[v][t]/data[v][t-1]-1) for v in cohort]
        yield dict(year=t,n=len(g),positive=sum(x>0 for x in g),median=median(g),
                   geometric=100*expm1(mean(log(1+x/100) for x in g)),
                   peers='|'.join(cohort))


def fit(rows, policies=False, lead=None, trends=True):
    names,cols,alias=[],[],[]
    venues=sorted(set(r['venue'] for r in rows))
    years=sorted(set(r['edition'] for r in rows))
    def add(label,col,check=False):
        if check:
            try:
                gram_inv(cols+[col])
            except ValueError:
                alias.append(label)
                return
        names.append(label)
        cols.append(col)
    for v in venues:
        add('venue_'+v,[int(r['venue']==v) for r in rows])
    for t in years[1:]:
        add('year_'+str(t),[int(r['edition']==t) for r in rows])
    if trends:
        for v in venues[1:]:
            add('trend_'+v,[(r['edition']-2024)*int(r['venue']==v) for r in rows])
    if policies:
        for v,c in POLICIES.items():
            add('post_'+v,[int(r['venue']==v and r['edition']>=c) for r in rows])
        for v in ('ICLR','IJCAI'):
            add('ccf_'+v,[int(r['venue']==v and r['ccf_final']>=0) for r in rows],True)
    if lead is not None:
        for tool in RELEASES:
            add(tool,[int(r[tool]>=lead) for r in rows],True)
    inv=gram_inv(cols)
    y=[log(r['count']) for r in rows]
    rhs=[dot(col,y) for col in cols]
    b=[dot(a,rhs) for a in inv]
    beta=dict(zip(names,b))
    fitted=[dot(x,b) for x in zip(*cols)]
    err=[u-p for u,p in zip(y,fitted)]
    h=[dot(x,[dot(a,x) for a in inv]) for x in zip(*cols)]
    n,p=len(y),len(b)
    sse=dot(err,err)
    stats=dict(n=n,rank=p,df=n-p,rmse=sqrt(sse/n),adj_r2=1-(sse/(n-p))/mean([(u-mean(y))**2 for u in y])*(n-1)/n,
               absorbed='|'.join(alias))
    return stats,beta,fitted,err,h


def run(data):
    cohort=list(annual(data))
    save('yearly_growth.csv',cohort)
    rows=sorted([r for r in calendar(data) if r['count']!=''],key=lambda r:(r['venue'],r['edition']))
    specs={'base':fit(rows),'policies':fit(rows,True)}
    for lag in (0,30,90,180):
        specs['tools'+str(lag)]=fit(rows,True,lag)
    specs['tools30_no_trends']=fit(rows,True,30,False)
    common=[i for i in range(len(rows)) if all(m[4][i]<1-1e-8 for m in specs.values())]
    metrics,coeff,preds=[],[],[]
    for label,(m,b,p,e,h) in specs.items():
        cv=[e[i]/(1-h[i]) for i in common]
        metrics.append(dict(model=label,**m,n_cv=len(cv),cv_rmse=sqrt(mean(x*x for x in cv)),
                            cv_median_ape=median(100*abs(expm1(-x)) for x in cv)))
        for key,value in b.items():
            coeff.append(dict(model=label,term=key,beta=value))
        for i,r in enumerate(rows):
            preds.append(dict(model=label,venue=r['venue'],year=r['edition'],actual=r['count'],
                              fitted=exp(p[i]),log_residual=e[i],leverage=h[i],
                              loo_fitted=exp(log(r['count'])-e[i]/(1-h[i])) if i in common else ''))
    save('joint_fit.csv',preds)
    save('joint_metrics.csv',metrics)
    save('joint_coefficients.csv',coeff)
    return rows,cohort,metrics,preds


def render(data):
    rows,cohort,metrics,preds=run(data)
    from brief import write
    write(data,cohort,metrics,preds)
    labels=['Fixed effects and trends','Add conference events','Add tools, 0 days',
            'Add tools, 30 days','Add tools, 90 days','Add tools, 180 days','30 days, no venue trends']
    diagnostics=[]
    for m,name in zip(metrics,labels):
        diagnostics.append(' & '.join([name,str(m['rank']),str(m['df']),f"{m['rmse']:.3f}",
            f"{m['cv_rmse']:.3f}", f"{m['cv_median_ape']:.1f}"])+r' \\')
    yearly=[]
    for v in cohort[0]['peers'].split('|'):
        d=data[v]
        yearly.append(' & '.join([v.replace('&',r'\&')]+['$%+.1f$'%(100*(d[t]/d[t-1]-1)) for t in range(2023,2027)])+r' \\')
    yearly.append(r'\midrule Median & '+' & '.join('%.1f'%r['median'] for r in cohort)+r' \\')
    yearly.append(r'Geometric growth & '+' & '.join('%.1f'%r['geometric'] for r in cohort)+r' \\')
    plots=[r'\begin{tikzpicture}[x=1cm,y=1cm,font=\sffamily\scriptsize]']
    for j,v in enumerate(['ICLR','ICML','NeurIPS','AAAI','IJCAI','CVPR']):
        group=[z for z in preds if z['model']=='tools90' and z['venue']==v]
        def point(year,n):return '(%.4f,%.4f)'%(.84+.635*(year-2021),2.52*log(n/3000)/log(16))
        plots.append(r'\begin{scope}[xshift=%.2fcm,yshift=%.2fcm]'%(5.28*(j%3),-3.67*(j//3)))
        plots.append(r'\node[anchor=west,font=\sffamily\small\bfseries] at (0,2.78) {'+v+'};')
        for n in (5000,10000,20000,40000):
            plots.append(r'\draw[black!18] '+point(2021,n)+' -- '+point(2027,n)+';')
            plots.append(r'\node[left] at '+point(2021,n)+' {%dk};'%(n//1000))
        for t in range(2021,2028):
            plots.append(r'\node at (%.3f,-.17) {%d};'%(.84+.635*(t-2021),t-2000))
        for field,style in [('actual','black'),('fitted','rust,dashed')]:
            plots.append(r'\draw['+style+',line width=.85pt] '+' -- '.join(point(z['year'],z[field]) for z in group)+';')
        for z in group:
            plots.append(r'\fill '+point(z['year'],z['actual'])+' circle (1.7pt);')
            plots.append(r'\draw[rust,line width=.6pt] '+point(z['year'],z['fitted'])+' circle (2.6pt);')
        plots.append(r'\end{scope}')
    plots.append(r'\end{tikzpicture}')
    for name,lines in [('annualgrowth',yearly),('diagnostics',diagnostics),('jointplot',plots)]:
        (OUT/(name+'.tex')).write_text('\n'.join(lines)+'\n')
