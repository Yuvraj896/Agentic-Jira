# Assertions

- **Check exact values.** `== ["AUT-2", "AUT-3"]` catches wrong order, duplicates and extras; `in` and `len` do not.
- **Use different values for things that could be mixed up.** Two teams with one ticket each cannot show that counts were swapped.
- **One behavior per test,** named after it: `test_newest_sprint_is_used`.
- **Errors:** check the type and `status_code`. Match only the part of the message the user needs, not the full sentence.
- **Parametrize** the same behavior with different input. Write separate tests for different behavior.
- **Cover the edges the change creates:** empty, missing, exactly at a limit, and one above it.
- **A bug fix starts with a test that fails because of the bug.**

Coverage shows lines no test runs. It does not show that a test would notice a mistake, so there is no required percentage.
