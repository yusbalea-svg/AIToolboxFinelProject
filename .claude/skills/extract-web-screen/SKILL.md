---
name: 'extract-web-screen'
description: 'Extract ONE web page by URL into a context file (accessibility tree: roles, names, test ids) using the local ATID Studio app. Use when you need the real locators of a page and no context file exists for it yet. Pages that need login cannot be extracted this way.'
script: 'extract_web_screen.py'
---

# Extract Web Screen

Saves one web page as an ATID Studio context file (roles, accessible names, ids, test ids), so locators come from the real page instead of guesses.

## When to use
- You need locators / fields of a page and `context/**/web/` has no file for it (or it is outdated).
- For many pages of one app, use the **Discover Web Screens** skill instead.

## Login-protected pages
This skill opens the URL **without logging in**. If the page needs login (or the extracted screen turns out to be the login page / an "unauthorized" page), stop and ask the student:
> "This screen needs a login. Please extract it with **Live mode** in ATID Studio (Context Studio > Web > Live): log in in the live browser, go to the screen, and save it into this project's `context/web/` folder."

## Command
```
python .claude/skills/extract-web-screen/extract_web_screen.py --url <URL> --name <ScreenName>
```
- `--name`: file name for the screen (e.g. `Login`, `Checkout`). Omit it to use the page title.
- `--selector "<css>"`: extract only part of the page (default `body`).
- `--wait <seconds>`: extra wait after load, for slow pages.
- `--output-dir <folder>`, `--format yaml|json`.

## Where the files go
Run the command from the project root. Files are saved under the project's `context/` folder (the script prints the exact path). If the project keeps one context folder per app version (`context/Ver<N>/`), pass `--output-dir context/Ver<N>`.

## After it runs
Read the saved file and take roles, names and test ids from it. Its `rootSelector` / `extractionScope` tell whether it is a full page or a modal.

## If it fails
The script prints a plain-language `ERROR:` line and exits non-zero. Do not show a stack trace or guess a fix:
- **ATID Studio is not running / not logged in / too old:** tell the student exactly what the message says (usually: open ATID Studio with `run_studio.bat` and log in in the browser). Do not try to start ATID Studio or log in yourself, and do not retry in a loop.
- Any other error: relay the message and ask the student how to continue.
