---
paths: ['**/docs/specs/**', '**/docs/test-cases/**']
---

# Test Case Document Conventions

These rules apply to every requirement and test-case document in the project. Documents are Markdown and written in English only.

## Where things live
| File | Content |
|---|---|
| `context/SRS.md` (any SRS / PRD file in `context/`) | The source requirements. Never edit them. |
| `docs/specs/requirements.md` | The list of testable requirements, with the open-question marks, and what was left out |
| `docs/specs/clarifications.md` | Open questions about the requirements, and their answers |
| `docs/test-cases/strategy-matrix.md` | The planned scenarios (`S-<AREA>-<NN>`) per requirement, with priority, level and review mark |
| `docs/test-cases/<feature>.md` | The test cases of one feature |
| `docs/test-cases/review-report.md` | The latest review of the test cases |
| `docs/test-cases/automation-status.md` | Automation progress per test case |

## IDs
- Requirements keep the ID they have in the SRS. If the SRS has none, assign `REQ-<AREA>-<NN>` (e.g. `REQ-LOGIN-03`) and record the mapping in `requirements.md`.
- A statement split into parts keeps its SRS ID plus a letter: `FR-TRIP-3a`, `FR-TRIP-3b`. Requirements merged into one list every SRS ID in the ID cell: `DR-6 / NFR-REL-1`. An SRS ID never disappears from `requirements.md`: it is a row, a part of a merged row, or listed under "Not extracted" with the reason.
- Test cases: `TC-<AREA>-<NN>` (e.g. `TC-LOGIN-04`). `<AREA>` is the feature in upper case, `<NN>` is a two-digit running number inside the area.
- IDs are unique and never reused. Do not renumber an approved test case; add a new one or mark the old one `Obsolete`.
- Every data-driven row gets its own test-case ID, so a failing row can be identified.

## Priority
| Priority | Meaning |
|---|---|
| P1 | Core workflow, release blocker |
| P2 | Important behavior |
| P3 | Edge case |

If the SRS has its own priority scale, map it (Must -> P1, Should -> P2, Could -> P3) and say so at the top of `requirements.md`. Otherwise judge by the impact of a failure.

## Test case format
Use exactly this layout, one block per test case:

```
### TC-LOGIN-01 - Login succeeds with valid credentials
- **Requirement:** FR-LOGIN-01
- **Scenario:** S-LOGIN-01
- **Priority:** P1
- **Type:** Happy path | Negative | Boundary | Data-driven | Failure mode | Security | Accessibility
- **Automation:** Automate | Automate (needs: <stub / file access / ...>) | Manual (reason)
- **Test file:** (empty until the case is automated)
- **Preconditions:**
  - <state the test starts from>
- **Test data:**
  - <concrete values, or a reference to the test data file>
- **Steps:**
  1. <one user action>
  2. <one user action>
- **Expected result:**
  1. <one observable outcome, with the exact text from the context files in quotes>
```

A `Requirement` or `Scenario` line may list several IDs, separated by commas. A scenario may become several test cases (the matrix and the case counts need not match); the cases of one scenario repeat its ID. Where a field has nothing to say, write `None`; `Test file` stays empty until the case is automated.

## Feature file layout
`docs/test-cases/<feature>.md` has, in this order:
1. A header: the feature, the scenarios and requirements covered, the number of cases per priority.
2. **Shared preconditions** and **Test data definitions**: setup that every (or most) cases need, and every placeholder such as `<valid trip>` defined once with concrete values. A case then writes `Shared preconditions` plus only what is extra.
3. **Skipped scenarios**: each scenario that did not become a case, with the reason (`[PENDING: ...]`, `change: ...`).
4. The test cases.
5. **Open items**: every `[TO CONFIRM]` with its question number in `clarifications.md`.
6. A traceability table: requirement -> scenario -> test-case IDs, and the requirements of the feature without a case.

## Writing rules
- One behavior per test case. Test cases are independent: none relies on another having run first.
- One action per step, where an action is one user intention: filling several fields of one form with listed values is one step (`Fill in the form: Trip Name = "Paris", Destination = "France"`), and each click or submit is its own step. Steps name the screen and the control by its visible label or role as the context files show it (`the "Cancel" button`, `the Trip Name field`). Where the context shows only a locator, name the control by its role and purpose. Never write the locator itself.
- Expected results are observable and exact: a message, a value, a page, a state. Never "works correctly" or "behaves as expected".
- Never invent screens, fields, buttons, messages or endpoints. If the context files do not show it, write `[TO CONFIRM]` and add a question to `clarifications.md`.
- Quote UI texts and messages with their original characters (dashes, quotes, accents). Do not "clean" them.
- No code, locators or selectors in test-case documents. An API endpoint may be named in a precondition or an expected result when the case verifies stored data or prepares state (`GET /api/trips returns 4 trips`).
- No real credentials. Use placeholders such as `<valid user>` that point to the test data rules.
- Every requirement has at least one test case. Every P1 requirement that takes input or can fail has at least one `Negative` case in the feature (a `Boundary` case does not count); a pure display requirement needs none.
- When the SRS gives no limit for a field, use a representative value, mark it `[TO CONFIRM]` and ask; never present a made-up limit as a requirement.

## Automation status values
`not started`, `passed`, `failed`, `blocked`. A blocked case always has a note: a missing context file, or the product bug it hit.
