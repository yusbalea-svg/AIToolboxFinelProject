# No Hard Waits

- Never use `Thread.sleep`, `time.sleep`, `Task.Delay`, `waitForTimeout` or any fixed pause to wait for the application.
- Use the tool's built-in auto-waiting (Playwright) or an explicit wait for a specific condition: element visible, clickable, text present, URL changed, network response received.
- Wait for the condition the test actually needs, not for "the page to load".
- Keep timeouts in one configuration place; do not scatter timeout numbers through tests.
- If a test only passes with a sleep, the wait condition is wrong. Find the real condition and wait for it.
