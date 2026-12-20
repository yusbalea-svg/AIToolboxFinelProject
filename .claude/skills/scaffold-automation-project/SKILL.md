---
name: 'scaffold-automation-project'
description: 'Sets up an empty Python + Playwright + Pytest automation project: build file, dependencies, folders, config and .env.example, setup module and a smoke test. Use it when the project has no build file or setup module yet, or when asked to set up / bootstrap the project.'
---

# Scaffold Automation Project

Use this skill when the project folder has no test project yet (no build file, no setup module), or the user asks to set up, bootstrap or initialize the automation project.

## Before you start
- Read the project conventions file first. The stack and folder layout below must match it.
- Look at what already exists. If a build file, a setup module or test code is already there, do not overwrite it: add only what is missing and tell the user what you skipped.

## Stack
- Domain: Web UI
- Language: Python
- Test runner: Pytest
- Automation tool: Playwright

## Steps
1. **Build file** - create `requirements.txt` (one package per line). Add these packages at their latest stable versions, as resolved by the package manager (do not invent version numbers):
   - `pytest`
   - `playwright`
   - `pytest-playwright`
   - `python-dotenv`
2. **Install** - `python -m venv .venv`, then activate it (`.venv\Scripts\activate` on Windows, `source .venv/bin/activate` elsewhere), then `pip install -r requirements.txt`.
   - After installing, run `playwright install chromium` to download the browser.
3. **Folders** - create:
   - `tests/` - test files
   - `pages/` - page objects (empty for now)
   - `context/` - context files extracted with ATID Studio (keep a `.gitkeep` until the first file arrives)
   - `data/` - test data files (keep a `.gitkeep`)
4. **Configuration** - create `.env.example` with these keys and no real values: `BASE_URL`, `TEST_USERNAME`, `TEST_PASSWORD`. Read them in code through one small config helper (env variables, with `.env` loaded by the dotenv package). Ask the user for the real values and put them only in `.env`.
5. **`.gitignore`** - ignore `.env`, `.venv/`, `__pycache__/`, `.pytest_cache/`, `allure-results/` and `allure-report/`.
6. **Setup module** - create `conftest.py`. The setup module owns the driver / browser lifecycle. Follow the reference code below, but read every URL, device setting and credential from the config helper instead of constants.
7. **Base page** - a small base class for shared page helpers (waits, common checks). Do not create page objects for real screens yet: they are written later from context files with the add-page-object skill.
8. **Smoke test** - one test that opens `BASE_URL` through the setup module and asserts the page title is not empty. It proves the setup works before real tests are written.
9. **Verify** - run `pytest --collect-only`, then `pytest`. Fix errors and run again. If a run needs values the user has not given yet (URL, device, credentials), stop and ask for them; never fake a passing run.

## When you finish
- List the files you created and the commands you ran, with their results.
- Suggest the next step: extract the first screens into `context/` (ATID Studio's Context Studio, or an extraction skill if installed), then write the first real test with the new-test-end-to-end workflow.

## Reference code
The style ATID Studio's Prompt Studio generates for this stack. Keep its structure and lifecycle; replace hard-coded URLs and values with the config helper.

### `conftest.py`

```python
import pytest
from playwright.sync_api import Playwright

BASE_URL = "https://example.com"


@pytest.fixture(scope="class", autouse=True)
def setup_class(playwright: Playwright, request):
    """Class lifecycle: set up before the first test of the class, tear down after the last."""
    browser = playwright.chromium.launch(headless=False)
    context = browser.new_context(viewport={"width": 1920, "height": 1080})
    page = context.new_page()
    page.goto(BASE_URL)
    request.cls.page = page
    yield page
    page.close()
    context.close()
    browser.close()
```
