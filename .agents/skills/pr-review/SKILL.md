---
name: pr-review
description: "Use when reviewing a PR or branch of this repository, or posting that review to GitHub."
---

# PR Review

You run the review. Four read-only specialists judge the diff; you check their findings and write one review.

1. **Resolve the target.** For a PR, use `gh pr view <PR> --json title,body,baseRefName,headRefName` and fetch its head. For a branch, the base is `git merge-base origin/master <head>`.
   Done when the base, the head and the purpose of the change are known.
2. **Build the diff:**

   ```bash
   mkdir -p .agentic-review
   git diff --unified=80 --find-renames <base> <head> > .agentic-review/pr.diff
   ```

   Done when the diff is not empty.
3. **Dispatch in one message** `review-code-quality`, `review-security`, `review-test-coverage` and `review-documentation-coverage`, each with the diff path and the purpose of the change. Meanwhile, run `make check` if the head is checked out, look in the PR for the result of `make test-backend`, and apply the [gates](references/gates.md) yourself.
   Done when every specialist has replied or its failure is recorded.
4. **Check the findings.** Read the code behind each one and drop those it disproves. Merge duplicates. Mark problems the change did not introduce as pre-existing.
   Done when every remaining finding has a file, a line, a consequence and a fix.
5. **Show the draft:** a one-paragraph summary, findings from high to low, the check results, and a verdict. Any high finding means `REQUEST_CHANGES`, other findings mean `COMMENT`, and none means `APPROVE`.
6. **Post only after the user approves**, as one review. Do not change the reviewed code unless asked.

## Severity

- **high:** a bug, leaked secret or data, broken API contract, or broken rule from `AGENTS.md`
- **medium:** missing error handling or tests that could let wrong behavior through
- **low:** readability and upkeep

A design problem is medium when it spreads knowledge across modules or gives callers a hidden obligation, and low when its cost stays local.
