# Pre-registration — How much of what a project claims about itself is backed by a check?

Written before the corpus was sampled and before any repository was read.
Frozen at 2027-01-01 21:00 IST. Any later change is recorded in `DEVIATIONS.md`, not edited here.

## 1. Question

For a repository, take every distinct assertion its own documentation makes about
the project (installation, command-line use, API use, configuration, outputs,
compatibility, dependencies, licence, performance, security, scale, status,
endorsements). For each assertion, ask: **is there a check, in the repository,
that would fail if the assertion were false?**

Three outcomes per assertion:

- **MET (E1/E2)** — an execution path exists. E1: the documented artifact is
  itself executed (doc file wired into doctest/mdbook/sphinx machinery, or the
  exact command appears in CI). E2: an equivalent check exists elsewhere (the
  same API is exercised by a test, the documented version is in the CI matrix,
  the licence file matches the claim, the benchmark the claim needs exists).
- **UNMET (E3)** — the assertion is checkable in principle, but no check exists.
- **UNCHECKABLE (U)** — no executable procedure could settle it, even in
  principle (evaluative adjectives, maturity labels, endorsements), or it is a
  claim about the world outside the repository that no command over the
  repository can test.

Headline quantities: share of checkable assertions that are MET; share of all
assertions that are UNCHECKABLE; the same split by claim type.

## 2. Unit of analysis

A **claim unit** is one of:

1. one fenced code block in a documentation file that refers to the project
   (install command, CLI invocation, import/require/use of the project, or an
   expected-output block);
2. one inline-code command naming the project;
3. one prose assertion matched by a fixed pattern family (section 4), counted at
   most once per repository per canonical form.

Blocks that do not refer to the project are not claims about the project and are
dropped. Repeated identical blocks and repeated prose canonical forms are counted
once per repository: repetition is not extra claim volume.

## 3. Documentation set

Per repository: `README.*` at the root; other top-level `*.md`/`*.rst` except
CHANGELOG, CHANGES, HISTORY, CONTRIBUTING, CODE_OF_CONDUCT, LICENSE, AUTHORS,
GOVERNANCE, RELEASING, RELEASE_NOTES, MAINTAINERS; then `docs/`, `doc/`,
`documentation/`, `site/docs/`, `website/docs/`, `book/src/`, `guide/`
recursively. Skipped directories: `.git`, `node_modules`, `vendor`,
`third_party`, `.venv`, `venv`, `dist`, `build`, `target`, `site-packages`.
Caps: 40 files, 400 KB per file, README first. Code comments and docstrings are
out of scope (declared as a limit, not measured).

## 4. Claim types and detection rules

Block types are decided by language tag plus content grammar:

- **INSTALL** — a shell block whose command installs *this* project from a
  registry (`pip install`, `uv add`, `npm i`, `yarn add`, `pnpm add`,
  `cargo install`, `go get`, `gem install`, `composer require`, `brew install`,
  `conda install`, `docker pull`) and the installed name matches the project's
  declared package name or repository name. Installing a prerequisite is not a
  claim about the project and is dropped.
- **CLI** — a shell block invoking the project's declared binary/entry point, or
  a `docker run` of the project image.
- **USAGE** — a code block in the project's language that imports, requires or
  calls the project.
- **OUTPUT** — a block showing expected output: starts with `$`/`>`/`>>>`, is
  tagged as output/console, or follows a line introducing output.
- **CONFIG** — a `json`/`yaml`/`toml`/`ini`/`env`/`xml` block.

Prose types are matched by fixed regex families, priority-free (each match is a
candidate, deduplicated by canonical form):

| type | example triggers | checkable in principle |
|---|---|---|
| COMPAT | "Python 3.9+", "supports Node 18" | yes |
| DEPS | "zero dependencies", "dependency-free" | yes |
| DEPS_OBS | "no network", "works offline", "no API key" | yes |
| LICENSE | "MIT licensed", "under Apache-2.0" | yes |
| PERF_NUM | "10x faster", "O(1)" | yes |
| PERF_EVAL | "blazing fast", "lightweight", "high-performance" | no |
| SECURITY_OBS | "type-safe", "sandboxed", "no telemetry" | yes |
| SECURITY_EVAL | "secure", "safe", "battle-tested" | no |
| SCALE | "scales to millions", "handles thousands" | yes |
| STATUS | "production-ready", "stable", "experimental" | no |
| ENDORSE | "used by", "trusted by", "the standard", "official" | no |
| QUALITY | "simple", "elegant", "easy to use", "powerful" | no |

