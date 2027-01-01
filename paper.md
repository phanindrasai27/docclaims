# Claims and Checks

**How much of what an open-source project says about itself is backed by something that runs**

Phanindra Sai Bollarapu — January 2027

Draft. Numbers from run 5 of the instrument described here; the corpus, the pre-registration,
the deviations and every per-repository result are in the accompanying repository.

## Abstract

Two of seventy-one active Python and TypeScript projects with 8,000 to 20,000 stars on
GitHub run any of their own documentation.

That is the finding. The rest of this paper is the work that makes it survive scrutiny.

Projects describe themselves in their documentation: install this way, call this function,
set this key, expect this output, supports this version, no dependencies, fast. This paper
measures how many of those statements are attached to a check that would fail if the
statement were false. From two fully enumerated strata of active Python and TypeScript
repositories on GitHub (8,000–19,999 stars), 40 repositories were sampled from each with a
rule fixed before any repository was read; 71 yielded measurable claims. Across 2,757 claim
units, 2,646 are checkable in principle. Of those, 121 (4.6%) are backed by a check that runs
the documentation itself, 1,184 (44.7%) are backed by an equivalent check elsewhere, and
1,341 (50.7%) have no check at all; those percentages are shares of the checkable claims and
sum to 100% up to rounding. The remaining 111 units (4.0% of all units) name no observable a
command could settle. Per repository, the median share of checkable claims with a check
behind them is 31.2%, and 21 of 71 repositories have no check behind any checkable claim.

## 1. The question

Documentation is the part of a project that makes claims. Some of those claims can be
settled by running something: an install line either resolves or does not, an example either
produces the shown output or does not, a version claim is either in the CI matrix or is not.
Others cannot be settled by any command: "production-ready", "battle-tested", "used by
thousands of developers".

Existing tooling runs code inside documentation (doctest, `pytest --doctest-glob`, Sphinx's
doctest builder, mdBook's `test`, Sybil, `cargo test --doc`, Go's `Example` functions), and
that tooling is decades old. What is missing is not a way to check documentation but a
measurement of how much documentation is checked at all, across projects nobody selected for
the purpose. That is what this paper reports.

## 2. Method

**Unit.** A claim unit is one of: a fenced code block in a documentation file that refers to
the project (an install command naming it, an invocation of its binary, an import or call of
its API, or a block showing its output); an inline command naming it; or a prose sentence
matched by a fixed pattern family. Identical blocks and repeated prose forms count once per
repository: repetition is not extra claim volume.

**Documentation set.** `README.*`, other top-level Markdown and reStructuredText except
changelogs, contribution guides, licences and community notes, then `docs/`, `doc/`,
`documentation/`, `site/docs/`, `website/docs/`, `book/src/`, `guide/` recursively; at most
40 files and 400 KB per file. Code comments and docstrings are out of scope.

**Evidence.** Each unit gets exactly one grade:

- **E1** — the documented artifact itself is executed. The documentation file is wired into
  doctest machinery (`--doctest-glob`, Sphinx doctest, `mdbook test`, Sybil), or the exact
  documented command appears in CI or a Dockerfile.
- **E2** — an equivalent check exists elsewhere: a test exercises the same two distinctive
  API identifiers, the documented version appears in the CI matrix, the LICENSE file matches
  the licence claimed, a benchmark harness exists for a numeric performance claim, a test
  asserts the dependency property.
- **E3** — checkable in principle, no check found.
- **U** — no executable procedure could settle the claim.

**The checkability rule**, the only place judgement enters: a claim is checkable in principle
if and only if its predicate names a finite observable — an exit code, a parsed value from a
documented command, a registry record, a file property, or a numeric threshold with a
comparator. Unthresholded evaluatives, maturity labels and endorsements are not.

**Corpus.** Two strata enumerated in full through the GitHub search API on 2027-01-01:
`language:python stars:8000..19999 fork:false archived:false pushed:>2026-01-01` (728
repositories) and the same filter for `typescript` (631). The star band was chosen so the
whole population fits inside one enumerable result set (GitHub exposes at most 1,000 results
per query) and is wide enough that no project was picked for its fame. Repositories above
200 MB were excluded before sampling. From the eligible lists, 40 per stratum were drawn with
`random.Random(20270101).sample`. All 80 were fetched; 79 were measurable; 71 contained
extractable claims and are the sample reported here.

**Tree integrity.** Each repository is fetched as a single archive at a recorded commit and
verified by gzip integrity, extraction, a README check and a non-trivial file count. The
first attempt at this measurement used `git clone --depth 1`; 31 of 78 checkouts failed an
integrity check, one with 1,978 tracked files missing from the working tree while HEAD still
matched the remote. Every affected repository was re-fetched and re-measured. The instrument
never executes project code, never installs anything, and never writes to the repository
under measurement.

## 3. Results

| Outcome | Units | Share |
|---|---|---|
| E1 - the documentation itself is executed by a test | 121 | 4.6% of checkable claims |
| E2 - an equivalent check exists elsewhere (a test, the CI matrix, the licence file) | 1,184 | 44.7% of checkable claims |
| E3 - checkable in principle, but nothing checks it | 1,341 | 50.7% of checkable claims |
| U - not checkable in principle: no command could settle it | 111 | 4.0% of all units |

