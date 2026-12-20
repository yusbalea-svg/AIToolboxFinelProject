---
paths: ['**/pages/**', '**/tests/**']
---

# Page Object Model - Standard (2 layers)

## Layers
1. `pages/` - one class per screen. Holds the screen's locators (private) and public methods for the actions a user performs on it (`login(user, password)`, `search_for(term)`).
2. `tests/` - test classes. They create page objects, call their methods, then assert.

## Rules
- Locators live only in `pages/`. A test file never contains a locator, selector or XPath.
- Page methods perform actions and return data or the next page object. They do not assert.
- Tests assert. Every test ends with at least one assertion on a visible result.
- One page class per screen: `pages/<screen>_page.py` with class `<Screen>Page`.
- Shared behavior (driver setup, common waits) goes into a base page or the setup module, not copied between pages.
- Page objects get their setup once per test class (`@pytest.fixture(scope="class", autouse=True)`).
