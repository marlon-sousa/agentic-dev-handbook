# Changelog

What each release asks projects to do differently. [CONTRIBUTING.md](CONTRIBUTING.md) says how a release is made.

## Unreleased

- `agents`: every change is approved by an independent reviewer before its pull request is opened. The reviewer checks it against every rule in `.claude/rules` that applies to the files changed, the project's own included, and a project can add review items of its own in `docs/REVIEW.md`. ([#3](https://github.com/marlon-sousa/agentic-dev-handbook/issues/3))
- `agents`: a pull request does one thing, ideally in under 300 lines of code, and pull requests that depend on each other are opened as a GitHub stack. ([#2](https://github.com/marlon-sousa/agentic-dev-handbook/issues/2))
- `agents`: a problem that is found is fixed, never only written down. ([#4](https://github.com/marlon-sousa/agentic-dev-handbook/issues/4))
- `agents`: an agent asks the maintainer one question at a time, in a plain message that holds all they need to decide. ([#5](https://github.com/marlon-sousa/agentic-dev-handbook/issues/5))
- `agents`: every issue and comment an agent writes on GitHub starts by saying so. ([#6](https://github.com/marlon-sousa/agentic-dev-handbook/issues/6))
- `quality`: the behaviour is agreed with the maintainer and written in the specification before the code. ([#9](https://github.com/marlon-sousa/agentic-dev-handbook/issues/9))
- `writing`: everything a person reads works well with a screen reader, and every reply to the maintainer starts with a heading. ([#11](https://github.com/marlon-sousa/agentic-dev-handbook/issues/11))
- The handbook itself: it has [a site](https://marlon-sousa.com/agentic-dev-handbook/), which shows the rules, the skills and the agents of the latest release. ([#28](https://github.com/marlon-sousa/agentic-dev-handbook/issues/28))
- The handbook itself: a release is checked before it is published, with every one of its issues completed and every area installed in an empty project. ([#14](https://github.com/marlon-sousa/agentic-dev-handbook/issues/14))
