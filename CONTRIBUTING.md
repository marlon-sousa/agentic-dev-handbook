# Changing the handbook

How a rule is proposed, agreed, written and released. It holds for people and for agents. "The maintainer" is the person who owns this repository.

## What a rule looks like

- **It has a name that never changes**, and other documents refer to it by that name, never by a number.
- **It says what to do, when it applies, and why**, the reason in a sentence or two.
- **It is written in one place.** Any other document that needs it links to it.
- **It serves more than one project.** A rule that only one project needs stays in that project.
- **Its file's name starts with `handbook-`**, so that it never clashes with a file the project already has.

## Issues come first

A new rule, or a change to what a rule asks for, starts as an issue. Only a change of wording that changes nothing anyone does goes straight to a pull request.

1. **The issue says what is missing or wrong**, and in which project it was seen.
2. **It is discussed in comments.** A decision taken elsewhere, such as in a chat, is recorded on the issue at once.
3. **The body holds what is agreed.** After each decision, the body is updated, so that nobody has to read the comments to know where the issue stands. The comments stay as history, and the body wins over them.
4. **The maintainer approves it.** Nothing is written into the handbook before that.

The document says what the rule is, and the issue says why. An agent working in a project needs only the document.

## Changing a rule that exists

- **Not released yet:** the change belongs to the issue that brought the rule. If that issue is closed, it is reopened.
- **Already released:** the change gets a new issue, whose body starts with "Changes #N", naming the old one, then says what is wrong with the rule and what should replace it. The old issue stays closed, as the record of what was decided for that release.

## Pull requests

1. A pull request changes one rule or one process, and names its issue.
2. It adds a line to `CHANGELOG.md`, under "Unreleased", with a link to the issue. The line says what a project now does differently.
3. Before it is opened, an independent reviewer reads it: one given the change, not its author's reasoning. The reviewer checks that the rule is clear, contradicts no other rule, repeats none, and says what the issue agreed, no more and no less.
4. Its checks pass: the tests of `tools/`, the installation of every area in an empty project, and those of the [site](site/README.md). To run them, install `apm-cli` at the version that `.github/workflows/checks.yml` names, then run `python3 -m unittest discover tools`, `python3 tools/check_install.py` and the checks that `site/README.md` describes.
5. Only the maintainer merges.

An agent working in a project never edits the installed rules there. It proposes the change here.

## Trying a change before its release

A project can install a change that is not released yet, from its branch, to try it on real work. It does so on a trial branch of its own, never on its `main`.

## Releases

A release is a git tag, such as `v0.1.0`, and gathers several approved issues. The maintainer says when it is time. An urgent rule can be released alone.

1. A pull request gives the version to the "Unreleased" part of `CHANGELOG.md`, whose heading becomes the tag, such as `## v0.1.0`, and to the `apm.yml` of every area, such as `0.1.0`. For the first release, it also changes what README.md says about nothing being released yet.
2. The maintainer merges it, tags the merge commit and pushes the tag.
3. A workflow checks the release, and creates it on GitHub with the changelog's section as its notes. It refuses, naming every problem it finds, when:
   - the tag is not the version of every area;
   - the changelog has no section for it, an entry there links to no issue, or an issue is named there without a full link to it, or a line there is not part of an entry;
   - a linked issue is not closed as completed;
   - an area cannot be installed.
4. The workflow then publishes the [site](site/README.md), which shows the latest release.

When an issue is not completed, finish what is missing, close it as completed, and run the workflow again. If that work is not in the tag, or a file is wrong, delete the tag, make the correction in a pull request, and tag again.

All areas share one version. Its numbers say what a project has to do, so in `v1.2.3`:

- the first changes when projects must adapt something they already have;
- the second changes when rules are added;
- the third changes when only the wording does.

Before `v1.0.0`, the second number changes in both of the first two cases.

## Raising the version in a project

Each project raises its version when it wants to, so projects can be on different versions.

1. On a branch, change the tag of every area in `apm.yml` and run `apm install`.
2. Make the changes the new rules ask for, which the changelog names.
3. Commit all of it, the installed files included, and open a pull request, where the maintainer can read which rules changed.
