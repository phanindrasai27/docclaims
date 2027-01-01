# Deviations from the pre-registration

Written after the runs, in order, with what each one changed and why. Nothing here was
edited back into PREREGISTRATION.md.

## D1. Checkout method: git clone -> tarball at a recorded commit (run 2 onward)

The first corpus run used `git clone --depth 1`. 31 of 78 checkouts failed the integrity
check, and one of them (`electron-userland/electron-builder`) showed 1,978 tracked files
deleted from the working tree while HEAD still matched the remote. Six repositories
produced zero claim units, two of which were extraction failures rather than properties of
the repository (`TEN-framework/ten-framework` went from 0 to 92 units after a clean
re-fetch).

From run 2 on, each repository is fetched as a single archive
(`codeload.github.com/<repo>/tar.gz/refs/heads/<branch>`), verified by `gzip -t`, extracted,
checked for a README and a non-trivial file count, measured, and discarded. The commit is
recorded in each result. Effect on the numbers: run 1 had 70 repositories and 1,939 units;
run 3 has 64 and 2,222.

## D2. Repository name must come from the label, not the directory (run 3)

`repo_meta` derived the project's names from the checkout directory. Tarballs extract to
`<owner>__<repo>`, so the repository-name fallback for matching "import X" silently
disappeared and repositories whose package name differs from the repo name produced zero
units (`toss/es-toolkit`: 0 units; 97 after the fix). Fixed by passing the repository label
into `repo_meta`. This was a bug, not a design choice; it is the reason run 2 had 22
zero-unit repositories.

## D3. Prose extraction requires the claim to be about the project (run 2 onward)

The first audit (60 units, run 1) found that 17 of 30 machine-uncheckable units were not
claims at all: fragments, changelog lines, and sentences about other projects. Prose units
now require the sentence to name the project or refer to it as this/it/its, and
CHANGELOG/COMMUNITY/NOTES/MEETING/BLOG/NEWS/RELEASE files and blog/posts directories are
excluded from the documentation set. Effect: the uncheckable share fell from 12.1% to 5.9%
of units, and prose units from 398 to 262.

## D4. Audit design

The pre-registration said 80 units stratified 40/40. Both audits used 60 units stratified
30/30 (30 machine-checkable, 30 machine-uncheckable), seed 11, machine labels stripped.
Fewer units were used to fit the audit inside one working session; the sampling rule is
otherwise as registered. The audit is a single-coder blind re-classification, not
inter-coder agreement, and should be read as an upper bound on reliability.

## D5. Claim-type taxonomy unchanged; a known recall gap

The second audit (run 3) found the remaining disagreements are all one kind: a sentence that
carries an evaluative word but also a checkable element ("needs Home Assistant 2026.12.1 or
newer", "supports incremental delivery directives", "battle-tested with 100% test
coverage") is typed by the evaluative word and lands in U. The fix is a capability/version
claim type and checkable-priority within a sentence. It is not in run 3, so run 3's U share
is an upper bound and its kappa is below the pre-registered bar.
