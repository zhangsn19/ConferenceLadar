"""Write manuscript inputs from unrounded model objects."""
from math import log, exp
from pathlib import Path

OUT = Path(__file__).resolve().parent / 'results'


def render(data, fits, checks):
    def pick(v, k=4, spec='linear', post=1):
        return next(r for r in fits if r['test']=='event' and r['venue']==v
                    and r['pre']==k and r['spec']==spec and r['post']==post)
    table = []
    for v in ['ICLR', 'CVPR', 'IJCAI', 'NDSS', 'S&P', 'ICLR_OA']:
        m = pick(v)
        label = {'S&P':r'S\&P','ICLR_OA':'ICLR (OA)'}.get(v, v)
        cells = [label, str(m['cutoff'])]
        cells += [f"${pick(v,k)['gap_pct']:+.1f}$" for k in (3,4,5)]
        cells += [f"$[{m['lower95']:+.1f}, {m['upper95']:+.1f}]$"]
        table.append(' & '.join(cells)+r' \\')
    (OUT/'table.tex').write_text('\n'.join(table)+'\n')
    chart = [r'\begin{tikzpicture}[x=1cm,y=1cm,font=\sffamily\footnotesize]']
    for j, (v, c, last) in enumerate([('ICLR',2027,0), ('CVPR',2025,1)]):
        def X(x): return 1.0 + 6.05*(x+4)/(last+4)
        def Y(n): return 4.05*log(n/4000)/log(13)
        chart.append(r'\begin{scope}[xshift='+str(8.2*j)+'cm]')
        chart.append(r'\node[anchor=west,font=\sffamily\bfseries] at (0,4.56) {'+
                     ('a    ICLR' if not j else 'b    CVPR')+'};')
        for n in [5000,10000,20000,40000]:
            chart.append(rf'\draw[black!16] (0.85,{Y(n):.4f}) -- (7.28,{Y(n):.4f});')
            chart.append(rf'\node[left] at (.85,{Y(n):.4f}) {{{n//1000}k}};')
        chart.append(rf'\draw[dotted] ({X(0)},0) -- ({X(0)},4.18);')
        for spec, col in [('linear','tealblue'),('quadratic','rust')]:
            r = pick(v,4,spec)
            for start, end, style in [(-4,-1,'solid'),(-1,last,'dashed')]:
                pts = []
                for i in range(41):
                    x = start+(end-start)*i/40
                    y = exp(r['alpha']+x*r['slope']+r['extra']*x*x)
                    pts.append(f'({X(x):.4f},{Y(y):.4f})')
                chart.append(rf'\draw[{col},line width=1pt,{style}] '+' -- '.join(pts)+';')
        for x in range(-4,last+1):
            n = data[v][c+x]
            chart.append(rf'\fill ({X(x)},{Y(n):.4f}) circle (2pt);')
            chart.append(rf'\node at ({X(x)},-.22) {{{c+x}}};')
            if x==0:
                chart.append(rf'\node[above left] at ({X(x)},{Y(n):.4f}) {{\textbf{{{n:,}}}}};')
        chart.append(r'\end{scope}')
    chart.append(r'\end{tikzpicture}')
    (OUT/'trends.tex').write_text('\n'.join(chart)+'\n')
    vals = dict(Count=checks[0]['after'],Added=checks[0]['change'],
                Forecast=round(pick('ICLR')['baseline']),
                Curved=round(pick('ICLR',4,'quadratic')['baseline']))
    lines = [rf'\newcommand{{\{key}}}{{{val:,}}}' for key,val in vals.items()]
    for key, val in [('Growth',checks[0]['pct']), ('NetGrowth',checks[2]['pct']),
                     ('Step',pick('ICLR')['gap_pct']), ('Bend',pick('ICLR',4,'quadratic')['gap_pct'])]:
        lines.append(rf'\newcommand{{\{key}}}{{{val:.1f}\%}}')
    focal = pick('ICLR')
    for key, field, digits in [('LogBase','alpha',5), ('LogSlope','slope',5),
                               ('LogJump','tau',5), ('JumpNumber','gap_pct',1)]:
        lines.append(rf'\newcommand{{\{key}}}{{{focal[field]:.{digits}f}}}')
    (OUT/'numbers.tex').write_text('\n'.join(lines)+'\n')

    dots = [r'\begin{tikzpicture}[x=0.095cm,y=.45cm,font=\sffamily\footnotesize]']
    for mark in range(-40,101,20):
        dots.append(rf'\draw[black!18] ({mark},.65) -- ({mark},5.4);')
        dots.append(rf'\node at ({mark},.1) {{{mark}\%}};')
    dots.append(r'\draw[black!55] (0,.65) -- (0,5.4);')
    for y, v in enumerate(['S&P','NDSS','IJCAI','CVPR','ICLR'],1):
        label = v.replace('&',r'\&')
        dots.append(rf'\node[left] at (-41,{y}) {{{label}}};')
        for r in fits:
            if (r['venue'],r['pre'],r['test']) == (v,4,'placebo'):
                dots.append(rf"\draw[black!55] ({r['gap_pct']:.4f},{y}) circle (2.1pt);")
        x = pick(v)['gap_pct']
        dots.append(rf'\fill[tealblue] ({x:.4f},{y}) circle (3pt);')
    dots.append(r'\end{tikzpicture}')
    (OUT/'placebos.tex').write_text('\n'.join(dots)+'\n')
