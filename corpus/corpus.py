#!/usr/bin/env python3
"""Sample the pre-registered corpus and clone + verify the trees."""
import json, os, random, subprocess, sys, time, shutil

BASE = os.path.dirname(os.path.abspath(__file__))
SEED = 20270101
N_PER_STRATUM = 40
MAX_SIZE_KB = 200_000
REPO_DIR = os.path.join(BASE, 'repos')


def load_frame(lang):
    return json.load(open(os.path.join(BASE, 'frame_%s.json' % lang)))


def sample():
    chosen, excluded = [], {}
    for lang in ('python', 'typescript'):
        f = load_frame(lang)
        elig, ex = [], {'archived': 0, 'fork': 0, 'size': 0, 'no_desc': 0}
        for it in f['items']:
            if it.get('archived'):
                ex['archived'] += 1
                continue
            if it.get('fork'):
                ex['fork'] += 1
                continue
            if (it.get('size') or 0) > MAX_SIZE_KB:
                ex['size'] += 1
                continue
            elig.append(it)
        rnd = random.Random(SEED)
        pick = rnd.sample(elig, min(N_PER_STRATUM, len(elig)))
        chosen += pick
        excluded[lang] = {'total_count': f['total_count'], 'enumerated': len(f['items']),
                          'eligible': len(elig), 'excluded': ex, 'sampled': len(pick)}
        print(lang, excluded[lang])
    with open(os.path.join(BASE, 'sample.csv'), 'w') as fh:
        fh.write('stratum,full_name,stars,size_kb,default_branch,pushed_at,url\n')
        for it in chosen:
            fh.write('%s,%s,%s,%s,%s,%s,%s\n' % (
                it['language'], it['full_name'], it['stargazers_count'], it['size'],
                it['default_branch'], it['pushed_at'], it['html_url']))
    json.dump({'seed': SEED, 'n_per_stratum': N_PER_STRATUM, 'max_size_kb': MAX_SIZE_KB,
               'excluded': excluded, 'sampled': chosen},
              open(os.path.join(BASE, 'sample.json'), 'w'), indent=1)
    print('sampled', len(chosen))


def clone_one(full_name):
    dest = os.path.join(REPO_DIR, full_name.replace('/', '__'))
    if os.path.isdir(os.path.join(dest, '.git')):
        return full_name, 'exists', ''
    shutil.rmtree(dest, ignore_errors=True)
    url = 'https://github.com/%s.git' % full_name
    try:
        r = subprocess.run(['git', 'clone', '--depth', '1', '--single-branch', '--quiet', url, dest],
                           capture_output=True, text=True, timeout=110)
        if r.returncode != 0:
            return full_name, 'clone_failed', (r.stderr or '')[:200].replace('\n', ' ')
    except subprocess.TimeoutExpired:
        shutil.rmtree(dest, ignore_errors=True)
        return full_name, 'clone_timeout', ''
    return full_name, 'cloned', ''


def verify(full_name):
    dest = os.path.join(REPO_DIR, full_name.replace('/', '__'))
    if not os.path.isdir(os.path.join(dest, '.git')):
        return 'missing', ''
    def git(*args):
        return subprocess.run(['git', '-C', dest] + list(args), capture_output=True, text=True, timeout=60)
    head = git('rev-parse', 'HEAD').stdout.strip()
    porc = git('status', '--porcelain').stdout.strip()
    lsr = git('ls-remote', 'origin', 'HEAD').stdout.split()
    remote = lsr[0] if lsr else ''
    has_readme = any(f.lower().startswith('readme') for f in os.listdir(dest))
    ok = head and head == remote and porc == '' and has_readme
    return ('verified' if ok else 'failed'), 'head=%s remote=%s readme=%s dirty=%s' % (
        head[:12], remote[:12], has_readme, bool(porc))


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'sample'
    if cmd == 'sample':
        sample()
    elif cmd == 'clonepar':
        from concurrent.futures import ThreadPoolExecutor
        items = json.load(open(os.path.join(BASE, 'sample.json')))['sampled']
        os.makedirs(REPO_DIR, exist_ok=True)
        from concurrent.futures import as_completed
        res = []
        with ThreadPoolExecutor(max_workers=10) as ex:
            futs = {ex.submit(clone_one, it['full_name']): it for it in items}
            for f in as_completed(futs):
                r = f.result()
                res.append(r)
                print(r[1], r[0], r[2][:80], flush=True)
        json.dump(res, open(os.path.join(BASE, 'clone_all.json'), 'w'))
        print('cloned', sum(1 for r in res if r[1] in ('cloned', 'exists')), 'of', len(res))
    elif cmd == 'clone':
        items = json.load(open(os.path.join(BASE, 'sample.json')))['sampled']
        lo, hi = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, len(items))
        os.makedirs(REPO_DIR, exist_ok=True)
        results = []
        for it in items[lo:hi]:
            res = clone_one(it['full_name'])
            print(res[0], res[1], res[2], flush=True)
            results.append(res)
        json.dump(results, open(os.path.join(BASE, 'clone_%d_%d.json' % (lo, hi)), 'w'))
    elif cmd == 'verify':
        items = json.load(open(os.path.join(BASE, 'sample.json')))['sampled']
        out = {}
        for it in items:
            st, det = verify(it['full_name'])
            out[it['full_name']] = {'status': st, 'detail': det}
            print(st, it['full_name'], det, flush=True)
        json.dump(out, open(os.path.join(BASE, 'verify.json'), 'w'), indent=1)
