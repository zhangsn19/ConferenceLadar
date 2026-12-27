"""Refresh public source cross-checks without altering frozen publication data."""
import argparse
import csv
import html
import re
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from reproduce import read


def cells(row):
    return [' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', x)).split())
            for x in re.findall(r'<td\b[^>]*>(.*?)</td>', row, re.I | re.S)]


def extract(text, vendor):
    result = {}
    for row in re.findall(r'<tr\b[^>]*>(.*?)</tr>', text, re.I | re.S):
        cols = cells(row)
        if len(cols) < 2:
            continue
        m = re.match(r'^(?:ICLR )?(20\d\d)\b', cols[0])
        if not m:
            continue
        year = int(m[1])
        # OpenAccept lists the research track before ADS on the KDD page.
        for field, j in ([('total', 1), ('withdrawn', 8), ('desk_rejected', 10)]
                         if vendor == 'Paper Copilot' else [('total', 1)]):
            if len(cols) > j:
                hit = re.match(r'^(\d[\d,]*)', cols[j])
                if hit:
                    result.setdefault((year, field), int(hit[1].replace(',', '')))
    return result


def fetch(url):
    try:
        body = subprocess.check_output(['curl', '-fsSL', '--max-time', '25', '--retry-all-errors','--retry-delay','1','--retry', '4', url],
                                       stderr=subprocess.DEVNULL)
        if body.startswith(b'%PDF'):
            with tempfile.TemporaryDirectory() as t:
                f = Path(t)/'report.pdf'
                f.write_bytes(body)
                from pypdf import PdfReader
                return ' '.join(p.extract_text() for p in PdfReader(f).pages)
        return body.decode('utf-8','replace')
    except (OSError, ImportError, subprocess.CalledProcessError):
        return ''


def run(path):
    entries = []
    for name in ('counts', 'iclr', 'status'):
        for r in read(name+'.csv'):
            url = r['source']
            vendor = ('Paper Copilot' if name != 'counts' else
                      'OpenAccept' if 'openaccept.org' in url else 'Organizer')
            for field in (['withdrawn','desk_rejected'] if name == 'status' else ['total']):
                entries.append((name, r.get('venue','ICLR'), int(r['year']), field,
                                int(r.get(field) or r['count']), vendor, url))
    urls = sorted({e[-1] for e in entries})
    with ThreadPoolExecutor(max_workers=3) as pool:
        pages = dict(zip(urls, pool.map(fetch, urls)))
    for url in urls:
        if not pages[url]:
            pages[url] = fetch(url)
    with open(path,'w', newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(['file','venue','year','field','frozen','extracted','vendor','check','source'])
        for name,v,y,k,n,vendor,url in entries:
            page = pages[url]
            value = ''
            if not page:
                state = 'unavailable'
            elif vendor == 'Organizer':
                # A literal number is weaker evidence than a structured year/count pair.
                text = html.unescape(re.sub(r'<[^>]+>', ' ', page)).replace(',', '')
                state = 'number_present' if re.search(rf'\b{n}\b',text) else 'manual_review'
            else:
                value = extract(page,vendor).get((y,k),'')
                state = 'match' if value == n else 'missing' if value == '' else 'different'
            w.writerow([name,v,y,k,n,value,vendor,state,url])


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output', default='live-audit.csv')
    run(p.parse_args().output)
