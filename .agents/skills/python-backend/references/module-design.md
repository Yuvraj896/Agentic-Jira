# Module Design

Build **deep modules**: a lot of behavior behind a small interface. The interface is everything a caller must know: arguments, order of calls, errors and limits, not only the signature.

A deep module gives:

- **Leverage:** callers get much for little. A service calls `jira.search(jql, limit)` and never learns about pages, custom field IDs or Jira's date format.
- **Locality:** a change stays in one place. If Jira changes how it sends sprints, only `backend/jira/models.py` changes.

## Rules

1. **One owner for each decision.** The router owns HTTP, the service owns what an endpoint does, and `jira` owns how Jira works. Groups in `backend/api/` do not import each other; what they share goes in `dependencies.py` or `jira`. `tests/test_architecture.py` enforces it.
2. **Apply the deletion test.** Imagine removing the module. If the complexity reappears in every caller, it earns its place. If it just disappears, it was a pass-through: remove it.
3. **Hide decisions.** Paging, limits, field IDs and formats belong to the module that owns them. A caller that must know them is a leak.
4. **Move complexity down.** Prefer a harder implementation to a harder interface. Do not hand callers an option, a flag or a required order of calls that the module could settle itself.
5. **Separate logic from I/O.** Fetch in one function, decide in another that takes plain values: `JiraClient` sends the request and `read_response` decides what the answer means. The logic is then testable without a network, mock or fake.
6. **Add an interface when there are two implementations,** not before. No base class, protocol, factory or wrapper class for a single one. A function is enough until there is state to keep.

## Shallow signs

- A function that only renames or forwards another call.
- Several small functions that must be read together to understand one operation. Combine them.
- The same knowledge in two modules, so one change needs both.
- An interface that takes as long to explain as the code behind it.

A sign is not yet a problem. Before changing code for it, name the cost to a caller or maintainer, and a simpler alternative.
