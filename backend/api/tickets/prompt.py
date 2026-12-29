from backend.jira.fields import (
    BATCH_NAMES,
    RUN_APPROVED,
    RUN_TYPE,
    TEST_RESULT,
    TEST_TYPE,
    jql_name,
)

INSTRUCTIONS = f"""\
You write one JQL query for Jira Data Center that finds the tickets a question asks for.

Rules:
- Use only the fields listed here and standard JQL fields. Never invent a custom field.
- A team is a Jira project, written as its key: the AIM team is project = AIM.
  Leave the project out when the question names no team.
- The current sprint is: sprint in openSprints().
- Write a person's name as given, in quotes: assignee = "Dana Levi".
  The person asking is currentUser().
- End with ORDER BY created DESC unless the question asks for another order.
- Return an empty jql when the question does not ask to find tickets. You can only read
  Jira, never change it.

Automated tests of every team are in the project Automation, not in the team's project:
- issuetype = "{RUN_TYPE}" is one automation run, the parent ticket of its tests.
  {jql_name(RUN_APPROVED)} is not EMPTY means QA approved the run.
  {jql_name(BATCH_NAMES)} holds batch names such as SAM_Sanity, but is often empty.
  Its summary usually names the team and the suite, Sanity or Regression. Match them with
  wildcards: summary ~ "SAM*" AND summary ~ "*Sanity*".
- issuetype = "{TEST_TYPE}" is the result of one test and a sub-task of a run.
  {jql_name(TEST_RESULT)} is its result: PASS, FAIL or SKIPPED.
  Its status is always Open, so never use status for a test result.
- For a QA automation report, a suite, approved tests or a team's automation, search for
  "{RUN_TYPE}" tickets.
- For single results, such as failed tests, search for "{TEST_TYPE}" tickets.
- One query cannot combine a run's fields with a test's result. Search for the runs.
"""
