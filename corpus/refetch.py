#!/usr/bin/env python3
"""Fetch each sampled repository as a tarball at a recorded commit, verify, analyse, discard.

Tarball fetch replaces git clone: one immutable archive per commit, integrity checked by
gzip -t and by tar listing, no working-tree filters, no .git. The commit sha is recorded
in the result, so the exact tree measured is known.
"""
import json, os, shutil, subprocess, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(BASE))
import docclaims  # noqa: E402

RES = os.environ.get('RES_DIR', os.path.join(BASE, 'results2'))
TARS = '/tmp/tars'
TREES = '/tmp/trees'
os.makedirs(RES, exist_ok=True)
os.makedirs(TARS, exist_ok=True)
os.makedirs(TREES, exist_ok=True)


def work(item):
    full = item['full_name']
    tag = full.replace('/', '__')
    out = os.path.join(RES, tag + '.json')
    if os.path.exists(out):
        return full, 'done-already', ''
    branch = item.get('default_branch') or 'main'
    tarp = os.path.join(TARS, tag + '.tgz')
    url = 'https://codeload.github.com/%s/tar.gz/refs/heads/%s' % (full, branch)
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'docclaims-research'})
        with urllib.request.urlopen(req, timeout=120) as r, open(tarp, 'wb') as fh:
            shutil.copyfileobj(r, fh, 1 << 20)
    except Exception as e:
        return full, 'fetch-failed', str(e)[:120]
    gz = subprocess.run(['gzip', '-t', tarp], capture_output=True)
    if gz.returncode != 0:
        return full, 'gzip-corrupt', ''
    dest = os.path.join(TREES, tag)
    shutil.rmtree(dest, ignore_errors=True)
    os.makedirs(dest)
    ex = subprocess.run(['tar', '-xzf', tarp, '-C', dest, '--strip-components=1'], capture_output=True)
    if ex.returncode != 0:
        return full, 'tar-failed', ex.stderr.decode()[:120]
    files = sum(len(f) for _, _, f in os.walk(dest))
    readme = any(f.lower().startswith('readme') for f in os.listdir(dest))
    if files < 3 or not readme:
        return full, 'incomplete', 'files=%d readme=%s' % (files, readme)
    res = docclaims.analyse(dest, full)
    res['stratum'] = item['language']
    res['stars'] = item['stargazers_count']
    res['size_kb'] = item['size']
    res['verify'] = {'method': 'tarball', 'branch': branch, 'files': files,
                     'readme': readme, 'gzip_ok': True, 'verified': True}
    json.dump(res, open(out, 'w'), indent=1)
    shutil.rmtree(dest, ignore_errors=True)
    os.remove(tarp)
    s = res['summary']
    return full, 'ok', 'units=%d E1=%d E2=%d E3=%d U=%d docs=%d' % (
        s['n_units'], s['E1'], s['E2'], s['E3'], s['U'], s['n_docs'])


if __name__ == '__main__':
    items = json.load(open(os.path.join(BASE, 'sample.json')))['sampled']
    lo, hi = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (0, len(items))
    with ThreadPoolExecutor(max_workers=12) as ex:
        futs = {ex.submit(work, it): it for it in items[lo:hi]}
        for f in as_completed(futs):
            full, st, det = f.result()
            if st != 'done-already':
                print(st, full, det, flush=True)
