# Automation Project Conventions

This repository is a test-automation project. Read this file before writing or changing any code.
It was generated from the stack chosen in ATID Studio when this starter kit was installed, so the stack and layout below match the templates ATID Studio's Prompt Studio produces for it.

## Stack
- Domain: Web UI
- Language: Python
- Test runner: Pytest
- Automation tool: Playwright

## Folder layout
- `tests/` - test files only
- `pages/` - page objects - locators and page actions
- `context/` - context files extracted with ATID Studio (screens, DB schema, API spec). They are the source of truth for locators, fields and endpoints. Do not guess.

## Key files
- `pages/login_page.py` - page object (locators + page actions)

## Naming
- Test files: `test_<feature>.py`, test functions / methods named `test_<behavior>`
- Page objects: `pages/<screen>_page.py` with class `<Screen>Page`
- No abbreviations and no numbered names (`test1`, `page2`)

## Code style
- Group tests in test classes / suites the way Pytest expects.
- Setup and teardown live in fixtures / lifecycle hooks, never inline at the top of a test.
- Context files mark duplicate elements with `duplicateCount`. Handle them by scoping to a parent container (or `.first()` / an index as a last resort) so locators never match more than one element.
- Values shown as `"[MASKED]"` in context sample rows are private data. Assert on real, valid values; never on the literal string `[MASKED]`.

### Independent Tests Setup & State Healing

Decouple every test with a resilient per-test setup hook (a function-scoped `@pytest.fixture(autouse=True)`) that mimics a real-user session:
1. **Pre-Test State Verification:** Before each test, navigate directly to the application's main landing page (the base URL or its dashboard, e.g., `/dashboard`), then check the authentication state. If already logged in, proceed directly — no unnecessary logout or full re-authentication. If redirected to the login page / unauthenticated, perform the login flow and then navigate to the main dashboard page.
2. **Preserve Client State:** Do NOT clear local storage, session storage or cookies between tests. Reuse the same browser session across tests, as a real user would.
3. **Test Isolation & Self-Healing:** Every test must run on its own, independent of execution order or other tests' outcomes. The setup hook is the recovery mechanism: even if a previous test failed midway on a different page or inside an open modal, it must safely bring the application back to the main dashboard page before the next test starts.

## Configuration and secrets
- Read the base URL from environment variables or a config / `.env` file that is listed in `.gitignore`.
- Never hard-code credentials, tokens, connection strings or environment URLs in code, tests or these instruction files.

## Running the tests
- Run all tests: `pytest`
- Run one test: `pytest tests/test_<feature>.py -k "<test name>"`

## Working rules for the assistant
- Follow the rules in this repository (POM Standard Layers, Locator Strategy, No Hard Waits, Test Data and Secrets, Assertion Quality).
- If the project has no build file or setup module yet, set it up first (scaffold-automation-project skill).
- Before creating a page object, flow or test, look for a matching context file in `context/`.
- After changing tests, run them and report the result. Never claim a test passes without running it.
- Keep changes small and explain what you changed and why.
