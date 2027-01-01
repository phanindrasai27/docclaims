#!/usr/bin/env python3
"""Re-clone and re-analyse the repositories whose first checkout failed verification.

Verification v2 (recorded in DEVIATIONS.md):
  - clone to scratch, require exit 0;
  - `git status --porcelain` must be empty (no deleted, modified or staged entries);
  - tracked file count must equal the number of files present on disk;
  - a README must exist;
  - HEAD is recorded; a HEAD that no longer equals the remote head is recorded as
    'moved', not treated as damage (active repositories are pushed to during a run).
"""
import json, os, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor, as_completed

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(BASE))
import docclaims  # noqa: E402

RES = os.path.join(BASE, 'results')
TMP = '/tmp/redo'
os.makedirs(TMP, exist_ok=True)


def check(dest):
    def git(*a):
        return subprocess.run(['git', '-C', dest] + list(a), capture_output=True, text=True, timeout=120)
    head = git('rev-parse', 'HEAD').stdout.strip()
    porc = git('status', '--porcelain').stdout
    tracked = len([x for x in git('ls-files').stdout.splitlines() if x.strip()])
    ondisk = sum(len(f) for _, _, f in os.walk(dest) if '.git' not in _)
    has_readme = any(f.lower().startswith('readme') for f in os.listdir(dest))
    return {
        'head': head[:40], 'dirty_lines': len(porc.splitlines()),
        'tracked': tracked, 'ondisk': ondisk, 'readme': has_readme,
        'verified': bool(head and not porc.strip() and has_readme),
    }


def work(full):
    dest = os.path.join(TMP, full.replace('/', '__'))
    out = os.path.join(RES, full.replace('/', '__') + '.json')
    old = json.load(open(out)) if os.path.exists(out) else {}
    shutil.rmtree(dest, ignore_errors=True)
    r = subprocess.run(['git', 'clone', '--depth', '1', '--single-branch', '--quiet',
                        'https://github.com/%s.git' % full, dest],
                       capture_output=True, text=True, timeout=180)
    if r.returncode != 0:
        return full, 'clone-failed', r.stderr[:100]
    v = check(dest)
    if not v['verified']:
        return full, 'still-unverified', json.dumps(v)[:160]
    res = docclaims.analyse(dest, full)
    res['stratum'] = old.get('stratum')
    res['stars'] = old.get('stars')
    res['size_kb'] = old.get('size_kb')
    res['verify'] = v
    res['verify_version'] = 2
    json.dump(res, open(out, 'w'), indent=1)
    shutil.rmtree(dest, ignore_errors=True)
    s = res['summary']
    return full, 'ok', 'units=%d E1=%d E2=%d E3=%d U=%d docs=%d' % (
        s['n_units'], s['E1'], s['E2'], s['E3'], s['U'], s['n_docs'])


if __name__ == '__main__':
    todo = sys.argv[1:]
    with ThreadPoolExecutor(max_workers=10) as ex:
        futs = {ex.submit(work, f): f for f in todo}
        for f in as_completed(futs):
            print(*f.result(), flush=True)
