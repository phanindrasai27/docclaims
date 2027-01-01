#!/usr/bin/env python3
"""Verify each checkout, run the instrument, save the result, free the disk."""
import json, os, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor, as_completed

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(BASE))
import docclaims  # noqa: E402

REPO_DIR = os.path.join(BASE, 'repos')
RES_DIR = os.path.join(BASE, 'results')
os.makedirs(RES_DIR, exist_ok=True)


def verify(dest):
    def git(*args):
        return subprocess.run(['git', '-C', dest] + list(args), capture_output=True, text=True, timeout=90)
    head = git('rev-parse', 'HEAD').stdout.strip()
    porc = git('status', '--porcelain').stdout.strip()
    try:
        lsr = git('ls-remote', 'origin', 'HEAD').stdout.split()
    except subprocess.TimeoutExpired:
        lsr = []
    remote = lsr[0] if lsr else ''
    has_readme = any(f.lower().startswith('readme') for f in os.listdir(dest))
    return {
        'head': head[:40], 'remote': remote[:40],
        'clean': porc == '', 'readme': has_readme,
        'verified': bool(head and head == remote and porc == '' and has_readme),
    }


def work(item):
    full = item['full_name']
    dest = os.path.join(REPO_DIR, full.replace('/', '__'))
    out_path = os.path.join(RES_DIR, full.replace('/', '__') + '.json')
    if os.path.exists(out_path):
        return full, 'done-already', ''
    if not os.path.isdir(os.path.join(dest, '.git')):
        return full, 'missing-clone', ''
    try:
        v = verify(dest)
    except Exception as e:
        v = {'verified': False, 'error': str(e)[:200]}
    try:
        res = docclaims.analyse(dest, full)
    except Exception as e:
        return full, 'analysis-error', str(e)[:200]
    res['stratum'] = item['language']
    res['stars'] = item['stargazers_count']
    res['size_kb'] = item['size']
    res['verify'] = v
    json.dump(res, open(out_path, 'w'), indent=1)
    shutil.rmtree(dest, ignore_errors=True)
    s = res['summary']
    return full, 'ok', 'units=%d E1=%d E2=%d E3=%d U=%d docs=%d verified=%s' % (
        s['n_units'], s['E1'], s['E2'], s['E3'], s['U'], s['n_docs'], v.get('verified'))


if __name__ == '__main__':
    items = json.load(open(os.path.join(BASE, 'sample.json')))['sampled']
    lo, hi = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (0, len(items))
    with ThreadPoolExecutor(max_workers=12) as ex:
        futs = {ex.submit(work, it): it for it in items[lo:hi]}
        for f in as_completed(futs):
            full, status, detail = f.result()
            print(status, full, detail, flush=True)
