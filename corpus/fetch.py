#!/usr/bin/env python3
"""Resumable enumerator for the pre-registered corpus frames."""
import json, os, sys, time, urllib.parse, urllib.request, datetime

Q = {'python': 'language:python stars:8000..19999 fork:false archived:false pushed:>2026-01-01',
     'typescript': 'language:typescript stars:8000..19999 fork:false archived:false pushed:>2026-01-01'}
KEEP = ('full_name', 'stargazers_count', 'size', 'language', 'pushed_at', 'archived',
        'fork', 'default_branch', 'description', 'html_url')
BASE = os.path.dirname(os.path.abspath(__file__))
BUDGET = float(os.environ.get('FETCH_BUDGET', '95'))
t0 = time.time()


def get(url):
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={'Accept': 'application/vnd.github+json',
                                                       'User-Agent': 'docclaims-research'})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except Exception as e:
            print('  retry %d: %s' % (attempt, e), file=sys.stderr)
            if time.time() - t0 > BUDGET - 25:
                raise SystemExit('budget')
            time.sleep(30)
    raise SystemExit('failed ' + url)


for lang, q in Q.items():
    meta_path = os.path.join(BASE, 'frame_%s.json' % lang)
    if os.path.exists(meta_path):
        print(lang, 'frame already complete')
        continue
    pages = {}
    for page in range(1, 11):
        p = os.path.join(BASE, 'pages_%s_%02d.json' % (lang, page))
        if os.path.exists(p):
            pages[page] = json.load(open(p))
        else:
            if time.time() - t0 > BUDGET - 12:
                print(lang, 'page', page, 'deferred (budget)')
                break
            u = ('https://api.github.com/search/repositories?q=' + urllib.parse.quote(q)
                 + '&sort=stars&order=desc&per_page=100&page=%d' % page)
            d = get(u)
            json.dump(d, open(p, 'w'))
            pages[page] = d
            print(lang, 'page', page, 'items', len(d['items']), 'total', d['total_count'])
            time.sleep(8)
    if not pages:
        continue
    if len(pages) < 10:
        last = pages[max(pages)]
        if len(pages) * 100 >= last['total_count']:
            pass
        else:
            continue
    items = []
    for page in sorted(pages):
        items += pages[page]['items']
    total = pages[1]['total_count']
    out = {'query': q, 'fetched_at': datetime.datetime.now().isoformat(),
           'total_count': total,
           'items': [{k: it.get(k) for k in KEEP} for it in items[:total]]}
    json.dump(out, open(meta_path, 'w'), indent=1)
    print(lang, 'COMPLETE total', total, 'enumerated', len(out['items']))
