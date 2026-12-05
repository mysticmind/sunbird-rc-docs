---
title: "Contributing"
---

# Contributing

Thank you for your interest in contributing to Sunbird Registry and Credentials (RC). Contributions of every kind are welcome, and you don't need to be a programmer to make one: reporting a bug, improving a page of these docs or answering someone's question all count.

[Read the contributing guide](https://github.com/Sunbird-RC/sunbird-rc-core?tab=contributing-ov-file#sunbird-rc-contributing-guide) [Find a good first issue](https://github.com/Sunbird-RC/sunbird-rc-core/issues?q=is%3Aissue%20is%3Aopen%20label%3A%22good%20first%20issue%22)

## Ask a question

Start with this documentation site, then search the [community discussions](https://github.com/orgs/Sunbird-RC/discussions). If you still need help, open a new discussion. See [Discussion forum](/community/discussions) for all the ways to reach the community.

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

## Improve documentation

Documentation fixes are real contributions and an ideal first one; if something tripped you up during setup, that's a genuine bug. Most user-facing documentation lives on this site; Markdown in the `sunbird-rc-core` repository covers the build, the services and the compose setup.

Useful documentation contributions include:

* making a page clearer or easier to follow
* fixing typos, broken links or wrong commands
* adding a section about something new
* documenting something that was previously left out

To suggest a change to this site, [open an issue](https://github.com/Sunbird-RC/sunbird-rc-core/issues/new/choose) with the **Documentation** template, naming the page and what should change. For in-repository docs, open a pull request.

## How we work as a community

::: info
For code and documentation contributions to `sunbird-rc-core`, the [contributing guide](https://github.com/Sunbird-RC/sunbird-rc-core?tab=contributing-ov-file#sunbird-rc-contributing-guide) (`CONTRIBUTING.md`) is the authoritative process. If anything on this page conflicts with it, follow `CONTRIBUTING.md`.
:::

1. **Engage with the community**

   You can engage using [Discussions](https://github.com/orgs/Sunbird-RC/discussions) for general questions, Ideas & Enhancement suggestions, Show & tell, etc.

2. **Create an issue (or a ticket)**

   [New issue](https://github.com/Sunbird-RC/sunbird-rc-core/issues/new/choose) offers these choices:

   ![The choices on Sunbird RC's GitHub New issue page: bug report, documentation, feature request, and links to discussions, the docs and security reporting](/images/community/github-new-issue.png)

   1. Provide sufficient details i.e. Title, Description, Screenshots, Videos, Environment, etc
   2. Create it in the [sunbird-rc-core repository](https://github.com/Sunbird-RC/sunbird-rc-core/issues/new/choose) by selecting the issue template: Bug report, Feature request or Documentation
   3. Never report a security vulnerability in a public issue; use the **Security → Report a vulnerability** tab on the [sunbird-rc-core repository](https://github.com/Sunbird-RC/sunbird-rc-core/security) instead
3. **Find issues to contribute**
   1. Look for issues/items tagged as “[good first issue](https://github.com/Sunbird-RC/sunbird-rc-core/issues?q=is%3Aissue%20is%3Aopen%20label%3A%22good%20first%20issue%22)”. If there are no good first issues, see the [Roadmap](/learn/roadmap).
   2. Navigate using the components (labels) to find items relevant to your skillset/area of interest
   3. Comment on the ticket by tagging at least the current assignee and the reporter to get more clarity if needed or validate your approach to solving the issue. If you are clear on what needs to be done, you can go ahead & create a Pull Request to contribute code.
4. **Processes and Rituals**
   1. Assume you have identified a ticket you wish to contribute
   2. Self-assign the ticket
   3. Ensure it has sufficient details
      1. Meaningful Title e.g. As a \<user persona>, I should be able to \<do something>, so that \<I benefit from it>
      2. Clear Description e.g. What is the problem?, Proposed Solution, Implementation Approach
         1. Acceptance criteria or Test cases
   4. Labeled appropriately to tag the Component, Priority, Issue Type
   5. Assigned to someone/you - only one person ideally
   6. Estimated time/days for completion, Target date
   7. Tagged to a Sprint
   8. Tag the Component owner/maintainer to review the implementation approach, code contribution
5. **Governance**
   1. Review and merge rules are in the [contributing guide](https://github.com/Sunbird-RC/sunbird-rc-core?tab=contributing-ov-file#sunbird-rc-contributing-guide).
   2. To mark an issue as a duplicate, add \[Duplicate] to its title and close it with a link to the original issue in a comment.

## Code of Conduct

Everyone taking part is expected to follow the [Code of Conduct](/community/code-of-conduct).
