---
name: 'discover-web-screens'
description: 'Crawl a whole web app from a start URL and save EVERY screen it finds (pages, SPA views, modals) as context files, using the local ATID Studio app. Use to map an app''s screens before writing a test plan or page objects. No login support.'
script: 'discover_web_screens.py'
---

# Discover Web Screens

Clicks through a web app from a start URL and saves each new page, SPA view or modal as an ATID Studio context file.

## When to use
- Mapping an app (or a new app version) before planning tests or creating page objects.
- For a single known page, use **Extract Web Screen** instead (faster).
- The crawler does not log in: it only reaches screens that are open without login. For screens behind login, ask the student to extract them with **Live mode** in ATID Studio.

## Command
```
python .claude/skills/discover-web-screens/discover_web_screens.py --url <START_URL> --max-screens 10
```
The crawl runs inside ATID Studio. The script prints progress and returns after about 90 seconds even if the crawl is not done. Then:
```
python .claude/skills/discover-web-screens/discover_web_screens.py --status   # keep waiting, then list the screens
python .claude/skills/discover-web-screens/discover_web_screens.py --stop     # stop early (screens found so far are kept)
```
Options: `--max-screens` (1-25, default 10), `--headed` (show the browser), `--output-dir`, `--format yaml|json`.

**Mode:** keep the default `--mode rules`: it uses no LLM and costs nothing (you are already the LLM). Use `--mode ai` only if the student asks for it; it reads the LLM provider and API key from the project's `.env` (`ATID_LLM_PROVIDER`, `ATID_LLM_API_KEY`). Never put an API key on the command line.

## Where the files go
Run the command from the project root. Files are saved under the project's `context/` folder (the script prints the exact path). If the project keeps one context folder per app version (`context/Ver<N>/`), pass `--output-dir context/Ver<N>`.

## After it runs
The script lists each screen: title, URL and saved file. Read the files you need and tell the student which screens were found. Check the list for gaps (for example screens behind login) and mention them.

## If it fails
The script prints a plain-language `ERROR:` line and exits non-zero. Do not show a stack trace or guess a fix:
- **ATID Studio is not running / not logged in / too old:** tell the student exactly what the message says (usually: open ATID Studio with `run_studio.bat` and log in in the browser). Do not try to start ATID Studio or log in yourself, and do not retry in a loop.
- Any other error: relay the message and ask the student how to continue.
