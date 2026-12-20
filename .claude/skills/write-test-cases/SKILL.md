---
name: 'write-test-cases'
description: 'Write detailed, automation-ready test cases (ID, priority, preconditions, steps, expected results) for one feature, from the approved strategy matrix and the extracted screen context.'
---

# Write Test Cases

Use this skill when the user asks to write test cases for a feature, after the strategy matrix is approved.

## Before you start
- Read the project's test-case document conventions rule. The format there is mandatory.
- Read `docs/test-cases/strategy-matrix.md`, `docs/specs/requirements.md` and the context files of the screens / API in the feature. If the matrix is missing, run the plan-test-strategy skill first.
- Work on **one feature per run**. Ask which one if it was not given.

## Steps
1. For every scenario of the feature in the matrix (rows reviewed `ok` or `proposed`; skip `change:` rows and `[PENDING: ...]` rows whose context is still missing), write the test case or cases in `docs/test-cases/<feature>.md` in the mandatory format, and fill `Scenario` with the scenario ID. A scenario with a data set becomes one test case per data row, and any scenario whose steps hold several independent behaviors is split so each case has one behavior (the cases repeat the scenario ID).
2. Take screen names, field names, button labels, messages and endpoints from the context files, and quote visible text exactly. If the context does not show something, write `[TO CONFIRM]`, list it under "Open items" at the end of the file, and add a question to `docs/specs/clarifications.md` (next `Q-nn`, `Status: open`, update the counts there). Never invent it.
3. Use concrete test data: valid values, boundary values from the requirements' limits (when there is no limit, see the conventions), and placeholders (`<valid user>`) for credentials. Define every placeholder once in the file's "Test data definitions".
4. Keep each case atomic and independent, with its own preconditions. In a data-driven scenario every data row is its own test case with its own ID.
5. Mark each case `Automate` (add `needs: stub` or similar when the scenario says so) or `Manual (reason)`. A scenario at level `Manual` becomes a `Manual` case.
6. Lay the file out as the conventions' "Feature file layout" says: header, shared preconditions and test data definitions, skipped scenarios, the cases, open items and the traceability table.
7. **Stop.** Summarize what you wrote and ask the user to read it before the next feature or before review.

## Rules
- IDs follow the conventions (`TC-<AREA>-<NN>`), are unique across all feature files, and are never reused.
- No code, locators or credentials in the document.
- English only.
