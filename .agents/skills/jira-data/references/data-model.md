# Jira Data Model

Checked on live Jira (Data Center, REST API v2) on 2026-12-27. Normal JQL returns everything here; the Xray API is not needed.

```text
Auto Process            one automation run; holds the approval
├── Auto Test           one test result; holds PASS, FAIL or SKIPPED
└── Auto Process Stage  a build stage; no result
```

All three are in the project `Automation` (key `AUT`). The last two are sub-tasks, linked by `parent`.

| Meaning       | On           | Field               | Value                                                       |
| ------------- | ------------ | ------------------- | ----------------------------------------------------------- |
| Approved      | Auto Process | `customfield_13017` | A list containing `Yes`, or empty                           |
| Batch names   | Auto Process | `customfield_12713` | Labels such as `SAM_Sanity`; often empty                    |
| Result        | Auto Test    | `customfield_12714` | `PASS`, `FAIL` or `SKIPPED`                                 |
| Original test | Auto Test    | `customfield_12712` | A ticket, for example `SAM-1657`                            |
| Report link   | Auto Test    | `customfield_12818` | An HTML link; its address can be the word `null`            |
| Sprint        | any          | `customfield_10104` | A list of text values: `...Sprint@1f[id=365,...,name=...]`  |

## Rules that follow

- **Approval and results are on different tickets.** JQL cannot join them: search for the runs, then for the tests with `parent in (AUT-1, AUT-2)`.
- **Approved does not mean passed.** Approval marks the official run, which can contain failures.
- **A result ticket's status is always `Open`.** Use the result field.
- **A team's automation is not in the team's project.** `project = SAM` finds SAM's own tickets. SAM's runs are in `Automation`, usually with SAM in the summary.
- **Team** of a test is the project of its original test: `SAM-1657` belongs to SAM. The `Scrum Team` field is empty on automation tickets.
- **Suite** has no field. Look for "sanity" or "regression" in the run's batch names and summary.
- **A run can have no results.** About half the runs in a sprint, such as nightly ones, have only stages.
- **Ticket text can contain passwords.** Do not request, log or forward descriptions and test steps.

## Useful JQL

```sql
issuetype = "Auto Process" AND sprint in openSprints() ORDER BY created DESC
issuetype = "Auto Process" AND cf[13017] is not EMPTY ORDER BY created DESC
issuetype = "Auto Test" AND cf[12714] = FAIL AND sprint in openSprints()
```
