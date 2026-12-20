---
name: 'new-test-end-to-end'
description: 'Use when the user asks for a new automated test: the full path from scenario to a passing test (project setup if needed, context, page object, flow, test, run, fix).'
---

# New Test - End to End

Follow these steps in order. Stop and ask the user when a step needs their input.

0. **Project setup** - If the project has no build file or setup module yet, set it up first (scaffold-automation-project skill) and make sure its smoke test runs.
1. **Scenario** - Ask for the scenario, the expected result and the test data, if not given.
2. **Context** - Check `context/` for context files of every screen (and API / DB) the scenario touches. If one is missing, extract it with an extraction skill if one is installed (extract-web-screen, extract-mobile-screen, extract-api-spec, extract-database-schema); otherwise ask the user to extract it with ATID Studio's Context Studio.
3. **Page objects** - Create or update the page objects for those screens (add-page-object skill).
4. **Flows** - Layered POM only: create or update the flow methods the test needs.
5. **Test** - Write the test following the project rules (POM layers, locators, waits, test data, assertions).
6. **Run** - Run the new test.
7. **Fix** - If it fails, classify the failure. Fix test bugs and run again. For a product bug, stop and draft a bug report.
8. **Summary** - List the files created or changed and the final test result.
