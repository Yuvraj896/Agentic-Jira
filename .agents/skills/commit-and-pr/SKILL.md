---
name: commit-and-pr
description: "Commit the current work or open a pull request for it, in this repository's format. Run only when the user asks."
disable-model-invocation: true
---

# Commit and PR

Do only what was asked: a commit is not permission to push, and a push is not permission to open a PR.

1. **Look at the work:** `git status --short --branch`, `git diff --stat` and `git diff --cached --stat`, then the diff of the files that belong together. Read new files too.
   Done when you can say in one sentence what changes and why.
2. **Choose one logical change.** Stop and ask when the worktree mixes unrelated work, or when a file you did not expect has changed.
   Done when every selected file serves that sentence, and none holds a token, a key or real Jira data.
3. **Use a branch.** On `master`, create one named after the change, such as `feat/group-by-sprint`.
4. **Commit** the selected files by name:

   ```text
   [ABC-123] type(scope): subject

   Why the change was needed, when the subject does not say it.
   ```

   - Add the `[ABC-123] ` part only when the user gives a ticket. Never invent one.
   - Write the subject as an instruction: "add", not "added". Scopes are parts of the system: `tickets`, `session`, `jira`, `docs`.
   - The hooks run the same checks as `make check`. Run `make setup` first in a new clone, or the hooks are not there. If they reformatted files, add those and commit again. If a check fails, fix the cause; never use `--no-verify`.

   Done when `git log -1` shows the commit and `git status` shows nothing of it left behind.
5. **For a PR,** compare with the base first: `git log origin/master..HEAD` and `git diff origin/master...HEAD --stat`. Give it a title in the same format and fill in `.github/pull_request_template.md`. Tick only what was really done, and say which live tests were not run.
   Show the title and body, and push and open it once the user agrees.
   Done when the user has the link.