Pooled MET share of checkable claims is 49.3% (95% interval by cluster bootstrap over
repositories: 38.5%–61.1%). The pooled figure is not the finding, because units cluster:
the three largest repositories contribute 28% of all units.

Per repository, the median share of checkable claims with any check behind them is 31.2%
(mean 36.2%, interquartile range 0%–60%). Twenty-one of 71 repositories have no check behind
any checkable claim. Two of 71 execute any of their documentation as written, and one of
those two supplies 104 of the 121 E1 units.

By claim type:

| Type | Units | MET share |
|---|---|---|
| Configuration example | 822 | 12.8% |
| Capability statement | 535 | 50.7% |
| API usage example | 608 | 87.8% |
| CLI invocation | 392 | 91.3% |
| Documented output | 124 | 1.6% |
| Install line | 75 | 5.3% |
| Version compatibility | 58 | 13.8% |
| Evaluative and status claims | 111 | not checkable |

Two patterns are worth naming. Documented **output** is almost never compared: 1.6% of the
124 output blocks are executed with their expected output. Documented **configuration** is
validated for 12.8% of 822 blocks. The claims projects are most confident about in prose —
that an example works, that a config key does something — are the ones least often attached
to a check.

## 4. Reliability: three blind audits, one failure

Every classification in this paper was re-checked by a blind second pass: 60 units per audit,
30 drawn from the machine-checkable bucket and 30 from the uncheckable bucket, machine labels
stripped, re-classified by hand against the written rules.

| Audit | Checkable bucket | Uncheckable bucket | Kappa |
|---|---|---|---|
| 1 | 29/30 correct, 1 not a claim | 9/30 uncheckable, 4 checkable, 17 not claims | 0.757 |
| 3 | 30/30 correct, 0 not claims | 11/30 uncheckable, 11 checkable, 8 not claims | 0.536 |
| 5 | 29/30 correct, 1 not a claim | 9/30 uncheckable, 14 checkable, 7 not claims | 0.418 |

The checkable side is stable: across three independent samples, 88 of 90 units the
instrument called checkable were claims and checkable in principle. **Every number in this
paper rests on that side.**

The uncheckable side failed. Only about a third of the units the instrument calls
uncheckable survive a blind read, and adding claim patterns did not fix it: each fix lowered
the share of non-claims and left the agreement where it was. The remaining errors are
semantic. A sentence that carries an evaluative word and a behavioural statement at once —
"ioredis sends commands one by one", "peer-to-peer synchronisation is supported, commonlib
owns the transport lifecycle" — is typed by the evaluative word. That is a limit of
mechanical classification at sentence granularity, not a missing rule. **The uncheckable
share (4.0% of units in this run) is therefore reported as not measured.** It appears in the
data and nowhere in the claims.

The sequence is itself a result, and worth stating for anyone who will try this next. Three
successive rule sets were written, each removing a specific class of error found by the
previous audit: changelog lines and fragments, then sentences about other projects, then
sentences that name a capability in passing. The non-claim rate fell at every step. The
agreement did not rise; it fell, from 0.757 to 0.536 to 0.418. Each fix moved the boundary
between the two buckets and re-cut the population the audit sampled, while the class of
error that remained — one sentence, two kinds of claim — stayed untouched. More patterns
will not fix it. A pattern engine can be taught the three sentences quoted above; it cannot
be taught the class of them without a semantic model, and a measurement whose reliability
depends on the sentence mix of its corpus is not a measurement anyone should quote.

## 5. What this does not show

- It measures whether a check exists, not whether it passes. A repository can wire its docs
  into doctest machinery and still be failing.
- Static analysis only: no project code is executed, so "the documented command works" is
  never verified, only "a command that would test it exists".
- E2 for API examples and CLI invocations is an API-coverage proxy, not a documentation test.
  The honest headline is E1 and the per-repository median.
- Prose claims are extracted and graded but not reliably classifiable; only code-block claims
  carry the finding.
- The code-block numbers depend on which code blocks a project writes, not on how much prose
  it writes, so a corpus with a different prose density would move the prose figures and
  leave the code-block figures where they are. A corpus with different *code-block* density —
  reference documentation full of examples, for instance, rather than tutorial prose — would
  move both, and this sample cannot say by how much.
- Two ecosystems, one star band, one year of activity. 71 repositories drawn from two
  enumerable strata. This is not the field.

## 6. Reproduction

The instrument is a single Python file with no dependencies. Given a checkout:

    python3 docclaims.py path/to/repo --json out.json

It prints, for that repository, the claim units, their types, their evidence grade, and the
sentence or file that justifies each grade. The corpus script enumerates the two frames,
samples with the recorded seed, fetches each repository as an archive at a recorded commit,
and reproduces the tables in this paper. Every per-repository result is stored as JSON.

## 7. Related work, incomplete

Literate programming and doc-testing tooling (doctest, Sphinx doctest, mdBook test, Sybil,
`cargo test --doc`, Go examples) provide the execution mechanisms this paper measures the use
of. Documentation-quality research and documentation-linting tools address readability,
completeness and style rather than executability. A systematic literature review has not been
done for this draft; that is a known gap, not a claim of novelty over work I have not read.
