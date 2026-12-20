# Assertion Quality

- Every test has at least one assertion on an observable result. A test that only clicks through a flow is not a test.
- One behavior per test. If the test name needs "and", split it.
- Assert the specific expected value, not just "is not null" / "is displayed" when a value is known.
- Give assertions a message that explains the expectation (`"Error message should appear for a wrong password"`).
- Tests are independent: no test relies on another test's data or order. Each test creates or resets what it needs.
- Do not catch and swallow assertion errors or exceptions to make a test pass.
