---
name: 'discover-mobile-screens'
description: 'Crawl the Android app open on a device or emulator by tapping through it (via ADB) and save EVERY screen it finds as context files, using the local ATID Studio app. Use to map a mobile app''s screens before planning tests or screen objects.'
script: 'discover_mobile_screens.py'
---

# Discover Mobile Screens

Taps through the Android app that is open on the device / emulator and saves each new screen as an ATID Studio context file.

## Before you run
Ask the student to start the emulator (or connect the phone), open the app on its **first screen**, and log in first if the screens to map are behind login. The crawler taps real buttons, so it must not run against production data.

## Command
```
python .claude/skills/discover-mobile-screens/discover_mobile_screens.py --max-screens 10
```
The crawl runs inside ATID Studio. The script prints progress and returns after about 90 seconds even if the crawl is not done. Then:
```
python .claude/skills/discover-mobile-screens/discover_mobile_screens.py --status   # keep waiting, then list the screens
python .claude/skills/discover-mobile-screens/discover_mobile_screens.py --stop     # stop early (screens found so far are kept)
```
Options: `--device <id>`, `--max-screens` (1-25, default 10), `--settle <seconds>` (wait after each tap), `--output-dir`, `--format yaml|json`.

**Mode:** keep the default `--mode rules` (no LLM, no cost). Use `--mode ai` only if the student asks for it; it reads `ATID_LLM_PROVIDER` / `ATID_LLM_API_KEY` from the project's `.env`. Never put an API key on the command line.

## Where the files go
Run the command from the project root. Files are saved under the project's `context/` folder (the script prints the exact path). If the project keeps one context folder per app version (`context/Ver<N>/`), pass `--output-dir context/Ver<N>`.

## After it runs
The script lists each screen with its activity and saved file. Read the files you need and tell the student which screens were found and which parts of the app were not reached.

## If it fails
The script prints a plain-language `ERROR:` line and exits non-zero. Do not show a stack trace or guess a fix:
- **ATID Studio is not running / not logged in / too old:** tell the student exactly what the message says (usually: open ATID Studio with `run_studio.bat` and log in in the browser). Do not try to start ATID Studio or log in yourself, and do not retry in a loop.
- Any other error: relay the message and ask the student how to continue.
