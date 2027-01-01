# The spec, in ten minutes

`docclaims` measures how much of a repository's own documentation is attached to a check that
would fail if the documentation were wrong. This file is the whole method. If you only read
one thing, read section 4, because it is the part that decides whether a number from this
tool means anything.

## 1. What counts as a claim

A **claim unit** is one of:

- a fenced code block in a documentation file that refers to the project: an install command
  naming it, an invocation of its binary, an import or call of its API, or a block showing
  its output;
- an inline command that names it;
- a prose sentence that matches a fixed pattern family (compatibility, dependencies,
  licence, performance, security, scale, status, endorsement, quality, capability).

Blocks that do not refer to the project are not claims about it and are dropped. Identical
blocks and repeated prose forms count once per repository: repetition is not extra claim
volume.

Documentation files are `README.*`, other top-level Markdown and reStructuredText except
changelogs, contribution guides, licences and community notes, then `docs/`, `doc/`,
`documentation/`, `site/docs/`, `website/docs/`, `book/src/`, `guide/`; at most 40 files,
400 KB each. Code comments and docstrings are out of scope.

## 2. What counts as a check

Each unit gets exactly one grade:

| Grade | Meaning |
|---|---|
| **E1** | The documentation itself is executed by a test: the documentation file is wired into doctest machinery (`--doctest-glob`, Sphinx doctest, `mdbook test`, Sybil), or the exact documented command appears in CI or a Dockerfile. |
| **E2** | An equivalent check exists elsewhere: a test exercises the same two distinctive API identifiers, the documented version is in the CI matrix, the LICENSE file matches the licence claimed, a benchmark harness exists, a test asserts the dependency property. |
| **E3** | Checkable in principle, but nothing checks it: no test, no CI step, no doctest. |
| **U** | Not checkable in principle: no command could settle it. |

The tool is static. It never executes project code, never installs anything, never writes to
the repository.

## 3. The checkability rule

The only place judgement enters, written down so it can be argued with:

> A claim is checkable in principle if and only if its predicate names a finite observable:
> an exit code, a parsed value from a documented command, a registry record, a file property,
> or a numeric threshold with a comparator.

Unthresholded evaluatives ("blazing fast"), maturity labels ("production-ready") and
endorsements ("used by thousands") are not checkable.

## 4. Where the numbers are reliable, and where they are not

The tool reports two buckets, and they are not equally trustworthy. This is measured, not
asserted. Three blind audits of 60 units each (30 from each bucket, machine labels hidden,
re-classified by hand against section 3):

| Audit | Checkable bucket | Uncheckable bucket | Kappa |
|---|---|---|---|
| 1 | 29/30 correct | 9/30 survived | 0.757 |
| 2 | 30/30 correct | 11/30 survived | 0.536 |
| 3 | 29/30 correct | 9/30 survived | 0.418 |

**Code-block claims audited clean: 88 of 90 across three samples.** Quote those.
**Prose claims did not: about one in three survives a blind read.** The uncheckable share is
an upper bound, not a measurement. More patterns did not fix it and will not: the remaining
errors are sentences that carry an evaluative word and a behavioural statement at once, which
is a semantic problem, not a lexical one.

The tool prints this boundary on every run, in the output and in the Markdown report, so
nobody quotes the prose figure as if it were as solid as the other.

## 5. Reading the output

    python3 docclaims.py path/to/repo

    myproject: 63 claim units
      code-block claims    33  met 51.5% of checkable   [RELIABLE: 88/90 correct in three blind audits]
      prose claims         30  met 69.2% of checkable   [NOT RELIABLE: about 1 in 3 survives a blind read]
      executed as written (E1): 0 code-block units, 0 prose units

`--json out.json` gives every unit with its type, grade, file, line and the evidence string
that justifies the grade. `--md out.md` gives the same as a report.

## 6. What the tool cannot see

- Whether a check passes. A repository can wire its docs into doctest machinery and still be
  failing.
- Anything in code comments or docstrings.
- Whether a documented command actually works, only whether a check that would test it exists.
- Anything about prose claims beyond section 4.

## 7. Reference

`paper.md` in this repository reports the measurement: 71 repositories sampled from two
enumerable strata, 2,757 claim units, 4.6% of checkable claims executed as written, median
repository 31%, 2 of 71 with any documentation executed at all. `PREREGISTRATION.md` is the
design frozen before the corpus was read; `DEVIATIONS.md` is every change made after that,
including two bugs that would have produced confident false findings.
