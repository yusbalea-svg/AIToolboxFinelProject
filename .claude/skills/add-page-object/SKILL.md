---
name: 'add-page-object'
description: 'Create a page object (and a flow, in a layered POM project) for a screen, from a context file extracted with ATID Studio.'
---

# Add Page Object

Use this skill when the user asks to add a page object, a page class or a flow for a screen.

## Steps
1. Find the context file for the screen in `context/` (YAML / JSON / Markdown extracted by ATID Studio). If there is none, extract it with an extraction skill if one is installed (extract-web-screen, extract-mobile-screen); otherwise ask the user to extract the screen in ATID Studio's Context Studio first. Do not invent locators.
2. Check which POM style the project uses: `flows/` and `utils/` folders mean layered; otherwise standard.
3. Read one existing page object and copy its style (base class, naming, language idioms). If there is none yet, follow the base page and the naming in the conventions; if there is no setup module either, set the project up first (scaffold-automation-project skill).
4. Create `<ScreenName>Page` in `pages/`:
   - Standard POM: private locators + public action methods.
   - Layered POM: locators only.
5. Layered POM only: add or extend `<Feature>Flows` in `flows/` with the business actions, using `utils/` UI actions.
6. Pick locators following the project's locator strategy (role / label / test id first, no index-based selectors).
7. Show the user the new files and list any elements that had no stable locator.
