---
name: 'analyze-srs'
description: 'Read an SRS / PRD, extract the testable requirements as a clean list with IDs, and write every ambiguity, gap or contradiction as a question for the product team. Stops for the user''s answers.'
---

# Analyze SRS and Find Gaps

Use this skill when the user asks to analyze, review or break down an SRS / PRD, to extract requirements, or to find gaps before testing starts.

## Before you start
Read the project's test-case document conventions rule. It defines the ID forms, the priority scale and the file layout used below.

## Steps
1. **Find the source.** Look for the SRS / PRD in `context/` (for example `context/SRS.md`). If there are several, ask which one. If there is none, ask the user for it. Never write requirements from your own assumptions.
2. **Read all of it.** If context files of the screens already exist in `context/`, use them only to spot contradictions with the SRS; do not require them.
3. **Extract the testable requirements.**
   - Split a statement only when its parts can fail independently and need different test cases. Otherwise keep it as one requirement. Do not split just to make rows shorter.
   - Keep the SRS IDs and follow the conventions for split parts (`FR-TRIP-3a`) and merged rows (`DR-6 / NFR-REL-1`). If the SRS has no IDs, assign `REQ-<AREA>-<NN>`.
   - **Remove duplicates.** When two or more statements (in different sections, or in a summary and a detailed section) require the same behavior with the same values, write one row and list every SRS ID in the ID cell (`DR-6 / NFR-REL-1`), then list the merge under "Merged requirements" with the reason. Merge only when one test case would verify all of them. If the statements differ in a value, a limit or a condition, do not merge: that is a Contradiction (see step 4). If you cannot tell whether two statements mean the same, keep both rows and raise one question. Never drop an SRS ID, and never merge across different areas or roles.
   - Give each requirement: area, type (functional / non-functional / business rule / constraint), priority P1-P3 (map the SRS scale if it has one), the SRS section, a `Risk` flag when it is a risk area, and a status.
   - Status values: `Draft` (clear enough to plan tests), `[TO CONFIRM] Q-nn` (depends on an open question), `Not testable` (no observable result can be defined; also raise a question). The `Notes` column holds decisions and known defects (see "When the user answers").
   - Statements that are not requirements to test now (roadmap / planned items, "known risk", "by design", "known limitation", defects the SRS already lists) do not become rows. List them under "Not extracted" with the reason. If a listed defect forces a decision (which behavior is the expected one), raise it as a question.
4. **Look for problems** and classify each one:
   - **Ambiguity**: vague words ("fast", "user-friendly", "appropriate", "etc."), missing numbers or limits.
   - **Gap**: no error handling, no roles or permissions, no field limits, no behavior for empty or failed states.
   - **Contradiction**: two statements that cannot both be true.
   - **Untestable**: no observable result can be defined.
   - **Risk**: security, privacy, data loss, money, safety. A problem has one main type; if it is also a risk, set the `Risk` flag on the affected requirements. These get deeper test coverage later.

   Group by root cause: one question per root problem, listing every requirement ID it affects. When the SRS and another document (README, user manual) or the SRS and the code disagree, that is a Contradiction.
5. **Write `docs/specs/requirements.md`**: a table with `ID | Area | Requirement | Type | Priority | Risk | SRS section | Status | Notes`, then a "Merged requirements" list and a "Not extracted" list. Keep the SRS wording for UI texts, messages and numbers, with the original characters.
6. **Write `docs/specs/clarifications.md`**, ordered by importance, blocking first. Use this layout, one block per question:

   ```
   ## Q-01 - <short title>
   - **Requirements:** <IDs>
   - **Type:** Ambiguity | Gap | Contradiction | Untestable | Risk
   - **Importance:** Blocking | Important | Minor
   - **Question:** <one clear question>
   - **Why it matters for testing:** <the tests that depend on it>
   - **Suggested default:** <the assumption you propose; it is NOT applied until the user answers>
   - **Answer:**
   - **Status:** open
   ```

   `Blocking` means test cases for those requirements cannot be written without the answer. `Minor` means a reasonable default exists and the user may simply accept it. Keep the list short: merge minor and similar questions, and do not ask what the SRS already answers. A typical SRS needs well under 30 questions; if you have more, say why.
7. **Stop.** Put the counts (requirements, questions by type and by importance, and any screen-context files you did not have) at the top of `clarifications.md` and in your reply. Ask the user to answer, blocking questions first. Do not continue to test planning.

## When the user answers
The user's answers decide what the tests expect. The SRS file is never edited, so the decisions live in `clarifications.md` and `requirements.md`.
1. In `clarifications.md`, write the decision itself in `Answer:` (restate it; if the user accepted the suggested default, copy the default's text) and set `Status: resolved`. Update the counts at the top (resolved / open).
2. In `requirements.md`, update every requirement the question lists, and search for other requirements the answer affects (the same behavior in another screen or endpoint).
   - If the decision changes the expected behavior, rewrite the requirement text to the decided behavior and put `Decided in Q-nn` in the `Notes` column.
   - If the decision says the current application is wrong (the SRS or the user's expected behavior differs from what the application does), also put `Known defect` and the SRS defect ID, if there is one, in `Notes`. Tests assert the decided behavior, and a failing test is then a product bug.
   - Set the status to `Draft`. Keep `[TO CONFIRM] Q-nn` only for requirements whose question is still open or whose exact text (a message, a label) is still unknown; the text then comes from the screen context files later. If the answer leaves nothing observable, set `Not testable`.
3. Update the status legend in `requirements.md` if it still describes states that no longer exist.
4. Reply with the questions that are still open (or say that none are), and the requirements whose expected behavior changed.
Do not rewrite the files from scratch and do not reformat them; only apply the answers.

## Rules
- A suggested default is a proposal, not an answer. Never answer a clarification question yourself, and never mark one resolved without an answer from the user. "Accept all defaults" from the user counts as an answer for every question it covers.
- Never invent a requirement. If the SRS is silent, that is a gap, not a requirement.
- English only; follow the test-case document conventions rule.
