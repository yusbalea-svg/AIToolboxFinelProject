# Bug severity: local model vs cloud model

- **Generated:** 2026-12-20 15:01 by `tools/local-llm/classify_bug_severity.py`
- **Local model:** `gemma3:1b` through Ollama (`http://127.0.0.1:11434`), temperature 0
- **Cloud model:** `claude-opus-5-5` through `claude -p` (no tools, no MCP, no project settings, system prompt replaced; the CLI does not expose temperature)
- **Input:** both models got the same system prompt and the same user prompt (below) with the bug text only. The report's own "Severity suggestion" section was removed before sending.
- **Time:** wall-clock time of each call. The local model was loaded once before the first bug, so its times exclude model loading. Cloud times include starting the `claude` CLI and the network round trip.

## Summary

| Bug | Suggested (report) | gemma3:1b | Time (s) | Cloud | Time (s) |
|---|---|---|---|---|---|
| BUG-ADDITEM-past-date-accepted | Major / Medium | major | 9.6 | major | 5.9 |
| BUG-SEARCH-matches-custom-data-keys | Minor / Medium | major | 14.2 | major | 5.5 |
| BUG-SEED-case-insensitive-duplicate | Minor / Low | major | 12.0 | minor | 6.1 |

- Matches the suggested severity: **gemma3:1b 1/3**, **cloud 2/3** (compared on the first level word of the suggestion, e.g. "Major / Medium" -> major).
- Local and cloud agree with each other: **2/3**.
- Total time: gemma3:1b 35.8 s, cloud 17.5 s.

## Answers per bug

### BUG-ADDITEM-past-date-accepted

- **Suggested in the report:** Major / Medium
- **gemma3:1b:** major (9.6 s) - The application now accepts a past Expiration Date, triggering a critical validation failure. The API is returning the data, but the UI doesn't properly handle it, leading to a broken user experience and potential data integrity issues.  The existing validation logic is insufficient to prevent the issue.
- **Cloud:** major (5.9 s) - A decided business rule (Q-02: past dates must be rejected by the form and the API) is not enforced, so items with a past Expiration Date are saved, but there is no crash, security issue or blocked core flow, and the product remains usable.

### BUG-SEARCH-matches-custom-data-keys

- **Suggested in the report:** Minor / Medium
- **gemma3:1b:** major (14.2 s) - The bug results in a critical issue where the search functionality returns empty results when a keyword is present in a field's key, despite the keyword matching the title, notes, and custom data values. This breaks the intended functionality of the search feature and potentially impacts user experience.  The code is not correctly handling the data returned by the API, leading to unexpected results and a potential security vulnerability.
- **Cloud:** major (5.5 s) - Keyword search breaks the decided business rule FR-04b/Q-09 by matching custom_data keys and JSON punctuation, so common key fragments return many wrong items, but search still returns the correct matches and there is no crash, data loss or security impact.

### BUG-SEED-case-insensitive-duplicate

- **Suggested in the report:** Minor / Low
- **gemma3:1b:** major (12.0 s) - The application now consistently returns a category with the wrong name, breaking the expected behavior of the category seeding process. This impacts the user experience and potentially introduces data inconsistencies. The root cause is a flawed backend seed logic that incorrectly uses a case-sensitive dictionary lookup, leading to duplicate category entries.  The issue is not a minor cosmetic problem, but a fundamental flaw in the application's data handling and seeding process.
- **Cloud:** minor (6.1 s) - Seeding creates a duplicate category that violates case-insensitive name uniqueness, but only after a direct database edit the app itself prevents, making it a rare edge case with no crash or loss of existing data.

## Prompt sent to both models

System prompt:

```text
You are a QA lead who triages software bug reports.
```

User prompt (`{bug_text}` is the bug report without its severity suggestion section):

```text
Classify the severity of the bug report below as exactly one of: critical, major, minor.

- critical: crash, data loss or corruption, security hole, or a core flow is blocked with no workaround.
- major: an important function or a decided business rule does not work, but the product is still usable.
- minor: a small or cosmetic problem, a rare edge case, or a problem with an easy workaround.

Answer with a single JSON object and nothing else:
{"severity": "<critical|major|minor>", "reason": "<one sentence>"}

Bug report:
<<<
{bug_text}
>>>
```