**Rule C (the only judgement call, made mechanical):** a claim is checkable in
principle iff its predicate names a finite observable — an exit code, a parsed
value from a documented command, a registry record, a file property, or a
numeric threshold with a comparator. Unthresholded evaluatives, maturity labels
and endorsements are UNCHECKABLE.

## 5. Evidence rules (MET)

- **INSTALL → E1** if the documented install command appears (normalised) in a
  CI workflow or Dockerfile; else E3. (Registry existence is not treated as a
  check the project runs; it is recorded separately as a live lookup.)
- **CLI → E2** if the binary name appears in the test suite; else E3.
- **USAGE → E1** if the documentation file is wired into doctest machinery
  (`--doctest-glob` covering that file, sphinx `doctest`, `mdbook test`, sybil);
  else **E2** if the block's principal identifier appears in the test suite;
  else E3.
- **OUTPUT → E1** under the same doc-execution wiring; else E3. (A test that
  happens to assert the same string is not counted: the documented output itself
  is not compared.)
- **CONFIG → E2** if the key appears in tests or a schema file; else E3.
- **COMPAT → E2** if the documented version appears in the CI matrix or the
  package classifiers; else E3.
- **LICENSE → E2** if the LICENSE file matches the claimed family (mismatch
  recorded as a contradiction); else E3.
- **DEPS/DEPS_OBS → E2** if a test asserts the property (grep of test files);
  else E3.
- **PERF_NUM → E2** if a benchmark harness exists and CI runs it; else E3.
- **SECURITY_OBS → E2** if a test asserts the property; else E3.
- **SCALE → E2** if a load/stress test exists; else E3.

The instrument is static: it never executes project code, never installs
anything, never writes to the repository, never opens a pull request or issue.

## 6. Corpus and sampling rule (fixed before results)

Two strata, both enumerated in full from the GitHub search API on 2027-01-01:

- **Python**: `language:python stars:8000..19999 fork:false archived:false pushed:>2026-01-01`
- **TypeScript**: `language:typescript stars:8000..19999 fork:false archived:false pushed:>2026-01-01`

Star band chosen so the population fits inside one enumerable result set
(GitHub exposes at most 1,000 results per query); the band is wide enough to
avoid hand-picking famous projects. Exclusions, applied before sampling:

- archived or fork (already filtered by the query, re-checked);
- git size > 200 MB (instrument reads text only; size is not the object of study);
- no default branch / clone failure / failed tree verification;
- no documentation file in the documented set (nothing to measure).

From the eligible list, **n = 40 per stratum**, drawn with
`random.Random(20270101).sample`. The sampled list is committed before any
repository is read. Replacements are not drawn: a failed clone is reported as a
failed clone.

## 7. Tree verification

A repository is used only if: `git rev-parse HEAD` equals
`git ls-remote origin HEAD`; `git status --porcelain` is empty; at least one
README exists. Repositories failing any check are excluded and counted.

## 8. Analysis

- Distribution of units over {MET-E1, MET-E2, UNMET, UNCHECKABLE}, overall and by
  claim type, with counts per repository.
- Headline: MET share of checkable claims; UNCHECKABLE share of all claims.
- 95% intervals by **cluster bootstrap over repositories** (1,000 resamples),
  because units cluster within repositories.
- Proportions are reported with raw counts, never percentages alone.

## 9. Classification-error audit

A random sample of 80 units, stratified by status (40 MET/E1-E2, 40 UNMET/U), is
exported **without machine labels** and classified by hand against the same
written rules. Agreement is reported as Cohen's kappa plus the confusion matrix,
and the disagreements are listed. The audit measures the classifier, not the
rules' desirability.

## 10. What would falsify or weaken the result

- If MET share is high (>70%), the premise that documentation is largely
  unchecked is wrong and the paper reports that.
- If UNCHECKABLE share is low (<5%), the "prose that cannot ever be checked"
  category is negligible and the paper reports that.
- If the audit kappa is below 0.6, the instrument is reported as unreliable and
  the distribution is not published as a finding.
