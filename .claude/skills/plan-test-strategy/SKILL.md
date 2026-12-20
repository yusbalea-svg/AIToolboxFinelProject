---
name: 'plan-test-strategy'
description: 'Plan which kinds of scenarios each requirement needs (happy path, negative, boundary, data-driven, system failure modes) and save a scenario matrix for the user to approve before test cases are written.'
---

# Plan Test Strategy Matrix

Use this skill when the user asks for a test strategy, a scenario matrix, or "what should we test", after the requirements are approved.

## Before you start
- Read the project's test-case document conventions rule, then `docs/specs/requirements.md` and `docs/specs/clarifications.md`. If `requirements.md` does not exist, run the analyze-srs skill first.
- **Scope:** the user's words decide it (a feature, a layer, a list of areas). Map those words to requirement IDs yourself, and write the mapping in the matrix header ("trip management = FR-TRIP-*, FR-UI-LIST-*, ..."). Plan one feature slice per run, and when the slice is large, one layer at a time (the API first, then the UI). Include a cross-cutting requirement (error handling, shared UI behavior, data rules) in the `Requirements` cell of every scenario that exercises it; it does not need its own scenarios. If the request is too vague to map, list the areas of `requirements.md` with their requirement counts and ask.
- **Open questions:** tell the user which open clarifications touch the scope, or say that none do. Requirements decided in a clarification, or marked as a known defect (in the `Notes` column, or in the requirement text if there is no such column), are planned with the decided behavior.

## Context files
Each layer needs its own context in `context/`:
| Layer | Needs | Extraction skill |
|---|---|---|
| UI scenarios | the screens of the scope | discover-web-screens, extract-web-screen, discover-mobile-screens, extract-mobile-screen |
| API scenarios | the API spec | extract-api-spec |
| DB scenarios | the DB schema | extract-database-schema |

- If **no** layer in the scope has context, stop and tell the user what to extract.
- If some layers or screens are missing, keep going: plan from the requirements, and mark a scenario `[PENDING: <context file needed>]` when its test case cannot be written without the missing file. Texts that the requirements quote count as known; the controls and layout of a screen with no context file do not. List them in a "Pending context" section with the extraction skill to use. Test cases for pending scenarios are written only after that context exists. Ask the user to run the extraction (or run it yourself when the skill is installed and ATID Studio is running).

## Steps
1. For every requirement in scope, think through the scenario types that apply (these seven are the only `Type` values):
   - **Happy path**: the main flow works.
   - **Negative**: invalid input, missing input, wrong role, forbidden action.
   - **Boundary and edge**: limits from the requirements and the screen fields (min-1, min, max, max+1; empty; very long; special characters; double click; refresh).
   - **Data-driven**: the same behavior with several data sets.
   - **Failure mode**: server error, timeout, lost network, expired session, empty result. On a real application these need a stub or request interception; write `needs: stub` in the scenario. Plan a failure mode only where the requirements define the expected behavior; where they are silent, raise a question instead of inventing one.
   - **Security** and **Accessibility**, when the requirement involves them.
   Use a technique per requirement group: equivalence partitioning + boundaries, decision table, state transitions, pairwise, error guessing. Several techniques may be combined.
2. Write **one row per scenario**, not per input value. A scenario is one behavior. Variations of one behavior (a list of boundary values, a table of invalid inputs) are one scenario with the data set named in it, and the test-case step turns it into data rows. Aim for a handful of scenarios per requirement group (a group is the requirements that share one behavior); if one group needs more than about eight, check that you are not listing input values. A whole area may have more rows than that.
3. Give each scenario a priority (P1-P3; it may differ from the requirement's priority when a risk justifies it) and **one level**: `UI`, `API`, `DB` or `Manual`. The level is the layer where the check is made, not where the data is prepared (a UI scenario with data created through the API is `UI`). A scenario that needs direct access to the environment (a data file, the clock, a network fault) takes the level of the layer where the result is seen, with `needs: <what>` in the scenario text. If the same behavior must be proven in two layers, write two scenarios. Prefer the lowest level that proves the behavior, and give a reason for every `Manual`. `Manual` scenarios become test cases marked `Manual (reason)`; all others become `Automate`.
4. Write `docs/test-cases/strategy-matrix.md`:
   - **Header**: the scope mapping, the assumptions, and the decided answers that change an expected result (not every answer).
   - **Scenario tables**, per area, in this narrow layout:
     `ID | Requirements | Type | Scenario | Technique | Priority | Level | Review`
     `ID` is `S-<AREA>-<NN>`. Every requirement ID of the scope (merged and split IDs included) appears in at least one row. `Review` starts as `proposed`; the user marks only the rows to change (`change: <note>`), and when the user approves the matrix, every row still `proposed` counts as accepted.
   - **Pending context**, **Coverage summary** (scenarios per type, per priority and per level, and the "no negative" notes) and **Out of scope**.
5. **Stop.** In your reply give the file path, the coverage summary, the pending context and the three decisions that matter most for the user to check. Do not paste the whole matrix. Do not write test cases until the user approves it (rows marked `change` are revised first).

## Rules
- Every P1 requirement that takes input or can fail has at least one `Negative` scenario row. A pure display or presence requirement needs none; say "no negative: <reason>" under the coverage summary.
- If planning exposes a new gap or contradiction (including two decided answers that conflict), do not pick a side: add it to `docs/specs/clarifications.md` with the next `Q-nn`, `Status: open`, update the counts there, plan the scenario with `[TO CONFIRM]`, and tell the user.
- Where the requirements and the context files quote a text differently, use the requirements' characters and raise a question if the wording itself differs.
- A requirement's own text may be quoted in a scenario; do not invent texts the requirements do not contain.
- English only; follow the test-case document conventions rule.
