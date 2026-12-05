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
| What | The same steps every time: `npm run build` (API docs, versions, capabilities, page commands, links), `python3 try.py` in each setup, and the API contract checks (`npm run api-docs`, `npm run check-api-contract -- --registry <folder>`) | Someone new follows the published site from scratch, one scenario at a time ([`scenarios.md`](scenarios.md), with [`audit-brief.md`](audit-brief.md)) |
| When | On every change to a page, example or the chart, and at every release | Once per release, after the site is deployed, and after a large change to a setup page |
| Expect | Nothing new: a failure is a regression, fix it before publishing | Some Unclear and Nit findings every time: a new reader notices different things |

When an audit finds a kind of problem that could come back, turn it into a regression check, so it can't: the page
check (`scripts/pages/check.mjs`) came from the audits' zsh comment and port-forward findings.

## When a scenario passes

A scenario **passes** when every check in [`scenarios.md`](scenarios.md) holds and the run has no **Blocker** (following
the page as written fails) and no **Wrong** (the page states something untrue). Those two are fixed before the next
release goes out, and the scenario is run again.

**Unclear** and **Nit** findings don't fail a run. Triage them: fix the ones that would really trip a reader up (a
step that needs knowledge the page doesn't give, a command that misleads), and keep the rest in [`backlog.md`](backlog.md) for the next
time the page is edited. Fixing every one as it comes up keeps rewriting pages, and each rewrite can bring new small
problems of its own.

A finding in Sunbird RC itself, not the docs, is stated on the page where it matters and added to the list of upstream
fixes.

## How to run an audit

1. **Follow the published site, not this repository.** The point is to test what readers see: run each scenario
   from a new, empty folder, using only the pages and the files they link to. An agent or a colleague who hasn't
   worked on the change is best: give them [`audit-brief.md`](audit-brief.md) with the scenario filled in.
2. **One scenario at a time.** The Compose setups share ports, and the Helm setups share a namespace.
3. **Record findings** as Blocker, Wrong, Unclear or Nit, with the page, the command and the actual output.
4. **Fix the Blockers and Wrongs, publish, and run the scenario again** until it passes. Triage the rest.
5. **Clean up completely**, and leave anything else on the machine or cluster as you found it.

## Environment

The last runs used macOS with Docker (OrbStack, 8 CPUs, 10 GB of memory) and OrbStack's single-node Kubernetes. The
images are `linux/amd64`, so on Apple silicon they run under emulation: slower, but they work. Ports 80/443 and
5432 are often taken on a developer machine; the pages say how to change them.

Before a Helm scenario, snapshot what's on the cluster (namespaces, cluster-scoped resources, Helm releases) and
compare afterwards.

## History

| Date | Release | Result |
| --- | --- | --- |
| 2026-12-04 | Registry v2.1.0, Credentials v2.1.0.1 | Two full rounds of all scenarios; every finding fixed in the docs, the examples or the chart. Problems in Sunbird RC itself are listed on Tested setups, and kept for upstream pull requests |
| 2026-12-04 | Registry v2.1.0, Credentials v2.1.0.1 | A third round from this runbook (its brief and scenarios as written, including the API contract checks): every scenario passed; fixes for pasting into zsh, port-forward timing, the Transit unsealer, a private CA on the client, and the Verify API's revoked-credential response |
| 2026-12-05 | Registry v2.1.0, Credentials v2.1.0.1 | A fourth round, against the published site, with the example scripts in Python (runs 4 to 6 after the switch): every scenario passed. One Blocker, fixed: the Transit step created its Secret before the `vault` namespace. Other fixes: OID4VC's signing DID after a Vault switch (the chart waits for Identity and adds `oid4vc.issuerDid`), checks for schemas, your CA and Keycloak HA on the Helm trial, the Vault wait in production, a self-signed certificate command, and an unclosed code block (now caught by the page check) |
