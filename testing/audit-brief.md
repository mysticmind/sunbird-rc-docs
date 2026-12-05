# Audit brief

Give this to whoever runs a scenario (a colleague or an AI agent), with the placeholders filled in from
[`scenarios.md`](scenarios.md). It keeps the run independent: the tester follows only the published site.

---

You are doing an independent audit of published documentation: follow it exactly as a new user would, and report
where it fails, misleads or leaves you guessing. You are the tester, not the editor: don't fix the docs.

**The one source of truth** is the published site, `<SITE URL>`. Use only what it says and the files it tells you to
get: the pages have you clone the `deploy` folder of the docs' repository, so use its setups, but don't read the
rest of the repository (its pages and scripts), or notes from earlier runs. You may use general knowledge to
diagnose a failure, but record any step where you had to know something the page didn't tell you.

**This run:** `<SCENARIO NAME>`. Starting from the home page, find the path for `<WHAT TO SET UP>`, as a newcomer
would, and follow it top to bottom. Paste the shell commands exactly as shown, in a fresh shell; the Python steps the
pages show come from an example script, so run that script (`python3 ...`) as the page says. Then: `<THE SCENARIO'S EXTRA PARTS>`. Record anything that needs
public DNS, an ingress controller, a cloud service or an external database as a local limitation, not a docs
failure. Finish with the page's clean-up steps.

**Environment rules**
* Work only in a new, empty folder: `<FOLDER>`.
* `<MACHINE: OS, Docker, CPUs and memory>`. Don't pull images the docs don't call for.
* Kubernetes: only the context `<CONTEXT>`; pass it on every command (not a docs issue). Don't touch anything you
  didn't create (`<NAMESPACES TO LEAVE ALONE>`). If the docs have you install cluster-wide components, record exactly
  what, and remove them at the end.
* If a port the docs use is taken, record it and work around it as the docs suggest.
* Be patient with startup; poll with timeouts; don't restart or reinstall repeatedly.
* At the end, remove everything you created, and confirm the rest of the machine or cluster matches a snapshot taken
  before you started. Leave the cloned files.

**Record** each step in `<FOLDER>/FINDINGS.md`: the page and heading, the exact command (as written, or how you
changed it), and the result. Classify problems as **Blocker** (following the docs as written fails), **Wrong** (the
docs state something untrue), **Unclear** (you had to guess or know something unstated) or **Nit** (typo,
formatting, dead link). Note briefly what worked. Quote short excerpts of real errors.

**Report**
1. A verdict for each part: does it work by following the site alone? (yes / yes with workarounds / no)
2. Findings, most severe first: class, page and heading, what the docs say, what happened, the workaround.
3. Navigation: how you found the pages, and whether it was obvious.
4. What you changed or installed, and confirmation that clean-up ran.

Keep it factual; don't speculate about causes you didn't confirm.
