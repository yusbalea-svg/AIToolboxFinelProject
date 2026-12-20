---
name: 'spec-to-test-cases'
description: 'Use when the user wants to go from an SRS / PRD to reviewed test-case documents: requirements, clarifications, strategy matrix, test cases and a review.'
---

# SRS to Test Cases

Follow these steps in order. The marked steps are approval gates: stop, show the result and wait for the user before going on.

0. **Inputs** - Check that the SRS is in `context/` and that the project has the test-case document conventions rule. If the SRS is missing, ask for it.
1. **Requirements** - Analyze the SRS (analyze-srs skill): `docs/specs/requirements.md` and `docs/specs/clarifications.md`. **Gate:** the user answers the questions; update both files.
2. **Context** - Check that `context/` has the screens, API spec and DB schema of the areas in scope. If something is missing, extract it with an extraction skill if one is installed (discover-web-screens, extract-web-screen, extract-api-spec, extract-database-schema, discover-mobile-screens); otherwise ask the user to extract it with ATID Studio's Context Studio.
3. **Strategy** - Plan the scenario matrix (plan-test-strategy skill). **Gate:** the user approves `docs/test-cases/strategy-matrix.md`.
4. **Test cases** - Write the cases one feature at a time (write-test-cases skill). **Gate:** the user reads each feature file.
5. **Review** - Review the cases (review-test-cases skill) and fix the mechanical findings, at most two rounds. **Gate:** show `docs/test-cases/review-report.md`.
6. **Coverage** - List requirement -> test-case IDs and any requirement without a case (traceability-auditor agent, if installed).
7. **Next** - Tell the user the test cases are ready for automation: set up the project (a Starter Kit) if it does not exist, then use the automate-test-cases workflow, one feature at a time.
