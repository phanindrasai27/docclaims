# docclaims

How much of what a project says about itself is backed by something that runs?

Two of seventy-one active Python and TypeScript projects with 8,000 to 20,000 stars on
GitHub run any of their own documentation. Of the 2,757 claims they make, 2,646 can be checked
by something at all; the median repository has a check behind 31.2% of those, and 21 of 71
repositories have no check behind any of them. That is the finding. The method, the audits that make it
survive scrutiny, and the one that failed are in [`paper.md`](paper.md).

## Run it on your own repository

    python3 docclaims.py path/to/repo

No dependencies. Python 3.8+. Static analysis only: it never executes your code, never
installs anything, never writes to your repository.

    myproject: 63 claim units
      code-block claims    33  met 51.5% of checkable   [RELIABLE: 88/90 correct in three blind audits]
      prose claims         30  met 69.2% of checkable   [NOT RELIABLE: about 1 in 3 survives a blind read]
      executed as written (E1): 0 code-block units, 0 prose units

`--json out.json` gives every claim with its type, grade, file, line and the evidence string
that justifies the grade. `--md out.md` gives a report.

## What the grades mean

- **E1** — the documented artifact itself is executed (your docs are wired into doctest,
  Sphinx doctest, mdBook test or Sybil, or the exact command is in CI).
- **E2** — an equivalent check exists elsewhere (a test exercises the same API, the version
  is in your CI matrix, your LICENSE matches your claim).
- **E3** — checkable in principle, no check found.
- **U** — no command could settle it ("production-ready", "blazing fast").

The full definition, including the checkability rule, is in [`SPEC.md`](SPEC.md) — a ten
minute read.

## Read the two buckets separately

Code-block claims audited clean: 88 of 90 correct across three independent blind samples.
Prose claims did not: about one in three survives a blind read, and three successive rule
sets failed to fix it (kappa 0.757, 0.536, 0.418). The uncheckable share is an upper bound,
not a measurement. The tool prints this boundary on every run so nobody quotes the prose
figure as if it were as solid as the other.

## Reproducing the paper

    cd corpus
    python3 fetch.py        # enumerate the two frames through the GitHub search API
    python3 corpus.py sample   # 40 per stratum, seed 20270101
    python3 refetch.py 0 40 && python3 refetch.py 40 80   # fetch as archives, verify, measure
    RESULTS_DIR=results5 python3 aggregate.py

The page is generated, never hand-edited: `python3 build_page.py` rebuilds `index.html` from
`paper.md`, `SPEC.md` and `RESULTS.md`. `python3 check_copy.py` refuses a page that overstates the
study population or quotes a number a later run retired; run it before publishing.

`PREREGISTRATION.md` is the design, frozen before any repository was read.
`DEVIATIONS.md` is every change after that, including the two bugs that would have produced
confident false findings. `RESULTS.md` has the tables and the limits.

## Licence

MIT. See [`LICENSE`](LICENSE).
