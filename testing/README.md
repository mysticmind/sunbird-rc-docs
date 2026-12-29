# Testing the docs' setups

How the setups these docs describe are tested, for maintainers. The reader-facing summary is the
[Tested setups](../learn/tested-setups.md) page; this folder isn't part of the site (`srcExclude` in
`.vitepress/config.mts`).

| File | What it is |
| --- | --- |
| [`scenarios.md`](scenarios.md) | Each scenario: what it covers, its setup, the page sections to follow, the checks that must hold, clean-up, and what can't be tested locally |
| [`audit-brief.md`](audit-brief.md) | The brief for an independent run that follows only the published site, one scenario at a time |
| [`backlog.md`](backlog.md) | Unclear and Nit findings that were triaged and not fixed yet |

## Two kinds of testing

| | Regression checks | Exploratory audits |
| --- | --- | --- |
| What | The same steps every time: `npm run build` (API docs, versions, capabilities, page commands, links), `npm run check-setups` (each setup started as the pages do, with its example scripts run against it), and the API contract checks (`npm run api-docs`, `npm run check-api-contract -- --registry <folder>`) | Someone new follows the published site from scratch, one scenario at a time ([`scenarios.md`](scenarios.md), with [`audit-brief.md`](audit-brief.md)) |
| When | On every change to a page, example or the chart, and at every release | Once per release, after the site is deployed, and after a large change to a setup page |
| Expect | Nothing new: a failure is a regression, fix it before publishing | Some Unclear and Nit findings every time: a new reader notices different things |

When an audit finds a kind of problem that could come back, turn it into a regression check, so it can't: the page
check (`scripts/pages/check.mjs`) came from the audits' zsh comment, port-forward and unclosed code block findings.
Keep the audits for what needs a reader (finding the way, clarity, gaps); anything a script can check, such as the
example scripts passing against each setup, belongs in the regression checks.

## When a scenario passes

A scenario **passes** when every check in [`scenarios.md`](scenarios.md) holds and the run has no **Blocker** (following
the page as written fails) and no **Wrong** (the page states something untrue). Those two are fixed before the next
release goes out, and the scenario is run again.

**Unclear** and **Nit** findings don't fail a run, and they aren't fixed during a round: they go to
[`backlog.md`](backlog.md). After the round, fix the ones that would really trip a reader up (a step that needs
knowledge the page doesn't give, a command that misleads) in one batch, and test that batch once (see below). Fixing
each one as it comes up keeps rewriting pages, and each rewrite brings new findings of its own: in the fourth round,
one fix to an Unclear finding broke a code block, which the next run then found.

A finding in Sunbird RC itself, not the docs, is stated on the page where it matters and added to the list of upstream
fixes.

## When the docs for a release are done

The docs for a release are **done** when one full round (every scenario) has no Blocker and no Wrong finding, or
when the only ones it had are fixed and their scenarios pass again. Then stop: another full round would only find
new Unclear and Nit points, because each reader notices different things.

After that, **test only what changes.** A batch of backlog fixes, or any edit to a page, example or the chart, gets
the regression checks, plus the scenarios that cover what changed (each scenario lists its pages in
[`scenarios.md`](scenarios.md)), not all of them. A full round is for a new release, or a change to a setup as a
whole (its services, its chart, its scripts).

## How to run an audit

1. **Follow the published site, not this repository.** The point is to test what readers see: run each scenario
   from a new, empty folder, using only the pages and the files they link to. An agent or a colleague who hasn't
   worked on the change is best: give them [`audit-brief.md`](audit-brief.md) with the scenario filled in.
2. **One scenario at a time.** The Compose setups share ports, and the Helm setups share a namespace.
3. **Freeze the content during a round.** Make no other changes to the pages, examples or chart until the round
   ends, apart from Blocker and Wrong fixes. A rewrite in the middle of the fourth round (the example scripts, from
   shell to Python) meant the later runs tested new content, and found new things in it.
4. **Record findings** as Blocker, Wrong, Unclear or Nit, with the page, the command and the actual output.
5. **Fix the Blockers and Wrongs, publish, and run the scenario again** until it passes. The rest go to the
   backlog.
6. **Clean up completely**, and leave anything else on the machine or cluster as you found it.

## Environment

The last runs used macOS with Docker (OrbStack, 8 CPUs, 10 GB of memory) and OrbStack's single-node Kubernetes. The
images are `linux/amd64`, so on Apple silicon they run under emulation: slower, but they work. Ports 80/443 and
5432 are often taken on a developer machine; the pages say how to change them.

Before a Helm scenario, snapshot what's on the cluster (namespaces, cluster-scoped resources, Helm releases) and
compare afterwards.

## History

| Date | Release | Result |
| --- | --- | --- |
| 2026-12-04 | Registry v2.1.0, Credentials v2.1.0 | Two full rounds of all scenarios; every finding fixed in the docs, the examples or the chart. Problems in Sunbird RC itself are listed on Tested setups, and kept for upstream pull requests |
| 2026-12-04 | Registry v2.1.0, Credentials v2.1.0 | A third round from this runbook (its brief and scenarios as written, including the API contract checks): every scenario passed; fixes for pasting into zsh, port-forward timing, the Transit unsealer, a private CA on the client, and the Verify API's revoked-credential response |
| 2026-12-05 | Registry v2.1.0, Credentials v2.1.0 | A fourth round, against the published site, with the example scripts in Python (runs 4 to 6 after the switch): every scenario passed. One Blocker, fixed: the Transit step created its Secret before the `vault` namespace. Other fixes: OID4VC's signing DID after a Vault switch (the chart waits for Identity and adds `oid4vc.issuerDid`), checks for schemas, your CA and Keycloak HA on the Helm trial, the Vault wait in production, a self-signed certificate command, and an unclosed code block (now caught by the page check). The last full round for this release. The Transit re-check passed, after one more Blocker fix (the unsealer block now waits for its pod), and its two smaller findings were fixed with it (the full Transit `vault-values.yaml`, and no prose in the seal examples). Done for this release |
| 2026-12-10 | Registry v2.1.0, Credentials v2.1.0 | The Credentials images moved to v2.1.0. `npm run check-setups` passed for both Compose setups and the three Helm trials; scenarios 2, 3, 5 and 6 passed with no Blocker or Wrong (1 and 4, Registry only, not run: those images didn't change). One Unclear finding fixed (the one-node Vault affinity note now comes before the install); the rest are in the backlog |
| 2026-12-29 | Registry v2.2.0, Credentials v2.2.0 | `npm run check-setups`: `try.py` passed in both Compose setups and the three Helm trials (k3s on arm64, amd64 images under emulation); `try-oid4vc.py` stopped at the credential request wherever it ran (401, a problem in the release). API contract check: 38 of 39 requests match, the same request being the exception. The v2.2.0 Claims image didn't start until the setups set `uuid_property_name`. The production setups and the full scenarios weren't run |
