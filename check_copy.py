#!/usr/bin/env python3
"""Copy check for the published pages.

Two classes of error this refuses, both of which have already happened once:

1. Overstating the study population. The frame is an 8,000-20,000 star band chosen so the
   population fits inside one enumerable result set. It is not "the most-starred projects"
   and the pages must not say so.
2. Quoting a retired number. Earlier runs produced figures that later runs replaced; a page
   that still carries one is quoting a measurement that no longer exists.

Run: python3 check_copy.py      (exits non-zero on a violation)
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).parent
PAGES = ['README.md', 'paper.md', 'index.html', 'SPEC.md', 'RESULTS.md']

BANNED = [
    (r'most[- ]starred', 'the frame is an 8,000-20,000 star band, not "most-starred"'),
    (r'\btop[- ]starred\b', 'the frame is an 8,000-20,000 star band, not "top-starred"'),
    (r'\bthe most popular (Python|TypeScript) projects\b', 'the frame is a star band, not a popularity ranking'),
    (r'\d+(?:\.\d+)?% of what (?:it|a project|the project|they) claims',
     'state the denominator: the share is of checkable claims, not of all claims'),
    (r'behind anything\b',
     'say "no check behind any checkable claim": the denominator is the checkable claims'),
]

# Superseded figures, with the run that produced them. None may appear on a page.
RETIRED = {
    '12.1%': 'uncheckable share, run 1 (no prose filter)',
    '45.1%': 'MET share, run 1',
    '52.7%': 'MET share, 31-repository partial run',
    '5.9%': 'uncheckable share, run 3',
    '7.1%': 'E1 share, run 1',
}


# Each grade's row label must say what the grade means without help from the paragraph above.
LABEL_RULES = {
    'E1': 'executed',
    'E2': 'equivalent check',
    'E3': 'nothing checks it',
    'U': 'no command could settle it',
}

CHECKABLE = 2646      # run 5: E1 + E2 + E3
UNITS = 2757
COUNTS = {121: 'E1', 1184: 'E2', 1341: 'E3'}


def share_failures(name, text):
    """Every "<count> (<pct>%)" pair must match the share of the checkable claims."""
    out = []
    for count, label in COUNTS.items():
        for m in re.finditer(r'%s\s*\(([0-9.]+)%%\)' % format(count, ','), text):
            stated = float(m.group(1))
            expected = round(100.0 * count / CHECKABLE, 1)
            if abs(stated - expected) > 0.05:
                out.append('%s: %s says %s%% but %d/%d is %.1f%%' %
                           (name, label, m.group(1), count, CHECKABLE, expected))
    for line in text.splitlines():
        if '|' not in line:
            continue
        for count, label in COUNTS.items():
            if format(count, ',') not in line:
                continue
            for pct in re.findall(r'([0-9]+\.[0-9])%', line):
                expected = round(100.0 * count / CHECKABLE, 1)
                if abs(float(pct) - expected) > 0.05:
                    out.append('%s: table row for %s says %s%% but %d/%d is %.1f%%' %
                               (name, label, pct, count, CHECKABLE, expected))
    return out


def main():
    failures = []
    for name in PAGES:
        path = ROOT / name
        if not path.exists():
            failures.append('%s: missing' % name)
            continue
        text = path.read_text()
        for pattern, why in BANNED:
            for m in re.finditer(pattern, text, re.I):
                line = text[:m.start()].count('\n') + 1
                failures.append('%s:%d: "%s" - %s' % (name, line, m.group(0), why))
        failures.extend(share_failures(name, text))
        for line in text.splitlines():
            if not line.startswith('|'):
                continue
            for grade, must in LABEL_RULES.items():
                if re.match(r'^\|\s*\**%s\**\s*[-\u2013|]' % grade, line) and must not in line.lower():
                    failures.append('%s: the %s row does not say "%s" in its own label' %
                                    (name, grade, must))
        for value, why in RETIRED.items():
            if value in text:
                line = text[:text.index(value)].count('\n') + 1
                failures.append('%s:%d: retired number %s (%s)' % (name, line, value, why))
    if failures:
        print('copy check FAILED')
        for f in failures:
            print('  ' + f)
        return 1
    print('copy check passed: %d pages, %d banned phrases, %d retired numbers' %
          (len(PAGES), len(BANNED), len(RETIRED)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
