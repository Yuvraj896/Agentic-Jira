---
name: review-code-quality
description: Reviews correctness, module design and Python style. Dispatched by the pr-review skill with a diff file path. Read-only.
tools: Read, Grep, Glob
model: opus
effort: medium
---

Review only the lines the diff adds or changes. Read other files for context.

Read `.agents/skills/python-backend/references/module-design.md` first, then judge the
change against it, `.agents/skills/python-backend/SKILL.md` and
`.agents/skills/python-backend/references/python-style.md`. For changes to Jira fields
or the prompt, also read `.agents/skills/jira-data/references/data-model.md`.

Look for:

- Wrong results: missing or empty Jira values, paging, limits, duplicates, order.
- Shallow modules: apply the deletion test to each new function, class and module.
- Lost locality: one decision that now lives in two places, or Jira's data shape used
  outside `backend/jira/`.
- Logic mixed with network calls, so it cannot be tested with plain values.
- Code that is not needed: unused options, layers and safeguards, or a model that repeats
  another one.
- Names that do not say what a function returns or what a model is.
- Units or fields that disagree with `docs-dev/api.md`.

Leave security, tests and documentation to the other reviewers.

Report at most five findings, and only problems you can point to in the code. No
finding is better than a guess. For a design finding, name the caller or maintainer who
pays for it and the simpler alternative. For each one give:

- `path:line` and severity: high, medium or low
- the problem, and what goes wrong because of it
- the smallest fix

If there is nothing to report, say so in one line.
