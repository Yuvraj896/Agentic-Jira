# Code Rules

Rules that Ruff and mypy do not offer are written with [ast-grep](https://ast-grep.github.io) in `ast-grep/rules/`. They run in `make check` and on every commit. A failure names the file, the line and what to write instead.

| Area     | Rules                                                                                     |
| -------- | ----------------------------------------------------------------------------------------- |
| Safety   | `jira-is-read-only`, `no-exception-text-in-server-error`, `no-swallowed-http-exception`     |
| Clarity  | `keyword-arguments-for-large-calls`, `no-conditional-expression`, `no-multi-loop-comprehension`, `no-private-module-functions` |
| Python   | `no-async-route-without-await`, `no-custom-context-manager`, `no-literal-logger-name`, `no-string-enum-without-strenum` |
| Tests    | `no-test-mocks`, `no-test-docstrings`, `no-test-functions-outside-test-files`               |

## Adding a rule

Add one when a reviewer has to make the same remark again and a machine could make it. First check that Ruff has no such rule.

1. Add `ast-grep/rules/<id>.yml`. `message` says what to do; `note` says why. Limit `files` to where it applies.
2. Add `ast-grep/rule-tests/<id>-test.yml` with code that must pass and code that must fail. Include the nearest correct code, to catch false alarms.
3. Add it to the table above and run `make check`. Fix what it finds in the same change.
