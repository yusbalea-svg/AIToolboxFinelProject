# Locator Strategy

Choose the first option that uniquely identifies the element:
1. Accessibility role + accessible name (e.g. `getByRole('button', { name: 'Save' })`), label text, or a dedicated test id (`data-testid`, `id`, Android `resource-id`, iOS `accessibilityIdentifier`).
2. A short, stable CSS selector based on meaningful attributes.
3. XPath - only when nothing above works, and never an absolute XPath.

Never use:
- Index-based selectors (`(//div)[3]`, `nth-child(5)`, `elements[2]`).
- Auto-generated or hashed class names (`css-1x2y3z`, `sc-bdVaJa`).
- Text that changes with data or language when a stable attribute exists.

Take locators from the context files in `context/` when one exists for the screen. If an element has no stable attribute, say so and suggest adding a test id instead of writing a fragile selector.
