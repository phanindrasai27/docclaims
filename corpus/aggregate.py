#!/usr/bin/env python3
"""Aggregate the per-repository results: distribution, per-type table, cluster bootstrap CIs."""
import glob, json, os, random, sys

BASE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.environ.get('RESULTS_DIR', os.path.join(BASE, 'results'))


def load():
    repos = []
    for p in sorted(glob.glob(os.path.join(RESULTS, '*.json'))):
        if os.path.basename(p) in ('aggregate.json',):
            continue
        d = json.load(open(p))
        if 'summary' not in d:
            continue
        repos.append(d)
    return repos


def stats(repos):
    tot = {'E1': 0, 'E2': 0, 'E3': 0, 'U': 0}
    by_type = {}
    for r in repos:
        s = r['summary']
        for k in tot:
            tot[k] += s.get(k, 0)
        for t, c in s['by_type'].items():
            bt = by_type.setdefault(t, {'E1': 0, 'E2': 0, 'E3': 0, 'U': 0})
            for k in tot:
                bt[k] += c.get(k, 0)
    checkable = tot['E1'] + tot['E2'] + tot['E3']
    met = tot['E1'] + tot['E2']
    return {
        'repos': len(repos),
        'units': sum(tot.values()),
        **tot,
        'checkable': checkable,
        'met': met,
        'met_share_of_checkable': met / checkable if checkable else None,
        'e1_share_of_checkable': tot['E1'] / checkable if checkable else None,
        'e2_share_of_checkable': tot['E2'] / checkable if checkable else None,
        'uncheckable_share': tot['U'] / sum(tot.values()) if sum(tot.values()) else None,
        'by_type': by_type,
    }


def pct(x):
    return 'n/a' if x is None else '%.1f%%' % (100 * x)


def boot(repos, n=1000, seed=7):
    rnd = random.Random(seed)
    keys = ['met_share_of_checkable', 'uncheckable_share', 'e1_share_of_checkable']
    vals = {k: [] for k in keys}
    for _ in range(n):
        samp = [rnd.choice(repos) for _ in repos]
        s = stats(samp)
        for k in keys:
            if s[k] is not None:
                vals[k].append(s[k])
    out = {}
    for k in keys:
        v = sorted(vals[k])
        if v:
            out[k] = [round(v[int(0.025 * len(v))], 4), round(v[int(0.975 * len(v)) - 1], 4)]
    return out


if __name__ == '__main__':
    repos = load()
    inc = [r for r in repos if r.get('verify', {}).get('verified') and r['summary']['n_units'] > 0]
    ex = [r for r in repos if r not in inc]
    s = stats(inc)
    ci = boot(inc)
    out = {
        'n_results': len(repos), 'n_included': len(inc), 'n_excluded': len(ex),
        'excluded': [{'repo': r['summary']['repo'],
                      'verified': r.get('verify', {}).get('verified'),
                      'units': r['summary']['n_units']} for r in ex],
        'pooled': s, 'bootstrap_ci95': ci,
        'strata': {st: stats([r for r in inc if r.get('stratum') == st])
                   for st in sorted({r.get('stratum') for r in inc})},
        'per_repo': [{'repo': r['summary']['repo'], 'stratum': r.get('stratum'),
                      'units': r['summary']['n_units'], 'E1': r['summary']['E1'],
                      'E2': r['summary']['E2'], 'E3': r['summary']['E3'],
                      'U': r['summary']['U']} for r in inc],
    }
    json.dump(out, open(os.path.join(RESULTS, 'aggregate.json'), 'w'), indent=1)
    print('repos included %d, excluded %d, units %d' % (len(inc), len(ex), s['units']))
    print('E1 %d  E2 %d  E3 %d  U %d' % (s['E1'], s['E2'], s['E3'], s['U']))
    print('MET of checkable %s  CI %s' % (pct(s['met_share_of_checkable']), ci.get('met_share_of_checkable')))
    print('E1 share of checkable %s  CI %s' % (pct(s['e1_share_of_checkable']), ci.get('e1_share_of_checkable')))
    print('UNCHECKABLE share %s  CI %s' % (pct(s['uncheckable_share']), ci.get('uncheckable_share')))
    print()
    print('%-14s %5s %5s %5s %5s %7s %7s' % ('type', 'E1', 'E2', 'E3', 'U', 'met%', 'U%'))
    for t, c in sorted(s['by_type'].items(), key=lambda kv: -sum(kv[1].values())):
        ch = c['E1'] + c['E2'] + c['E3']
        tot = ch + c['U']
        print('%-14s %5d %5d %5d %5d %7s %7s' % (
            t, c['E1'], c['E2'], c['E3'], c['U'],
            pct((c['E1'] + c['E2']) / ch) if ch else '-', pct(c['U'] / tot) if tot else '-'))
