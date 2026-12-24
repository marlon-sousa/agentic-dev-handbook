# agentic-dev-handbook

How we work and how we build: the process, architecture and language rules shared by several projects, for people and for the agents that work with them.

Each project used to carry its own copy of these rules, and the copies drifted apart. Here each rule is written once, released under a version, and installed by the projects that want it.

**Nothing is released yet.** The first version will hold the first rules of `agents`, `quality` and `writing`. [CONTRIBUTING.md](CONTRIBUTING.md) says how the handbook itself is changed and released.

## Reading it

The rules, the skills and the changelog of the latest release can be read on [the handbook's site](https://marlon-sousa.com/agentic-dev-handbook/).

## Areas

The handbook is divided into areas. Each one is a folder and a package of its own, so a project can start with one area and add others later.

- `agents`: how agents work, such as planning, working in parallel, stacking pull requests and reviewing.
- `architecture`: the domain, its services and policies, ports and adapters, whatever the language.
- `languages`: what one language adds, such as `languages/rust`.
- `quality`: the specification, the tests and the checks a change must pass.
- `writing`: documents, comments and messages that read well, with a screen reader included.
- `project`: issues, bugs, the backlog and the planning of releases.

## Kinds of files

A rule reaches an agent when it is needed, so each text is written as one of four kinds:

1. **A general rule** loads whenever an agent starts. There are few of them, and they are short.
2. **A rule with a path** loads when the agent opens a matching file, such as the Rust rules with a `.rs` file.
3. **A skill** loads when the agent does a certain task, such as opening a pull request.
4. **An agent** does a job for another one, with its own instructions and effort, such as the independent reviewer.

## Using it in a project

The handbook is installed with [APM](https://github.com/microsoft/apm), a package manager for agent files. Once there is a release, a project lists the areas it wants in its `apm.yml`, all at the same version. For example, with `v0.1.0`:

```yaml
name: my-project
version: 0.1.0
targets: [claude]
dependencies:
  apm:
    - marlon-sousa/agentic-dev-handbook/agents#v0.1.0
    - marlon-sousa/agentic-dev-handbook/quality#v0.1.0
    - marlon-sousa/agentic-dev-handbook/writing#v0.1.0
```

Then `apm install` writes the files into the project, and `apm.lock.yaml` records the exact commit they came from.

- **Commit what is installed.** An agent reads its rules as it starts, before it could install anything, so they must already be in every clone and every worktree.
- **Never edit an installed file.** Change the rule here instead, as [CONTRIBUTING.md](CONTRIBUTING.md) says. `apm audit --ci` fails when an installed file was edited.
- **A project keeps its own rules beside these.** What the project is, its specification, the map of its architecture and the rules only it has stay in the project.

## Licence

Licensed under either the [Apache License, Version 2.0](LICENSE-APACHE) or the [MIT licence](LICENSE-MIT), at your option.
