# How much of what a project claims about itself is backed by a check?

Run 5, 2027-01-01, final for this dataset. Instrument `docclaims.py` (static: never executes project code). Design: PREREGISTRATION.md. Every change after freezing: DEVIATIONS.md.

## Corpus

- Frame A (Python): `language:python stars:8000..19999 fork:false archived:false pushed:>2026-01-01` - 728 repositories enumerated; 602 eligible after the pre-registered >200 MB exclusion.
- Frame B (TypeScript): same filter - 631 enumerated; 472 eligible.
- Sample: `random.Random(20270101).sample(eligible, 40)` per stratum, 80 total; 79 fetched and measured, 1 never verified.
- Included: 71 repositories; 8 excluded (no extractable claim or failed verification).

## Distribution (pooled, 2757 claim units)

| outcome | units | share |
|---|---|---|
| E1 - the documentation itself is executed by a test | 121 | 4.6% of checkable claims |
| E2 - an equivalent check exists elsewhere (a test, the CI matrix, the licence file) | 1184 | 44.7% of checkable claims |
| E3 - checkable in principle, but nothing checks it | 1341 | 50.7% of checkable claims |
| U - not checkable in principle: no command could settle it | 111 | 4.0% of all units (NOT RELIABLE, see audits) |

- MET share of checkable claims: 49.3%, 95% cluster bootstrap [38.5%, 61.1%]
- E1 share: 4.6% [0.0%, 15.7%]
- Per repository: median met share 31.2%, mean 36.2%, IQR 0.0%-60.0%; 21 of 71 repositories have no check behind any checkable claim; 2 of 71 execute any documentation as written.

## By claim type

| type | units | E1 | E2 | E3 | U | met share |
|---|---|---|---|---|---|---|
| CONFIG | 822 | 0 | 105 | 717 | 0 | 12.8% |
| USAGE | 608 | 119 | 415 | 74 | 0 | 87.8% |
| CAPABILITY | 535 | 0 | 271 | 264 | 0 | 50.7% |
| CLI | 392 | 0 | 358 | 34 | 0 | 91.3% |
| OUTPUT | 124 | 2 | 0 | 122 | 0 | 1.6% |
| INSTALL | 75 | 0 | 4 | 71 | 0 | 5.3% |
| COMPAT | 58 | 0 | 8 | 50 | 0 | 13.8% |
| STATUS | 45 | 0 | 0 | 0 | 45 | - |
| SECURITY_EVAL | 26 | 0 | 0 | 0 | 26 | - |
| QUALITY | 23 | 0 | 0 | 0 | 23 | - |
| PERF_EVAL | 11 | 0 | 0 | 0 | 11 | - |
| SECURITY_OBS | 10 | 0 | 9 | 1 | 0 | 90.0% |
| ENDORSE | 6 | 0 | 0 | 0 | 6 | - |
| DEPS | 6 | 0 | 3 | 3 | 0 | 50.0% |
| LICENSE | 5 | 0 | 4 | 1 | 0 | 80.0% |
| DEPS_OBS | 4 | 0 | 4 | 0 | 0 | 100.0% |
| SCALE | 4 | 0 | 2 | 2 | 0 | 50.0% |
| PERF_NUM | 2 | 0 | 0 | 2 | 0 | 0.0% |
| METRIC | 1 | 0 | 1 | 0 | 0 | 100.0% |

## The three audits, and what they settle

| run | checkable bucket | uncheckable bucket | kappa |
|---|---|---|---|
| 1 | 29/30 correct, 1 not a claim | 9/30 uncheckable, 4 checkable, 17 not claims | 0.757 |
| 3 | 30/30 correct, 0 not a claim | 11/30 uncheckable, 11 checkable, 8 not claims | 0.536 |
| 5 | 29/30 correct, 1 not a claim | 9/30 uncheckable, 14 checkable, 7 not claims | 0.418 |

What this settles:
- The checkable side is stable and clean: across three independent blind samples, 88 of 90 units the instrument called checkable were claims and checkable in principle. The E1/E2/E3 distribution rests on that side and is the finding.
- The uncheckable side is not reliable: only about a third of the units the instrument calls uncheckable survive a blind read, and adding patterns did not fix it (kappa 0.757 -> 0.536 -> 0.418). The remaining errors are semantic: a sentence that carries an evaluative word and a behavioural statement at once ("ioredis sends commands one by one", "P2P sync is supported, commonlib owns the transport lifecycle") is typed by the evaluative word. That is not a rule-set gap; it is a limit of mechanical classification at sentence granularity.
- Therefore the paper reports the checkable side and reports the uncheckable share as not measured, with the audit numbers that say why. The U column stays in the data and out of the claims.

## What the method cannot see

- It measures whether a check exists, not whether it passes.
- Code comments and docstrings are out of scope; only README and docs/.
- Static only: no project code is executed.
- E2 for USAGE/CLI is an API-coverage proxy, not a documentation test. The honest headline is E1 and the per-repository median.
- Prose claims are extracted and graded but not reliably classifiable; only the code-block claims carry the finding.
- Python and TypeScript only, 8k-20k stars, pushed within the last year. 71 repositories from two enumerable strata; not the field.
