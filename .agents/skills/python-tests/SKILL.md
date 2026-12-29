---
name: python-tests
description: "Python test design: choose the suite, then write or review unit tests and black-box backend tests. For running tests or diagnosing failures use python-run-tests."
---

# Python Test Design

1. **Choose the suite.**

   | Suite            | Proves                                              | How                                                      |
   | ---------------- | --------------------------------------------------- | -------------------------------------------------------- |
   | `tests/`         | Our logic: numbers, parsing, error mapping, limits   | Calls our functions with plain values. No network.       |
   | `tests_backend/` | The running API with real Jira and OpenAI           | HTTP only. Read its [rules](../../../tests_backend/AGENTS.md). |
   | `tests_ui/`      | What a user sees and does                           | A real browser. Read its [rules](../../../tests_ui/AGENTS.md). |

   Test each rule once, in the first suite that can prove it. `tests_backend/` proves that the parts work together and that Jira behaves as we assume; it does not repeat every edge case.
   Done when the behavior has one home.
2. **Use real things.** Do not use mocks, fakes, `monkeypatch` or patched transports: such a test keeps passing when the real service disagrees. If logic is hard to test without one, it is mixed with I/O; separate them as [module design](../python-backend/references/module-design.md) describes.
   Done when every input is a plain value or a real service. The `no-test-mocks` code rule rejects the usual mocking tools.
3. **Write it** following [unit tests](references/unit-tests.md) and [assertions](references/assertions.md).
   Done when the test fails if you break the behavior. Try it: break the line, run the test, restore the line.
4. Run it with `python-run-tests`.
