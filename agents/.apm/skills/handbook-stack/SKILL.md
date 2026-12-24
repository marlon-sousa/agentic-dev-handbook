---
name: handbook-stack
description: How to open, extend and follow a GitHub stack of pull requests. Use when work is split into pull requests that depend on each other, before pushing to a branch of an open stack, and when one of its pull requests merges.
---

# Stacks of pull requests

A stack is a chain of pull requests, each built on the one below and declared to GitHub as one stack. Each pull request in it is a layer. The commands here use GitHub's REST API, which also works in a cloud session, where `gh pr` and `gh stack` may not.

## Opening a stack

1. Start each layer from the current tip of the layer below. The first starts from `main`.
2. Make each layer pass every check of the project alone, since GitHub applies the rules of `main` to all of them.
3. Have each layer reviewed, and then the whole stack.
4. Open the pull requests from the bottom up. The base of each one is the branch below it, and its description says its place, such as "2 of 3":

   ```sh
   gh api -X POST repos/<owner>/<repo>/pulls -f title="<title>" -f head=<branch> -f base=<branch below> -F body=@<file>
   ```

5. Declare the stack, with the pull requests in order, bottom first:

   ```sh
   echo '{"pull_requests":[<first>,<second>]}' | gh api -X POST repos/<owner>/<repo>/stacks --input -
   ```

6. Read the stack back, and check that every layer is there, in order. This also gives the stack's number:

   ```sh
   gh api "repos/<owner>/<repo>/stacks?pull_request=<number>"
   ```

## While the stack is open

- **New work goes on top,** in a new layer. That includes what comes up while the maintainer reviews. Open its pull request on the branch of the last layer, then add it:

  ```sh
  echo '{"pull_requests":[<number>]}' | gh api -X POST repos/<owner>/<repo>/stacks/<stack>/add --input -
  ```

- **A lower layer changes only when it needs to pass its own checks.**
- **You may force-push your own branches,** with `--force-with-lease`, and say afterwards what changed. Never force-push someone else's.
- **After rewriting a layer, rebase every layer above it at once,** bottom first. Otherwise the old commits show up in the diffs above. Before rewriting, note the old tip of each layer, then for each one above run `git rebase --onto <new tip below> <old tip below> <branch>` and push it with `--force-with-lease`.
- **When a stack cannot merge because `main` moved ahead,** run `git fetch origin main`, rebase the lowest layer on `origin/main`, and then every layer above, the same way.
- **Never merge a lower branch into an upper one.** GitHub drops merge commits when it rebases a stack, and the conflicts they solved come back.
- **When a push starts no checks,** which can happen to a layer in the middle, start them by hand, if the workflow allows it with `workflow_dispatch`:

  ```sh
  gh api -X POST repos/<owner>/<repo>/actions/workflows/<file>/dispatches -f ref=<branch>
  ```

## When a layer merges

The maintainer merges a stack from the bottom up, or all of it at once from its top. It is never squashed, because a squash loses each commit's own message.

GitHub then rebases the layers above. Before working on one of them again:

1. Run `git switch <branch>`.
2. Before fetching, check that nothing local would be lost: `git status --short` and `git log origin/<branch>..HEAD` both print nothing.
3. Run `git fetch origin`, then `git reset --hard origin/<branch>`.

## Reporting

A message about a stack lists its pull requests bottom first, in the order they merge.
