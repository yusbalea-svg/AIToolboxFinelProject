---
name: 'review-test-cases'
description: 'Review test-case documents against the strategy matrix, the requirements and the project conventions: coverage, clarity, repeatability, missing steps and invented UI. Optionally fixes the mechanical findings, in at most two rounds.'
---

# Review Test Cases

Use this skill when the user asks to review, audit or improve test cases, or after write-test-cases finished.

## Scope
Review the test-case files the user names (all files in `docs/test-cases/` if none are named). "Every requirement has a case" means the requirements covered by those files' feature (the `Requirements` in their header); requirements of features with no file yet are not findings. Compare against `requirements.md`, the matrix and the context files; read the SRS itself only to settle a doubt about what a requirement says.

## What to check
1. **Coverage**: every scenario of the feature in `docs/test-cases/strategy-matrix.md` (except pending or `change:` rows) has a case that names its scenario ID; every requirement has at least one case; every P1 requirement that takes input or can fail has a `Negative` case (display-only requirements are exempt).
2. **Clarity**: one action per step; expected results are observable and exact (no "works correctly"); the screen and control of each step are named.
3. **Repeatability**: preconditions and test data are defined; the case does not depend on another case, on the clock, on random data or on leftovers from an earlier run.
4. **Missing steps**: gaps between steps (a login, a navigation or a setup that the case silently assumes).
5. **Invented UI**: every screen, field, button, message and endpoint exists in the context files in `context/`.
6. **Format and IDs**: the conventions' layout, `TC-<AREA>-<NN>` IDs that are unique and not reused, requirement and priority filled, `Automation` filled.
7. **Duplicates and leftovers**: overlapping cases, `[TO CONFIRM]` marks that are still open, and `[TO CONFIRM]` marks without a question number (add the question to `clarifications.md`: that is a mechanical fix).

## Severity
- **high**: a case that cannot be run or would test the wrong thing, a P1 requirement with no case, an invented screen element or message.
- **medium**: a P1 gap (missing negative case, partial coverage), a missing step, an unclear or unobservable expected result.
- **low**: format, wording, layout, a stale count, an open `[TO CONFIRM]` whose question is already asked.

## Steps
1. Review all the test-case files against the checks above.
2. Write `docs/test-cases/review-report.md`: a table `Case | Check | Finding | Severity | Suggested fix | Status` (Status is `open`, or `fixed in round N` after step 4), the coverage numbers, how many cases were reviewed and found fine, and a one-line verdict. Every round is a full review of the files, and the report keeps one line per round (`Round 1: 11 findings; round 2: 5 open`).
3. If the user asked only for a review, stop here and do not edit any test-case file.
4. If the user asked you to fix the findings, fix only what is mechanical or fully determined by the SRS and the context: format, IDs, missing steps visible in the context, duplicates, empty fields. Never change what a requirement means, and never change an expected result unless the SRS or the context states it. Fix, then review again (a full review, as in step 1), and update the report. Do at most **two** fix rounds. Also fix stale counts or statements in the documents of the test-case process itself (`clarifications.md` counts, the matrix header), and layout that differs from the conventions in files written earlier.
5. **Stop.** Show the final report. List what is still open and needs the user's decision.

## Rules
- Do not invent issues. If a case is fine, say so.
- English only.
