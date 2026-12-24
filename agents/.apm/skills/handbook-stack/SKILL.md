---
name: handbook-stack
description: How to open, extend and follow a GitHub stack of pull requests. Use when work is split into pull requests that depend on each other, before pushing to a branch of an open stack, and when one of its pull requests merges.
---

# Stacks of pull requests

A stack is a chain of pull requests, each built on the one below and declared to GitHub as one stack. Each pull request in it is a layer.

## Which tool to use

Use `gh stack`, GitHub's own tool for stacks, when all of these are true:

- `gh extension list` shows it;
- `gh api graphql -f query='{viewer{login}}'` answers without an error. `gh stack` and `gh pr` need that part of GitHub, and a cloud session refuses it today;
- nobody else pushes to the stack, or merges part of it, while you work on it. `gh stack` pushes every layer by force, and does not stop for commits that are not yours.

Otherwise, use `git` and GitHub's REST API. Each step below gives both ways.

When you use `gh stack`:

- **Set it up once in each clone,** so that it does not stop to ask: `git config rerere.enabled true` and `git config remote.pushDefault origin`.
- **Give it the arguments and flags written here.** Without them, some commands open a menu or an editor and wait for a person. Never run `gh stack modify` or `gh stack switch`, which always do. For anything else, read `gh stack <command> --help`.
- **Read what it prints.** Some commands report success after a warning, with a step not done.

## Opening a stack

1. Start each layer from the current tip of the layer below. The first starts from `main`, after a `git pull` there.
   - With `gh stack`: `gh stack init <branch>` for the first, and `gh stack add <branch>` for each one after it, once the layer below is committed. When the branches exist already, `gh stack init <first> <second>` takes them, bottom first.
   - With `git`: `git switch -c <branch> <branch below>`.
2. Make each layer pass every check of the project alone, since GitHub applies the rules of `main` to all of them.
3. Have each layer reviewed, and then the whole stack.
4. Push the branches: `gh stack push`, or `git push -u origin <branch>` for each one.
5. Open the pull requests from the bottom up. The base of each one is the branch below it, and its description says its place, such as "2 of 3".
   - With `gh`: `gh pr create --title "<title>" --head <branch> --base <branch below> --body-file <file>`.
   - With the REST API:

     ```sh
     gh api -X POST repos/<owner>/<repo>/pulls -f title="<title>" -f head=<branch> -f base=<branch below> -F body=@<file>
     ```

6. Declare the stack.
   - With `gh stack`: `gh stack submit --auto`. Run it only when every layer has its pull request, because it opens the missing ones as drafts, with a title and a description of its own.
   - With the REST API, giving the pull requests in order, bottom first:

     ```sh
     echo '{"pull_requests":[<first>,<second>]}' | gh api -X POST repos/<owner>/<repo>/stacks --input -
     ```

7. Read the stack back from GitHub, and check that every layer is there, in order. Do it whichever way you used, and again after adding a layer. This also gives the stack's number:

   ```sh
   gh api "repos/<owner>/<repo>/stacks?pull_request=<number>"
   ```

## While the stack is open

- **Before changing an open stack,** run `git fetch origin`, and check that `git log <branch>..origin/<branch>` prints nothing for every layer. A commit there is missing from your clone, and a force-push would lose it, so take it first. After a merge, do it as "When a layer merges" says.
- **To work on a stack that is not in your clone,** run `gh stack checkout <number>`, or fetch and switch to its branches with `git`.
- **New work goes on top,** in a new layer. That includes what comes up while the maintainer reviews.
  - With `gh stack`: run `gh stack top` and `gh stack add <branch>`, then push, open the pull request and declare it as above.
  - With the REST API: open the pull request on the branch of the last layer, then add it:

    ```sh
    echo '{"pull_requests":[<number>]}' | gh api -X POST repos/<owner>/<repo>/stacks/<stack>/add --input -
    ```

- **A lower layer changes only when it needs to pass its own checks.**
- **You may force-push your own branches,** with `--force-with-lease`, and say afterwards what changed. Never force-push someone else's.
- **After rewriting a layer, rebase every layer above it at once.** Otherwise the old commits show up in the diffs above.
  - With `gh stack`: from the layer you changed, run `gh stack rebase --upstack`, then `gh stack push`. When it stops at a conflict, solve it, run `git add`, and then `gh stack rebase --continue`. If you removed a commit from the layer, use the other way, because `gh stack` can bring it back.
  - With `git`: before rewriting, note the old tip of each layer. Then, for each one above, bottom first, run `git rebase --onto <new tip below> <old tip below> <branch>` and push it with `--force-with-lease`.
- **When a stack cannot merge because `main` moved ahead,** rebase all of it.
  - With `gh stack`: `gh stack rebase`, then `gh stack push`.
  - With `git`: run `git fetch origin main`, rebase the lowest layer on `origin/main`, and then every layer above, as in the previous point.
- **Never merge a lower branch into an upper one.** GitHub drops merge commits when it rebases a stack, and the conflicts they solved come back.
- **When a push starts no checks,** which can happen to a layer in the middle, start them by hand, if the workflow allows it with `workflow_dispatch`:

  ```sh
  gh api -X POST repos/<owner>/<repo>/actions/workflows/<file>/dispatches -f ref=<branch>
  ```

## When a layer merges

The maintainer merges a stack from the bottom up, or all of it at once from its top. An agent never runs `gh stack merge`. A stack is never squashed, because a squash loses each commit's own message.

GitHub then rebases the layers above. Before working on one of them again, take GitHub's version of each:

1. Run `git fetch origin`, then `git switch <branch>`.
2. Check that nothing local would be lost: `git status --short` and `git log --cherry-pick --right-only origin/<branch>...HEAD`, with three dots, both print nothing. If the second prints a commit, look for the same change in `git log origin/<branch>`, because GitHub's copy can differ when `main` changed nearby. Go on only when every commit printed is there.
3. Run `git reset --hard origin/<branch>`.

With `gh stack`, run `gh stack sync --prune` after that, never before, because it would push your old copy over GitHub's. It also deletes your local branches of the merged layers, so first check that `git log --cherry-pick --right-only origin/main...<merged branch>` prints nothing for each. If it says "Sync aborted", your clone and GitHub have different layers: run `gh stack unstack --local`, then `gh stack checkout <number>`.

## Reporting

A message about a stack lists its pull requests bottom first, in the order they merge.
