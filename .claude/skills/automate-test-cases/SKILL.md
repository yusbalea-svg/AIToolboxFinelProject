---
name: 'automate-test-cases'
description: 'Use when the user wants to automate the test cases of a feature from docs/test-cases/: one by one in priority order, run each, track the status, and report product bugs instead of weakening assertions.'
---

# Automate Test Cases

Follow these steps in order. Work on **one feature** per run; if the user did not name it, ask. Stop and ask the user when a step needs a decision.

0. **Project** - Check that the automation project is set up (a build file and a setup module). If not, set it up first (scaffold-automation-project skill) and run its smoke test. Check that `docs/test-cases/<feature>.md` exists and was reviewed.
1. **Status file** - Create or update `docs/test-cases/automation-status.md` with a row for every test case of the feature: `TC ID | Test file | Status | Notes`. Cases marked `Manual` are listed as manual and skipped. All other rows start as `not started`.
2. **Each case, P1 first, then P2, then P3:**
   1. Read the case: steps, test data, expected results.
   2. Use the context files in `context/` for locators, fields, endpoints and messages. Never invent a locator. If a screen has no context file, set the status to `blocked` with the note "missing context: <screen>", and go on to the next case.
   3. Reuse the existing page objects and flows. Create only what is missing (add-page-object skill).
   4. Write the test following the project rules, with the TC ID in the test name, and fill the `Test file` field of the case. Run it.
   5. If it fails, classify the failure. Fix test bugs and run again. If it looks like a product bug, do not weaken or delete the assertion: set the status to `blocked` with the actual versus the expected behavior, and go on.
   6. Update the status row right away.
3. **Whole feature** - Run all the new tests together and give the user a summary: passed, failed, blocked, manual.
4. **Review** - Review the new test code against the project rules (test-reviewer agent, if installed), then run the traceability audit (traceability-auditor agent, if installed) and compare it with the previous one.
5. **Defects** - List the product bugs found (the `blocked` cases) and draft a report for each with the bug-reporter agent. Add the bug titles to the Notes of the matching rows in `automation-status.md`.
