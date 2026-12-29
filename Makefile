# Every task except starting the app, which is ./run.sh.
# The line above a target is its text in `make help`.
.DEFAULT_GOAL := help
SHELL := /bin/bash

# The first of these that is new enough. Only used to create .venv.
PYTHON = $(shell for name in python3.13 python3.14 python3; do \
	$$name -c 'import sys; sys.exit(sys.version_info < (3, 13))' 2>/dev/null && echo $$name && break; done)

.PHONY: help setup check test test-backend clean clean-all

# List the commands
help:
	@awk '/^# /{text=substr($$0,3);next} text&&/^[a-z-]+:/{printf "make %-14s %s\n",substr($$1,1,index($$1,":")-1),text} {text=""}' Makefile

# Install what is missing: .venv, dependencies, Git hooks and .env
setup: .venv/installed.txt
	@if git rev-parse --git-dir >/dev/null 2>&1; then .venv/bin/prek install --quiet; fi
	@test -f .env || { cp .env.example .env; echo "Created .env. Add OPENAI_API_KEY to it to ask questions."; }

.venv/installed.txt: requirements.txt requirements-dev.txt
	@test -n "$(PYTHON)" || { echo "Install Python 3.13 or newer, then run this again." >&2; exit 1; }
	@test -x .venv/bin/python || $(PYTHON) -m venv .venv
	@echo "Installing dependencies"
	@.venv/bin/python -m pip install --quiet --disable-pip-version-check -r requirements-dev.txt
	@touch $@

# Run what every commit and CI check: format, rules, types, unit tests
check: setup
	@.venv/bin/prek run --all-files

# Run the unit tests, or some: make test ARGS="tests/jira -k sprint"
test: setup
	@.venv/bin/pytest $(ARGS)

# Test the running API with real Jira and OpenAI; asks for your token
test-backend: setup
	@if [[ -z "$$JIRA_TEST_PAT" ]]; then read -rsp "Jira token (hidden, not stored): " JIRA_TEST_PAT; echo; fi; \
	export JIRA_TEST_PAT; .venv/bin/pytest tests_backend $(ARGS)

# Delete caches: __pycache__, mypy, Ruff, pytest, coverage
clean:
	@find . -name .venv -prune -o -type d -name __pycache__ -exec rm -rf {} +
	@rm -rf .mypy_cache .ruff_cache .pytest_cache .coverage htmlcov .agentic-review
	@echo "Deleted caches"

# Delete caches and .venv; `make setup` installs it again
clean-all: clean
	@rm -rf .venv
	@echo "Deleted .venv"
