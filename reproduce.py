"""Offline replication. Requires Python 3.10+ standard library only."""
import csv
import hashlib
from fractions import Fraction
from math import exp, expm1, fsum, log, sqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA, OUT = ROOT / 'data', ROOT / 'results'
# Two-sided 95% intervals. Quantiles of Student t at 0.975 by residual df.
T = {1: 12.706204736, 2: 4.302652730, 3: 3.182446305, 4: 2.776445105}


def read(name):
    with (DATA / name).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def save(name, rows):
    with (OUT / name).open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        for row in rows:
            writer.writerow({k: round(x, 8) if isinstance(x, float) else x
                             for k, x in row.items()})


def load():
    for line in (DATA / 'SHA256SUMS').read_text().splitlines():
        digest, name = line.split()
        if hashlib.sha256((DATA / name).read_bytes()).hexdigest() != digest:
            raise ValueError('Input changed: ' + name)
    data = {}
    for r in read('counts.csv') + read('iclr.csv'):
        v = r.get('venue', 'ICLR')
        if 'count' in r and v == 'ICLR':
            v = 'ICLR_OA'
        series = data.setdefault(v, {})
        t = int(r['year'])
        n = int(r.get('count') or r['total'])
        if t in series or n <= 0:
            raise ValueError((v, t, n))
        series[t] = n
    return data


def inverse(matrix):
    """Exact Gauss-Jordan inverse for small integer Gram matrices."""
    n = len(matrix)
    a = [[Fraction(z) for z in row] + [Fraction(i == j) for j in range(n)]
         for i, row in enumerate(matrix)]
    for i in range(n):
        j = next((j for j in range(i, n) if a[j][i]), None)
        if j is None:
            raise ValueError('Rank-deficient design')
        a[i], a[j] = a[j], a[i]
        a[i] = [z / a[i][i] for z in a[i]]
        for j in range(n):
            if j != i:
                a[j] = [x - a[j][i] * z for x, z in zip(a[j], a[i])]
    return [row[n:] for row in a]


def dot(a, b):
    return fsum(x*y for x, y in zip(a, b))


def fit(series, cutoff, pre=4, post=1, spec='linear'):
    xs = list(range(-pre, post))
    y = [log(series[cutoff+x]) for x in xs]
    X = []
    for x in xs:
        d = int(x >= 0)
        extra = {'linear': [], 'quadratic': [x*x], 'split': [x*d]}[spec]
        X.append([1, x, d] + extra)
    cols = list(zip(*X))
    gram = [[sum(x*y for x, y in zip(a, b)) for b in cols] for a in cols]
    inv = inverse(gram)
    df = len(y) - len(cols)
    if df not in T:
        raise ValueError('Unsupported residual degrees of freedom')
    beta = [dot(row, [dot(z, y) for z in cols]) for row in inv]
    rss = fsum((u-dot(row, beta))**2 for u, row in zip(y, X))
    se = sqrt(rss * inv[2][2] / df)
    tau = beta[2]
    return dict(cutoff=cutoff, pre=pre, post=post, spec=spec, df=df,
                alpha=beta[0], slope=beta[1], tau=tau, extra=beta[3] if len(beta)>3 else 0,
                se=se, baseline=exp(beta[0]), gap_pct=100*expm1(tau),
                lower95=100*expm1(tau-T[df]*se), upper95=100*expm1(tau+T[df]*se))


def models(data):
    for event in read('events.csv'):
        v, c = event['venue'], int(event['cutoff'])
        series = data[v]
        for k in (3, 4, 5):
            for h, s in [(1, 'linear'), (1, 'quadratic'), (2, 'split'), (2, 'linear')]:
                if (h == 2 and v != 'CVPR') or (s == 'quadratic' and k < 4):
                    continue
                yield dict(venue=v, test='event', **fit(series, c, k, h, s))
            for fake in range(min(series)+k, c):
                yield dict(venue=v, test='placebo', **fit(series, fake, k))


def main():
    data = load()
    OUT.mkdir(exist_ok=True)
    estimates = list(models(data))
    save('estimates.csv', estimates)
    status = {int(r['year']): r for r in read('status.csv')}
    raw = data['ICLR']
    checks = []
    for name, keys in [('total', []), ('minus_desk', ['desk_rejected']),
                       ('minus_both', ['desk_rejected', 'withdrawn'])]:
        a, b = [raw[t]-sum(int(status[t][k]) for k in keys) for t in (2026, 2027)]
        checks.append(dict(definition=name, before=a, after=b, change=b-a, pct=100*(b/a-1)))
    save('status.csv', checks)
    annual = []
    for v, series in data.items():
        for t, n in sorted(series.items()):
            annual.append(dict(venue=v, year=t, count=n,
                               yoy_pct=100*(n/series[t-1]-1) if t-1 in series else ''))
    save('annual.csv', annual)
    from figures import render
    from coverage_panel import render_panel
    render_panel(data)
    import fixed_effects
    fixed_effects.render(data)
    import timing
    timing.render(data)
    import longitudinal
    longitudinal.render(data)
    render(data, estimates, checks)
    print(len(annual), 'series-year rows including alternatives;', len(estimates), 'model fits')
    print(checks)


if __name__ == '__main__':
    main()
