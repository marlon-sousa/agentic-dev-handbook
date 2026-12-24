---
name: handbook-review-change
description: How to have a change reviewed by the independent reviewer. Use before opening a pull request, after every later push to an open one, and when the reviewer's findings come back.
---

# Having a change reviewed

## Starting the reviewer

Start the agent `handbook-reviewer` as a new agent, never as a fork of yourself, which would carry your reasoning. If your tool cannot start agents by name, start one on Opus, or the most capable model you have, at high effort, and give it the text of the reviewer's file, `.claude/agents/handbook-reviewer.md`.

Give it:

1. the repository, and the commits to review, as revisions it can compare;
2. the issues the change belongs to, by their numbers;
3. the documents that bind the change, such as the specification and the architecture;
4. the draft title and description of the pull request.

Never give it your conclusions, your doubts or what you already checked.

For a stack, have each layer reviewed alone, and then the whole stack once, from `main` to its top. One reviewer can do both.

## Handling the findings

1. Check each finding before acting on it. Fix every one that is right, the small ones included.
2. Send a finding you reject back to the reviewer with your reason. A blocking one closes only when the reviewer agrees or the maintainer decides.
3. After the fixes, run the project's checks and go back to the same reviewer with what changed, so that it keeps its context. If your tool cannot resume an agent, start a new reviewer and give it the last report and your answers to it.
4. The review has passed when the verdict on the latest revision is "approve".

A push to an open pull request is reviewed the same way, while its checks run.
