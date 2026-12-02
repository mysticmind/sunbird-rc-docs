---
title: "Contributing"
---

# Contributing

Thank you for your interest in contributing to Sunbird Registry and Credentials (RC). Contributions of every kind are welcome, and you don't need to be a programmer to make one — reporting a bug, improving a page of these docs or answering someone's question all count.

[Read the contributing guide](https://github.com/Sunbird-RC/sunbird-rc-core?tab=contributing-ov-file#sunbird-rc-contributing-guide) [Find a good first issue](https://github.com/Sunbird-RC/sunbird-rc-core/issues?q=is%3Aissue%20is%3Aopen%20label%3A%22good%20first%20issue%22)

## Ask a question

Start with this documentation site, then search the [community discussions](https://github.com/Sunbird-RC/community/discussions). If you still need help, open a new discussion. See [Discussion Forum](/community/discussions) for all the ways to reach the community.

## Report bugs or request features

Search the [issue tracker](https://github.com/Sunbird-RC/sunbird-rc-core/issues) first, in case someone has already reported it. If not, [open an issue](https://github.com/Sunbird-RC/sunbird-rc-core/issues/new/choose) and pick the bug report, feature request or documentation template. Blank issues are turned off.

::: danger
Never report security vulnerabilities in a public issue. Use the **Security → Report a vulnerability** tab on the [sunbird-rc-core repository](https://github.com/Sunbird-RC/sunbird-rc-core/security) instead.
:::

## Contribute to the core registry and services

The [Sunbird RC contributing guide](https://github.com/Sunbird-RC/sunbird-rc-core?tab=contributing-ov-file#sunbird-rc-contributing-guide) (`CONTRIBUTING.md`) in the `sunbird-rc-core` repository covers everything you need: setting up and building the stack, which branch to work from, running the tests, and the checklist to complete before opening a pull request. In short:

* **Agree the work first.** For features, code fixes and anything touching APIs, schemas, credential formats or configuration, fill in a copy of the Sunbird Contribution Checklist (linked from the guide) and share it with the maintainer before you write code. Small documentation and typo fixes don't need one.
* **Use the working branch, not `main`.** Branch from the current working branch named in the guide, and open your pull request against that branch. GitHub defaults the base branch to `main`, so change it.
* **Follow the conventions.** Use [Conventional Commits](https://www.conventionalcommits.org/) (`feat:`, `fix:`, `docs:` and so on), run `make test` before you push, and complete the pull request checklist. If AI tools helped, follow the guide's rules on attributing them.
* **A maintainer merges.** At least one maintainer approval and green CI are needed; contributors don't merge their own pull requests.

If anything here differs from the guide, follow the guide.

## Contribute to the Registry CLI

Take a look at the [contributing guide for the Registry CLI](https://github.com/Sunbird-RC/registry-cli/blob/main/contributing.md) and jump straight into fixing bugs or adding new features.

## Improve documentation

Documentation fixes are real contributions and an ideal first one — if something tripped you up during setup, that's a genuine bug. Most user-facing documentation lives on this site; Markdown in the `sunbird-rc-core` repository covers the build, the services and the compose setup.

Useful documentation contributions include:

* making a page clearer or easier to follow
* fixing typos, broken links or wrong commands
* adding a section about something new
* documenting something that was previously left out

To suggest a change to this site, [open an issue](https://github.com/Sunbird-RC/sunbird-rc-core/issues/new/choose) with the **Documentation** template, naming the page and what should change. For in-repository docs, open a pull request.

## Before you start

Read the [Contribution Guidebook](/community/contribution-guidebook) to see how we work as a community, and the [Code of Conduct](/community/code-of-conduct) that everyone taking part is expected to follow.
