# Test Data and Secrets

- Never hard-code passwords, API keys, tokens or database credentials in code, tests or these instruction files. Read them from environment variables or a `.env` file that is listed in `.gitignore`.
- Never hard-code the base URL or environment names. Read them from configuration so the same tests run on every environment.
- Data-driven tests read their rows from files in `data/` (CSV / JSON / Excel), not from arrays inside the test.
- Use clearly fake data for personal details (names, emails, phone numbers). Never use real customer data.
- Do not print secrets to the console or to reports.
