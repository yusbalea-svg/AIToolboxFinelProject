---
name: 'extract-mobile-screen'
description: 'Extract the screen that is currently open on an Android device or emulator (via ADB) into a context file (resource ids, accessibility labels, texts, bounds), using the local ATID Studio app. Use when you need real mobile locators for one screen.'
script: 'extract_mobile_screen.py'
---

# Extract Mobile Screen

Saves the screen that is open right now on an Android device / emulator as an ATID Studio context file (resource ids, accessibility labels, texts, bounds).

## Before you run
The student must have the emulator running (or a phone connected with USB debugging) and the app open **on the screen to extract**. If you are not sure it is, ask the student first. List devices with:
```
python .claude/skills/extract-mobile-screen/extract_mobile_screen.py --list-devices
```

## Command
```
python .claude/skills/extract-mobile-screen/extract_mobile_screen.py --name <ScreenName>
```
- `--name` (required): the screen name, used for the file name (e.g. `Login`, `Cart`).
- `--device <id>`: when more than one device is connected.
- `--package`, `--activity`: override the detected app package / activity.
- `--output-dir <folder>`, `--format yaml|json`.

To extract several screens, ask the student to navigate to each one in turn and run the command once per screen, or use the **Discover Mobile Screens** skill.

## Where the files go
Run the command from the project root. Files are saved under the project's `context/` folder (the script prints the exact path). If the project keeps one context folder per app version (`context/Ver<N>/`), pass `--output-dir context/Ver<N>`.

## After it runs
Read the saved file. Prefer `resourceId` and accessibility labels as locators; avoid bounds and index-based XPath.

## If it fails
The script prints a plain-language `ERROR:` line and exits non-zero. Do not show a stack trace or guess a fix:
- **ATID Studio is not running / not logged in / too old:** tell the student exactly what the message says (usually: open ATID Studio with `run_studio.bat` and log in in the browser). Do not try to start ATID Studio or log in yourself, and do not retry in a loop.
- Any other error: relay the message and ask the student how to continue.
