# Testing the docs' setups

How the setups these docs describe are tested, for maintainers. The reader-facing summary is the
[Tested setups](../learn/tested-setups.md) page; this folder isn't part of the site (`srcExclude` in
`.vitepress/config.mts`).

| File | What it is |
| --- | --- |
| [`scenarios.md`](scenarios.md) | Each scenario: what it covers, its setup, the page sections to follow, the checks that must hold, clean-up, and what can't be tested locally |
| [`audit-brief.md`](audit-brief.md) | The brief for an independent run that follows only the published site, one scenario at a time |

## When to run them

* **Each release**, after `npm run new-release` and once the site is deployed: every scenario, then update the
  versions on [Tested setups](../learn/tested-setups.md) if anything changed.
* **After changing a setup page, an example file or the Helm chart**: the scenarios that use it.

## How

1. **Follow the published site, not this repository.** The point is to test what readers see: run each scenario
   from a new, empty folder, using only the pages and the files they link to. An agent or a colleague who hasn't
   worked on the change is best: give them [`audit-brief.md`](audit-brief.md) with the scenario filled in.
2. **One scenario at a time.** The Compose setups share ports, and the Helm setups share a namespace.
3. **Record findings** as Blocker (following the page fails), Wrong (the page says something untrue), Unclear (you
   had to guess) or Nit, with the page, the command and the actual output.
4. **Fix, publish, and run the scenario again** until it passes as written.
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
