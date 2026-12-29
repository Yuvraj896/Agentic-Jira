---
name: python-run-tests
description: "Python validation: run format, lint, types, unit tests and live backend tests, fix a blocked commit, and diagnose failures. For writing tests use python-tests."
---

# Python Validation

1. **Choose the smallest check** that answers the question.

   ```bash
   make test ARGS="tests/jira -k sprint"    # some unit tests
   make test                                # all unit tests
   make check                               # what every commit and CI run
   make test-backend                        # real Jira and OpenAI
   ```

   `make check` also formats files. It fails when it changed something; run it again.
   Done when `make check` passes. Before a PR, or after changing Jira queries, the prompt or an endpoint, `make test-backend` must pass too.
2. **Live tests need the user.** They require the VPN, a valid `OPENAI_API_KEY` in `.env` and a Jira token. The user runs `make test-backend` and types the token at its hidden prompt. Never ask for a token in chat or put one in a command or file. When something is missing, report it as a blocker; do not skip or fake the test.
3. **Diagnose a failure:** read the first traceback and the test that owns it, then the code it calls. Decide whether the test or the code is wrong before changing either. For a live test, also check whether Jira is reachable and still has recent data of that kind.
   Done when the error, the code path and the cause agree.
4. **Fix the cause.** Do not weaken an assertion, skip a test, silence a rule or commit with `--no-verify`. A failing [code rule](../python-backend/references/code-rules.md) says what to write instead. When a rule is wrong for the project, propose changing the rule.
5. **Report** each command and its result, and say which live tests were not run. Failures of live tests can print real tickets: summarize them, do not paste them.

To find lines no unit test runs: `make test ARGS=--cov`.
