# Jira QA Dashboard

API for the QA Automation Report. Connect with your Jira token, ask a question or write JQL, and get the matching tickets from live Jira. It works for any team and never changes Jira.

This repository is the backend. The UI is developed separately against the [API contract](docs-dev/api.md). See the [architecture](docs-dev/architecture.md) for how it works.

## Install the requirements

You need Linux, macOS or WSL, with Git, Make and Python 3.13 or newer.

On Fedora:

```sh
sudo dnf install -y git make python3.13
```

On Debian 13, Ubuntu 25.04 or newer:

```sh
sudo apt-get install git make python3 python3-venv
```

You also need:

- **Access to Jira,** through the office network or VPN.
- **Your own Jira token.** In Jira, open your profile and choose **Personal Access Tokens**.
- **An OpenAI API key,** only for asking questions. Searching with JQL works without it.

## Set up the repository

Do this once. Run all later commands from the repository root too.

```sh
git clone https://github.com/Yuvraj896/Agentic-Jira.git
cd Agentic-Jira
make setup
```

`make setup` creates `.venv`, installs the dependencies, creates `.env`, and installs the Git hooks that check every commit. Git does not copy hooks with a clone, so your commits are not checked until you run it.

Then add your OpenAI key to `.env`, which Git ignores. [.env.example](.env.example) explains every setting.

```sh
OPENAI_API_KEY=your-key
```

Never put a Jira token in `.env`: each user enters their own in the app.

## Start the app

```sh
./run.sh
```

The API is then on <http://localhost:8000> and reloads when you edit code. Stop it with `Ctrl+C`. Restart it after changing `.env`.

When the requirements change, `./run.sh` installs them before it starts.

## Try it

Open <http://localhost:8000/docs> and run these in order:

1. `POST /api/session` with `{"pat": "your Jira token"}`. The browser keeps the session for the next calls.
2. `POST /api/tickets/ask` with `{"question": "approved automation runs of SAM in this sprint"}`.
3. `POST /api/tickets/search` with `{"jql": "project = SAM ORDER BY created DESC"}`.

Enter your Jira token only there. Never put it in code, chat or screenshots.

## Test and check

```sh
make check                                # what every commit and CI run: format, rules, types, unit tests
make test                                 # unit tests
make test ARGS="tests/jira -k sprint"     # some unit tests
make test ARGS=--cov                      # unit tests with coverage
make test-backend                         # the running API with real Jira and OpenAI; asks for your token
make                                      # all commands
```

## Clean up

Delete `__pycache__` and the caches of mypy, Ruff, pytest and coverage:

```sh
make clean
```

Delete `.venv` too, when installed packages look broken. `make setup` installs it again. Until then, you cannot commit, because the Git hooks need it:

```sh
make clean-all
```

Neither deletes `.env` or your code. To remove only the bytecode caches or a stale mypy cache by hand:

```sh
find . -name .venv -prune -o -type d -name __pycache__ -exec rm -rf {} +
rm -rf .mypy_cache
```

### Free the port after a crash

If port 8000 is still in use, look at what is running before you stop it:

```sh
pgrep -af "uvicorn backend.main:app"
pkill -f "uvicorn backend.main:app"
```

## Find your way

```text
backend/
  main.py          the app, and the list of all endpoint groups
  config.py        settings from .env
  api/             the endpoints the UI calls, one folder per group
    session/         connect to and disconnect from Jira
    tickets/         question or JQL to tickets
  jira/            everything that knows Jira: requests, fields, parsing
tests/             unit tests, no network
tests_backend/     the running API with real services
tests_ui/          rules for browser tests; the UI owner adds the tests
ast-grep/          code rules that run on every commit
docs-dev/          architecture and API contract
.agents/skills/    how to do common tasks, for people and AI agents
```

**API endpoints are defined in `backend/api/<group>/router.py`.** Beside it, `models.py` holds the requests and responses, and `service.py` does the work.

## Contribute

1. Read [AGENTS.md](AGENTS.md). It links the rules and skills. AI agents read it by themselves.
2. [Set up the repository](#set-up-the-repository), so the Git hooks are installed.
3. Work on a branch. `git commit` runs the same checks as `make check` and stops when something fails. If they only reformatted files, add them and commit again.
4. Write commit messages as `type(scope): subject`, for example `feat(tickets): search by sprint`. Start with the Jira ticket when there is one: `[ABC-123] fix(jira): read empty sprints`. Types include `feat`, `fix`, `refactor`, `test`, `docs`, `build`, `ci` and `chore`.
5. Run `make test-backend` before opening a PR. CI cannot reach Jira, so it runs only `make check`.

## Troubleshoot

| Problem                                  | What to do                                                         |
| ---------------------------------------- | ------------------------------------------------------------------ |
| Could not reach Jira                     | Check the VPN and `JIRA_BASE_URL`                                  |
| Jira rejected the access token           | Create a new token in your Jira profile and connect again          |
| OpenAI rejected OPENAI_API_KEY           | The key is wrong or expired: replace it in `.env` and restart      |
| OpenAI's rate limit or quota was reached | Check billing for the API project; ChatGPT plans do not include it |
| The UI is always "not connected"         | See [calling it from the browser](docs-dev/api.md#calling-it-from-the-browser) |
