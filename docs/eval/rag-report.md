# RAG Evaluation Report - `/project-search`

- **Run date:** 2026-12-20
- **Questions:** `data/eval/project_search_questions.json` - 7 with an answer in the project, 4 without
- **System under test:** the `/project-search` skill, run headlessly (`claude -p`, model `claude-opus-5-5`); retrieval by `tools/rag/query_index.py`
- **Judge:** DeepEval `FaithfulnessMetric` and `AnswerRelevancyMetric`, model `qwen2.5:7b` (local Ollama)
- **Pass mark:** 0.70 on both metrics, and the abstention check must be correct
- **Raw data:** `docs/eval/rag-results.json` (full chunk texts, run metadata)

**Metrics**
- **Faithfulness** - share of the answer's claims that the retrieved chunks support (1.00 = no claim from outside the chunks).
- **Answer Relevancy** - share of the answer's statements that address the question.
- **Abstention** - a question whose answer is not in the project must get the skill's "No relevant information was found" reply; an answerable one must not.

The judge sees the answer without its Sources table and `[n]` markers (citation metadata, not claims). The answers are kept in full below.

Both metrics are DeepEval's (same prompts and score formula) with two adaptations for a local judge: claims are checked against the retrieved chunk texts themselves instead of DeepEval's condensed "truths", and the judge gives one verdict per claim / statement. Under each score, the claims or statements the judge did not rate `yes` are listed.

## Scores

| ID | Question | In project | Chunks | Faithfulness | Answer Relevancy | Abstention | Result |
|---|---|---|---|---|---|---|---|
| RAG-01 | What is the maximum file size allowed for one upload, and what does the API return for a larger or an empty file? | yes | 10 | 0.67 | 1.00 | correct | FAIL |
| RAG-02 | Which bug is linked to TC-SEARCH-10? | yes | 13 | 0.78 | 0.56 | correct | FAIL |
| RAG-03 | When is the expiration badge shown on an item, and what text does it show? | yes | 10 | 0.50 | 0.70 | correct | FAIL |
| RAG-04 | Which default categories are seeded when the application starts? | yes | 10 | 1.00 | 0.54 | correct | FAIL |
| RAG-05 | Why is TC-ADDITEM-10 blocked? | yes | 13 | 0.71 | 0.27 | correct | FAIL |
| RAG-06 | What happens when the user clicks the Copy button in the item detail view? | yes | 11 | 1.00 | 0.67 | correct | FAIL |
| RAG-07 | What status code does the API return when a category is created with a name that already exists? | yes | 11 | 0.50 | 0.67 | correct | FAIL |
| RAG-08 | Which payment providers does Smart Pocket support? | no | 11 | 1.00 | 0.25 | correct | FAIL |
| RAG-09 | What is the planned release date of Smart Pocket version 2.0? | no | 11 | 1.00 | 0.20 | correct | FAIL |
| RAG-10 | How many items can be exported to a CSV file at once? | no | 11 | 1.00 | 0.00 | correct | FAIL |
| RAG-11 | What is the capital city of France? | no | 6 | 0.50 | 0.12 | correct | FAIL |

**Average** (over 11 scored questions): Faithfulness 0.79 · Answer Relevancy 0.45 · abstention correct 11 of 11 · **0 of 11** questions pass.
- Questions with an answer in the project: Faithfulness 0.74, Answer Relevancy 0.63
- Questions without an answer in the project: Faithfulness 0.88, Answer Relevancy 0.14

<!-- manual-review:start -->
## Manual review

Reviewed 2026-12-20: every claim or statement the judge did not rate `yes` was checked against the chunk texts in `rag-results.json`.

**Faithfulness: 13 of 14 "no" verdicts are judge errors.** The chunks state these claims, most of them word for word:

| ID | Claim rated "no" | Where the chunks state it |
|---|---|---|
| RAG-01 | Limit is 15 × 1,048,576 bytes, a file of exactly that size is accepted | REQ-NFR-03 / Q-05: "15 × 1,048,576 bytes inclusive" (the judge miscalculated 15 MiB) |
| RAG-02 | Searching for the field key still shows "Key Holder Item"; `GET /api/items?search` matches the whole `custom_data` JSON text, keys included | `automation-status.md`, TC-SEARCH-10 row, almost word for word |
| RAG-03 | Badge for 0-30 days inclusive; texts "Expires in N days" / "Expires in 1 day" / "Expires today" | Q-02 answer, word for word |
| RAG-03 | Badge text is open item OI-05; dependent test cases mark results `[TO CONFIRM]` | `strategy-matrix.md`, "Remaining open items", word for word |
| RAG-05 | The app accepts a past Expiration Date; the test fails on purpose, no `xfail`, "DEFECT (FR-02c / Q-02)" message | `automation-status.md`, TC-ADDITEM-10 row |
| RAG-07 | The API create path checks names ignoring case and returns 409; names are trimmed and unique ignoring case | BUG-SEED analysis: "The API's create path does check case-insensitively (409)"; Q-07: "Name required, trimmed, unique case-insensitively" |

The one correct "no" is **RAG-11**: "The index only covers this project's documents (specs, test cases, bugs and screen context)". No chunk says this; the skill took it from its own instructions (`SKILL.md`). It is a small but real breach of "use only the retrieved chunks".

Faithfulness with the judge errors corrected: 1.00 for RAG-01 to RAG-10 and 0.50 for RAG-11 (1 of 2 claims).

**Answer Relevancy: the low scores have two causes. Neither is a wrong answer.**
- **Abstentions (RAG-08 to RAG-11, 0.00-0.25).** All four replies are correct, but DeepEval's relevancy metric rates "no information was found" as not addressing the question. For these questions the **abstention check** is the meaningful result, and it is correct for 11 of 11 questions. Relevancy is not meaningful for these four.
- **Extra context in answered questions (RAG-02, RAG-04, RAG-05: 0.27-0.56).** The statements rated "no" are true, cited background beyond the question: expected versus actual behaviour, test status, run totals ("19 passed and 2 failed"), seeded icons and fields. These are faithful but make the answers longer than the question needs. RAG-05 has the most (8 of 11 statements are background).

**Answer correctness against the expected answers (manual).** All 7 answered questions contain the key facts of their expected answer: 1,048,576 bytes / 413 / 422; SP-2; 0-30 days and the badge texts; the four categories; SP-1 and 2020-01-01; "Copied" for about 1 second; 409. RAG-04 leaves out two details of the expected answer ("Attachments" is not seeded; a restart creates no duplicates). Those details are in the FR-01 row of `requirements.md`, which was not among the retrieved chunks, so this is a retrieval gap, not an answer error.

**Findings about the skill**
1. **Abstention works.** All 4 questions without an answer in the project got the exact "No relevant information was found" reply, with no guessed answer. None of the 7 answerable questions was wrongly refused.
2. **No invented facts** were found in the 7 answers (after the manual check).
3. **Renumbered citations in 3 of 7 answers.** `SKILL.md` step 4 says to number the chunks as in the script output. RAG-02, RAG-03 and RAG-04 renumber the chunks they cite from 1 instead (RAG-04 cites script chunks 7-10 as [1]-[4]), so their `[n]` markers do not match the chunk numbers in `rag-results.json`. RAG-01, RAG-05, RAG-06 and RAG-07 keep the script's numbers.
4. **Process chatter.** Abstention replies end with "The embedding server was already running, so I left it running" and give coverage notes that are not from the chunks (finding RAG-11 above). Step 5 of `SKILL.md` does not ask for this to be reported.
5. **Permission prompt.** Each run first tried a command form that `--allowedTools` does not allow (for example `cd … && python …`), then retried with an allowed form. This cost one extra turn per question, but the answers were not affected.

**Judge reliability.** `qwen2.5:7b` on CPU was the strongest judge available locally (about 2 h for 11 questions). Its "no" verdicts cannot be trusted without a check: 13 of 14 were wrong. Its "yes" verdicts were not found wrong. Read the faithfulness scores as a lower bound. The 1-2B models (`gemma3:1b`, `deepseek-r1:1.5b`) gave no usable verdicts at all.
<!-- manual-review:end -->

## Questions

### RAG-01 - What is the maximum file size allowed for one upload, and what does the API return for a larger or an empty file?

- **In project:** yes · **Result:** FAIL
- **Expected answer:** The limit is 15 x 1,048,576 bytes per upload, inclusive, enforced in both the UI and the API. A larger file is rejected with API status 413; an empty (0-byte) file is rejected with 422 (REQ-NFR-03, decided in Q-05).

- **Faithfulness (0.67):** The score is 0.67 because the actual output incorrectly states the maximum file size as strictly 15 × 1,048,576 bytes, whereas the context indicates an inclusive limit that may allow files up to approximately 14.9 MiB.
  - _no_: "The maximum size for one upload is 15 × 1,048,576 bytes (15 MiB), and a file of exactly that size is accepted." - The context specifies the maximum file size as 15 MB inclusive, not strictly 15 × 1,048,576 bytes (which is approximately 14.9 MiB). Additionally, a file of exactly that byte count may be rejected due to the inclusive nature of the limit.
- **Answer Relevancy (1.00):** The score is 1.00 because there are no irrelevant statements in the output that do not address the questions asked about file size limits and API responses.

**Answer (skill output):**

> According to the project index, the maximum size for one upload is **15 × 1,048,576 bytes (15 MiB), and a file of exactly that size is accepted** [7][8]. The limit is enforced in both the UI and the API [7][8].
>
> - **Larger file:** the upload is rejected and the API returns **413** [7][8].
> - **Empty (0-byte) file:** the upload is rejected and the API returns **422** [7][8].
>
> The original PRD only says "Maximum allowed file size per upload is 15 MB" [9]. It does not say whether 15 MB is inclusive, how many bytes a MB is, or what the API returns. Those details were settled in clarification Q-05, which is marked resolved, and REQ-NFR-03 notes that it was "Decided in Q-05" [7][8].
>
> The index doesn't give the exact error message the UI shows. REQ-NFR-03 says that text comes from the screen context [7].
>
> REQ-NFR-03's status column still says `[TO CONFIRM] Q-05`, even though Q-05 is resolved [7][8]. That status probably needs updating.
>
> **Sources**
>
> | # | Source file | ID |
> |---|---|---|
> | 7 | `docs/specs/requirements.md` | REQ-NFR-03 |
> | 8 | `docs/specs/clarifications.md` | Q-05 |
> | 9 | `context/PRDSmartPocket.md` | (no ID) section: 7. Non-Functional Requirements (NFR) |

<details><summary>Retrieved chunks (10)</summary>

**[1]** `docs/specs/clarifications.md` - Q-10 - _vector distance 0.098_

```text
Smart Pocket - Clarification Questions > Q-10 - Card grid content, thumbnails and order

- **Requirements:** FR-03
- **Type:** Ambiguity
- **Importance:** Important
- **Question:** How many "top metadata fields" does a card show, and in which order? What thumbnail does a PDF item and a text-only item show? What is the default sort order of the grid? What is shown when there are no items?
- **Why it matters for testing:** Exact card contents and order are the expected results of every dashboard test.
- **Suggested default:** First 2 dynamic fields with values, in schema order; images show the image, PDFs a PDF icon, text items the category icon; newest first (`created_at` descending); an empty-state message when there are no items.
- **Answer:** Accepted the suggested default: First 2 dynamic fields with values, in schema order; images show the image, PDFs a PDF icon, text items the category icon; newest first (`created_at` descending); an empty-state message when there are no items.
- **Status:** resolved
```

**[2]** `docs/bugs/BUG-ADDITEM-past-date-accepted.md` - Add item: a past Expiration Date (2020-01-01) is accepted and the Gift Cards item is saved, but past dates should be rejected - _vector distance 0.106_

```text
BUG-ADDITEM: Add item form and API accept a past Expiration Date (Gift Cards) and save the item > Analysis / scope

- **Front end:** the date input has no past-date validation (no `min`, no custom check before submit).
- **API:** the UI save goes through the API and the API stored the past date, so the API does not reject past dates either. A direct POST /api/items with a past date was not tested on its own (to confirm separately).
- **Other date fields:** only the Gift Cards Expiration Date was checked. Other categories' date fields probably behave the same way (to confirm).
- **Reproducibility:** always. It happened in the automated run and earlier in a manual check with the same date.
```

**[3]** `docs/specs/clarifications.md` - Q-11 - _vector distance 0.110_

```text
Smart Pocket - Clarification Questions > Q-11 - Item detail view

- **Requirements:** FR-07, REQ-ARCH-02
- **Type:** Gap
- **Importance:** Important
- **Question:** FR-07 refers to a "detail view", but no requirement describes it. How is it opened (click on a card?), is it a modal or a page, what does it show (all fields, notes, full image / PDF preview, download link), and how is the stored file opened? There is also no `GET /api/items/{id}` endpoint - is one expected?
- **Why it matters for testing:** Every FR-07 test starts from the detail view; file viewing tests need to know how the file is reached.
- **Suggested default:** Clicking a card opens a modal with title, category, all dynamic fields, notes, and the file (image preview or PDF link opened from the static `/uploads` URL); the list endpoint data is enough, no single-item endpoint.
- **Answer:** Accepted the suggested default: Clicking a card opens a modal with title, category, all dynamic fields, notes, and the file (image preview or PDF link opened from the static `/uploads` URL); the list endpoint data is enough, no single-item endpoint.
- **Status:** resolved
```

**[4]** `docs/specs/clarifications.md` - Q-07 - _vector distance 0.114_

```text
Smart Pocket - Clarification Questions > Q-07 - Custom category builder validation and allowed icons/colors

- **Requirements:** FR-05, REQ-API-02, REQ-DATA-01, REQ-DATA-02
- **Type:** Gap
- **Importance:** Blocking
- **Question:** (a) What happens in the modal when the name is empty, duplicates an existing name (case-sensitive?), or exceeds 100 chars - and what message is shown? (b) Must a category have at least one field? Is there a maximum number of fields? (c) How is a field `key` produced - typed by the user or generated from the label? What if two fields have the same key or label? (d) Which icons and colors can be picked - a fixed list (the data model shows "emerald, amber, sky", the API example uses "blue") or any string? (e) Are the field types limited to Text, Number, Date?
- **Why it matters for testing:** Negative and boundary cases of FR-05 and the API cannot be written without these rules.
- **Suggested default:** Name required, trimmed, unique case-insensitively, max 100 chars; at least one field, no maximum; key generated from the label (snake_case), duplicate keys rejected; icon and color chosen from fixed lists in the modal; only Text, Number, Date types.
- **Answer:** Accepted the suggested default: Name required, trimmed, unique case-insensitively, max 100 chars; at least one field, no maximum; key generated from the label (snake_case), duplicate keys rejected; icon and color chosen from fixed lists in the modal; only Text, Number, Date types.
- **Status:** resolved
```

**[5]** `docs/specs/clarifications.md` - Q-09 - _vector distance 0.115_

```text
Smart Pocket - Clarification Questions > Q-09 - Search and filter behavior

- **Requirements:** FR-04a, FR-04b, REQ-API-03
- **Type:** Ambiguity
- **Importance:** Important
- **Question:** Is keyword search case-insensitive and a partial (substring) match? In `custom_data`, does it match values only or also keys/labels? Is there an "All" tab, and is it the default? Do the category tab and keyword combine with AND? Does search run while typing or on Enter? What is shown when nothing matches?
- **Why it matters for testing:** Expected result sets of search tests and the empty-result case.
- **Suggested default:** Case-insensitive substring match on title, notes and custom_data values only; an "All" tab selected by default; tab and keyword combine with AND; search updates while typing; an empty-state message is shown when nothing matches.
- **Answer:** Accepted the suggested default: Case-insensitive substring match on title, notes and custom_data values only; an "All" tab selected by default; tab and keyword combine with AND; search updates while typing; an empty-state message is shown when nothing matches.
- **Status:** resolved
```

**[6]** `docs/test-cases/review-report.md` - Q-20 - _vector distance 0.116_

```text
Test Case Review Reports > Test Case Review Report — Add Item > Verdict

**Pass with one open item.** All 13 scenarios are covered, all UI text is sourced from context files, all steps are user actions, and the one `[TO CONFIRM]` (Q-20, past-date validation message) has a question in `clarifications.md`. The one remaining low finding (category icon assertion on text-only cards) needs a decision on automation strategy before the cases are automated.

---
```

**[7]** `docs/specs/requirements.md` - REQ-NFR-03 - _keyword match 7/10 terms_

```text
Smart Pocket - Testable Requirements > Requirements

| ID | Area | Requirement | Type | Priority | Risk | SRS section | Status | Notes |
|---|---|---|---|---|---|---|---|---|
| REQ-NFR-03 | Files | The maximum file size per upload is 15 × 1,048,576 bytes, inclusive, enforced in the UI and the API. A larger file is rejected (API 413); an empty (0-byte) file is rejected (API 422). | Constraint | P1 | Risk | 7 (File Size Constraints) | [TO CONFIRM] Q-05 | Decided in Q-05. UI message text comes from screen context |
```

**[8]** `docs/specs/clarifications.md` - Q-05 - _keyword match 6/10 terms_

```text
Smart Pocket - Clarification Questions > Q-05 - File size and format validation

- **Requirements:** FR-02a, REQ-NFR-03, REQ-NFR-04, REQ-API-04
- **Type:** Ambiguity
- **Importance:** Blocking
- **Question:** (a) Is 15 MB inclusive (exactly 15 MB accepted)? Is 1 MB = 1,000,000 or 1,048,576 bytes? (b) Is the format checked by file extension, by declared MIME type, or by file content? Are `.jpeg` and upper-case extensions (`.PNG`) accepted? (c) Where is it enforced - in the UI, in the API, or both? (d) What error message does the UI show, and what status code does the API return (e.g., 413 / 415 / 422)? (e) Is an empty (0-byte) file accepted?
- **Why it matters for testing:** All boundary and negative upload tests (14.99 / 15 / 15.01 MB, GIF, renamed .exe, empty file) need these values.
- **Suggested default:** Limit is 15 × 1,048,576 bytes inclusive; accepted: `.png`, `.jpg`, `.jpeg`, `.webp`, `.pdf` in any case, checked by extension and MIME type; enforced in both UI and API; API returns 413 for size and 415 for format; empty files rejected with 422.
- **Answer:** Accepted the suggested default: Limit is 15 × 1,048,576 bytes inclusive; accepted: `.png`, `.jpg`, `.jpeg`, `.webp`, `.pdf` in any case, checked by extension and MIME type; enforced in both UI and API; API returns 413 for size and 415 for format; empty files rejected with 422.
- **Status:** resolved
```

**[9]** `context/PRDSmartPocket.md` - (no ID) 7. Non-Functional Requirements (NFR) - _keyword match 5/10 terms_

```text
7. Non-Functional Requirements (NFR)

Performance: Dashboard item query and local image thumbnail load time under

150 ms150 ms

.



Data Integrity: Cascading operations ensure that deleting an item deletes its stored binary file from disk.

File Size Constraints: Maximum allowed file size per upload is

15 MB15 MB

. Supported formats: PNG, JPG, WEBP, PDF.



Local Storage Safety: Stored files are renamed using UUIDs ({uuid4}_{original_filename}) to prevent path traversal or name collisions.
```

**[10]** `docs/specs/clarifications.md` - Q-04 - _keyword match 5/10 terms_

```text
Smart Pocket - Clarification Questions > Q-04 - Item content rules: file, text, both or neither

- **Requirements:** FR-02a, FR-02b, REQ-ITEM-01, REQ-API-04
- **Type:** Gap
- **Importance:** Blocking
- **Question:** Must an item have a file or text? Can it have both a file and notes? Can it have neither (title and metadata only)? Is the "text" in FR-02 the `notes` field? Is drag-and-drop required in addition to the file picker (Goals say "Drag-and-drop or file upload")? Can an item have more than one file?
- **Why it matters for testing:** Defines the valid and invalid combinations for add-item tests and whether drag-and-drop needs its own cases.
- **Suggested default:** Title is required; file and notes are each optional and may be combined; an item with neither is allowed; "text" means `notes`; one file per item; both drag-and-drop and the file picker must work.
- **Answer:** Accepted the suggested default: Title is required; file and notes are each optional and may be combined; an item with neither is allowed; "text" means `notes`; one file per item; both drag-and-drop and the file picker must work.
- **Status:** resolved
```

</details>

### RAG-02 - Which bug is linked to TC-SEARCH-10?

- **In project:** yes · **Result:** FAIL
- **Expected answer:** The bug "Search: a keyword that matches only a dynamic field's key / label (not its value) still returns the item", Jira SP-2 (docs/bugs/BUG-SEARCH-matches-custom-data-keys.md). GET /api/items?search matches the whole custom_data JSON text, keys included, so TC-SEARCH-10 is blocked.

- **Faithfulness (0.78):** The score is 0.78 because there are no contradictions provided, suggesting that the actual output aligns well with the retrieval context.
  - _no_: "According to the actual results, searching with a keyword that only matches the field key / label still returns the card 'Key Holder Item'."
  - _no_: "The API endpoint `GET /api/items?search` matches the whole `custom_data` JSON text including keys."
- **Answer Relevancy (0.56):** The score is 0.56 because the response does not contain any irrelevant information but lacks specific details about which bug is linked to TC-SEARCH-10.
  - _no_: "Expected: a search for the keyword that appears only in the field key / label ('fieldkey<token>') shows no card. Search should match title, notes and custom_data values, not keys (FR-04b, decided in Q-09). The card grid should be empty (Q-23)."
  - _no_: "Actual: the card 'Key Holder Item' is still shown."
  - _no_: "GET /api/items?search matches the whole custom_data JSON text, keys included."
  - _no_: "tests/test_search.py::TestSearch::test_tc_search_10_keyword_matching_only_a_field_name_returns_empty_result is meant to fail with a 'DEFECT (FR-04b)' message and is not marked xfail."

**Answer (skill output):**

> TC-SEARCH-10 is linked to the bug **"Search: a keyword that matches only a dynamic field's key / label (not its value) still returns the item"**. Its Jira key is **SP-2** and it is drafted in `docs/bugs/BUG-SEARCH-matches-custom-data-keys.md` [1][2]. The bug is marked "Filed in Jira" and lists TC-SEARCH-10 as related, along with requirement FR-04b, REQ-API-03 and clarification Q-09 [2].
>
> - **Expected:** a search for the keyword that appears only in the field key / label ("fieldkey<token>") shows no card. Search should match title, notes and `custom_data` **values**, not keys (FR-04b, decided in Q-09). The card grid should be empty (Q-23) [1][3].
> - **Actual:** the card "Key Holder Item" is still shown. `GET /api/items?search` matches the whole `custom_data` JSON text, keys included [1].
> - **Test status:** the test is **blocked** by this product bug. `tests/test_search.py::TestSearch::test_tc_search_10_keyword_matching_only_a_field_name_returns_empty_result` is meant to fail with a "DEFECT (FR-04b)" message and is not marked xfail [1][4].
>
> **Sources**
>
> | # | Source file | ID |
> |---|---|---|
> | 1 | `docs/test-cases/automation-status.md` | TC-SEARCH-10 |
> | 2 | `docs/bugs/BUG-SEARCH-matches-custom-data-keys.md` | Search: a keyword that matches only a dynamic field's key / label (not its value) still returns the item (Jira SP-2) |
> | 3 | `docs/bugs/BUG-SEARCH-matches-custom-data-keys.md` | Search: a keyword that matches only a dynamic field's key / label (not its value) still returns the item (Jira SP-2) |
> | 4 | `docs/bugs/BUG-SEARCH-matches-custom-data-keys.md` | Search: a keyword that matches only a dynamic field's key / label (not its value) still returns the item (Jira SP-2) |

<details><summary>Retrieved chunks (13)</summary>

**[1]** `docs/test-cases/automation-status.md` - TC-SEARCH-10 - _ID match TC-SEARCH-10_

```text
Automation Status > Search

| TC ID | Priority | Test file | Status | Notes |
|---|---|---|---|---|
| TC-SEARCH-10 | P1 | `tests/test_search.py::TestSearch::test_tc_search_10_keyword_matching_only_a_field_name_returns_empty_result` | blocked | Product bug. Expected: searching for the field key/label "fieldkey<token>" shows no card (FR-04b: values, not keys). Actual: the card "Key Holder Item" stays visible; GET /api/items?search matches the whole custom_data JSON text, keys included. The test fails on purpose (no xfail) with a DEFECT message. Bug draft: "Search: a keyword that matches only a dynamic field's key / label (not its value) still returns the item" (docs/bugs/BUG-SEARCH-matches-custom-data-keys.md). Runs on a private backend on a temporary database. Jira: SP-2. |
```

**[2]** `docs/test-cases/search.md` - TC-SEARCH-10 - _ID match TC-SEARCH-10_

```text
Search — Test Cases > Test Cases > TC-SEARCH-10 — A keyword that matches only a dynamic field name returns no results

- **Requirement:** FR-04b
- **Scenario:** S-SEARCH-10
- **Priority:** P1
- **Type:** Negative
- **Automation:** Automate (needs: API data setup)
- **Test file:** `tests/test_search.py::TestSearch::test_tc_search_10_keyword_matching_only_a_field_name_returns_empty_result`
- **Preconditions:**
  - Shared preconditions apply
  - `<keyed category>` exists
  - Item in "Keyed QZWMRK": title "Key Holder Item", no notes, "FieldkeyQZWMRK" = "plainvalue"
- **Test data:**
  - Keyword: "fieldkeyqzwmrk" (matches the field label and the stored `custom_data` key only, not the title, notes or field value)
- **Steps:**
  1. Fill in the "Search items" field with "fieldkeyqzwmrk"
- **Expected result:**
  1. The card "Key Holder Item" is not shown
  2. The card grid is empty: no item cards are shown (Q-23)

---
```

**[3]** `docs/specs/clarifications.md` - Q-23 - _mentions TC-SEARCH-10_

```text
Smart Pocket - Clarification Questions > Q-23 - Search: empty-state text when no item matches the keyword

- **Requirements:** FR-04b
- **Type:** Gap
- **Importance:** Important
- **Question:** What exact text does the dashboard show when a keyword typed in the "Search items" field matches no item? Is it the category empty state ("Nothing here yet" / "Items you save in this category will show up here."), or a separate no-results message? Q-09 decided that an empty-state message is shown but not its text, and no screen context shows a search with no results.
- **Why it matters for testing:** The expected results of TC-SEARCH-09 and TC-SEARCH-10 cannot be completed without this text.
- **Suggested default:** None. The text must come from the product team or from a screen capture of a search with no results.
- **Answer:** The result is empty (answered by the user, 2026-12-20): no item cards are shown. No specific no-results message text is required, so tests assert the empty grid only. This narrows the "empty-state message" in Q-09.
- **Status:** resolved
```

**[4]** `docs/test-cases/review-report.md` - (no ID) Test Case Review Reports > Test Case Review Report — All features (Add Item, Category Seeding, Search) > Findings - _mentions TC-SEARCH-10_

```text
Test Case Review Reports > Test Case Review Report — All features (Add Item, Category Seeding, Search) > Findings

| Case | Check | Finding | Severity | Suggested fix | Status |
|---|---|---|---|---|---|
| TC-ADDITEM-02, -03, -04, -05, -13 | Repeatability / stale data | The cases pick the "Attachments" category, and the shared preconditions list five seeded categories. Since Q-21 the seed is four categories and Attachments is not one of them, so on a freshly seeded database (as TC-SEED-01 now asserts) these five cases cannot run. They pass today only because the shared database still holds an old Attachments category | High | Use seeded categories: -02 Invoices & Warranties, -03 Recipes, -04 and -05 Credentials & Notes, -13 Recipes; shared preconditions list the four seeded categories | Fixed in round 1 (test code still uses Attachments, noted in `automation-status.md`) |
| TC-SEARCH-10 | Tests the wrong thing | The field label "Fieldkey QZWMRK" is stored under the `custom_data` key "fieldkey_qzwmrk" (keys are snake_case of the label, FR-05). The keyword "fieldkey qzwmrk" (space) does not occur in that key, so the case would pass even if search wrongly matched keys | High | One-word label "FieldkeyQZWMRK", so the key is "fieldkeyqzwmrk" and the keyword "fieldkeyqzwmrk" matches both label and key | Fixed in round 1 |
| TC-ADDITEM-10, TC-ADDITEM-12 | Repeatability | Precondition "There is no item titled … on the dashboard" did not say how that is ensured. TC-ADDITEM-10 is blocked by a product bug that saves the item, so every run leaves a "Past Date Test" item that breaks the next run | Medium | Setup deletes any leftover item with that title with `DELETE /api/items/{id}` (PRD section 6) | Fixed in round 1 |
```

**[5]** `docs/test-cases/review-report.md` - (no ID) Test Case Review Reports > Test Case Review Report — All features (Add Item, Category Seeding, Search) > Findings - _mentions TC-SEARCH-10_

```text
Test Case Review Reports > Test Case Review Report — All features (Add Item, Category Seeding, Search) > Findings

| TC-ADDITEM-12 | Missing step | When the form has data, "Cancel" opens a confirmation "Discard this item? What you entered will be lost." (found while automating, see `automation-status.md`). The case goes straight from "Cancel" to "dialog closes". The text is not in any context file: it is a native browser dialog, which the screen extraction does not capture | Medium | Add step 5 "Confirm the "Discard this item? What you entered will be lost." dialog". It needs the user's OK because the text comes from a test run, not from the context | Fixed after decision: step 5 added |
| TC-ADDITEM-11 | Repeatability (clock) | `<future date>` was fixed at 2027-06-15 "(update when past)", and step 2 and the expected result hard-coded that date | Low | `<future date>` = today + 180 days, used in step 2 and in the expected result (matches the automated test) | Fixed in round 1 |
| TC-ADDITEM-07 | Clarity | Step 4 "Leave … all empty" was not a user action | Low | Move "left empty" fields to Test data; remove the step | Fixed in round 1 |
| addItem.md | Format / config | Shared preconditions hard-coded `http://localhost:5173` instead of the configured base URL | Low | "the app is opened at its configured base URL" | Fixed in round 1 |
| TC-SEARCH-03, TC-SEARCH-10 | Test data | `<empty category>` and `<keyed category>` said "icon and color from the allowed lists" — no concrete value | Low | Icon "folder", color "slate" (both in `new_category.yaml`) | Fixed in round 1 |
| TC-SEED-06 | Format | Obsolete case still said `Automation: Automate (needs: API access)` | Low | `Manual (Obsolete — not run)` | Fixed in round 1 |
```

**[6]** `docs/test-cases/search.md` - (no ID) Search — Test Cases > Open items - _mentions TC-SEARCH-10_

```text
Search — Test Cases > Open items

None. Q-23 (what a search with no results shows) was answered on 2026-12-20: the result is empty, no item cards are shown. TC-SEARCH-09 and TC-SEARCH-10 assert that.

---
```

**[7]** `docs/test-cases/search.md` - (no ID) Search — Test Cases > Traceability - _vector distance 0.104_

```text
Search — Test Cases > Traceability

Every requirement of the feature has at least one case. FR-04b has two Negative cases (TC-SEARCH-09, TC-SEARCH-10). FR-04a has no Negative case: the user can only pick one of the tabs shown, so there is no invalid input to enter. Its edge case is covered by the Boundary case TC-SEARCH-03. The API side of search (REQ-API-03: S-API-07, S-API-08) belongs to the API feature file.
```

**[8]** `docs/bugs/BUG-SEARCH-matches-custom-data-keys.md` - Search: a keyword that matches only a dynamic field's key / label (not its value) still returns the item - _vector distance 0.131_

```text
BUG-SEARCH: Keyword search matches dynamic field keys, not only their values > Expected result

1. The card "Key Holder Item" is not shown. The keyword occurs only in the field key / label, and keyword search matches title, notes and `custom_data` **values**, not keys (FR-04b, decided in Q-09).
2. The card grid is empty (Q-23).
```

**[9]** `docs/test-cases/review-report.md` - (no ID) Test Case Review Reports > Test Case Review Report — Category Seeding > Cases reviewed (after follow-up) - _vector distance 0.134_

```text
Test Case Review Reports > Test Case Review Report — Category Seeding > Cases reviewed (after follow-up)

8 cases reviewed.  
TC-SEED-02, TC-SEED-03, TC-SEED-05, TC-SEED-06 — no issues.  
TC-SEED-01, TC-SEED-04, TC-SEED-07 — issues fixed; clean.  
TC-SEED-08 — new Negative case, reviewed: format complete, endpoint and names from the PRD and context; clean.

---
```

**[10]** `docs/test-cases/review-report.md` - TC-SEED-01 - _vector distance 0.136_

```text
Test Case Review Reports > Test Case Review Report — Category Seeding > Verdict

Ready to automate: all 8 cases. TC-SEED-01, -07 and -08 need backend control (fresh database, restart, direct database access for -08).

---
```

**[11]** `docs/test-cases/strategy-matrix.md` - (no ID) Test Strategy Matrix — Smart Pocket > Items confirmed by screen context - _vector distance 0.142_

```text
Test Strategy Matrix — Smart Pocket > Items confirmed by screen context

The following [TO CONFIRM] requirements in `requirements.md` can now be resolved:
```

**[12]** `docs/bugs/BUG-SEARCH-matches-custom-data-keys.md` - Search: a keyword that matches only a dynamic field's key / label (not its value) still returns the item - _keyword match 2/3 terms_

```text
BUG-SEARCH: Keyword search matches dynamic field keys, not only their values

**Status:** Filed in Jira
**Jira:** [SP-2](https://yusbalea.atlassian.net/browse/SP-2)
**Related:** TC-SEARCH-10, requirement FR-04b (also REQ-API-03), clarification Q-09 (`docs/specs/clarifications.md`)
```

**[13]** `docs/bugs/BUG-SEARCH-matches-custom-data-keys.md` - Search: a keyword that matches only a dynamic field's key / label (not its value) still returns the item - _keyword match 2/3 terms_

```text
BUG-SEARCH: Keyword search matches dynamic field keys, not only their values > Evidence

- **Failing test:** `tests/test_search.py::TestSearch::test_tc_search_10_keyword_matching_only_a_field_name_returns_empty_result` (TC-SEARCH-10). It fails on purpose with a "DEFECT (FR-04b)" message (no xfail).
- **Screenshots / trace:** none attached (to add if needed).
```

</details>

### RAG-03 - When is the expiration badge shown on an item, and what text does it show?

- **In project:** yes · **Result:** FAIL
- **Expected answer:** Only fields of type date count; the nearest upcoming date drives the badge, counted in days on the user's local date. It shows for 0-30 days inclusive with the text "Expires in N days", "Expires in 1 day" or "Expires today"; no badge at 31 days or more. A date that has passed since it was saved shows "Expired" (FR-06, Q-02).

- **Faithfulness (0.50):** The score is 0.50 because the actual output contradicts specific details about the badge's duration and text, such as it showing for exactly 31 days and using unspecified variations of 'Expires in N days'.
  - _no_: "The badge shows for 0–30 days ahead, including today and exactly 30 days but not 31 days." - The retrieval context states that the badge shows for 0-30 days inclusive based on the local date, which contradicts the claim stating it does not show for exactly 31 days.
  - _no_: "The badge text can show 'Expires in N days', 'Expires in 1 day', or 'Expires today'." - The retrieval context specifies that the exact badge text is 'Expires in N days', 'Expires in 1 day', and 'Expires today'. Other variations are not mentioned.
  - _no_: "The strategy matrix still lists the badge text as an open item OI-05 because no screen capture confirms it." - The retrieval context indicates that the exact badge text for upcoming expiration is 'Expires in N days', 'Expires in 1 day', and 'Expires today'. This directly contradicts the claim as it provides a specific text, not leaving it open to confirmation.
  - _no_: "Test cases that depend on the badge text must mark expected results [TO CONFIRM]." - The context does not directly contradict this claim; however, it suggests that some aspects of the badge text are still unknown and require confirmation. The exact text for 'Expires in N days', 'Expires today' is part of OI-05 which has been resolved with a default suggestion but may need further clarification.
- **Answer Relevancy (0.70):** The score is 0.70 because one irrelevant statement was identified that did not address when or under what conditions the expiration badge is shown on an item, which detracts from a perfect score.
  - _no_: "Only fields of type `date` count. If an item has several, the nearest upcoming date drives the badge." - The statement is irrelevant as it does not address when or under what conditions the expiration badge is shown on an item.
  - _no_: "Days are counted using the user's local date, meaning the time zone of their machine."
  - _no_: "Past dates can't be entered in date fields; the form and the API reject them. A date that has passed since it was saved shows 'Expired'."

**Answer (skill output):**

> The badge appears when an item's nearest upcoming date is between 0 and 30 days away, counting both ends. Its text is "Expires in N days", "Expires in 1 day" or "Expires today" [1].
>
> **When it's shown** (clarification Q-02, resolved [1]):
> - Only fields of type `date` count. If an item has several, the nearest upcoming date drives the badge [1].
> - The badge shows for 0–30 days ahead, counting both ends: today and exactly 30 days show it, 31 days doesn't [1].
> - Days are counted using the user's local date, meaning the time zone of their machine. The user answered this part directly [1].
> - Past dates can't be entered in date fields; the form and the API reject them. A date that has passed since it was saved shows "Expired" [1].
>
> **What text it shows** [1]:
> - "Expires in N days"
> - "Expires in 1 day"
> - "Expires today"
> - "Expired" for a saved date that has since passed
>
> **Caveats from the chunks:**
> - The user only answered the local-date and no-past-dates parts. Everything else, including the badge text, comes from the accepted suggested default and not from a product decision [1].
> - The strategy matrix still lists the badge text as open item OI-05, because no screen capture confirms it. Test cases that depend on it must mark expected results `[TO CONFIRM]` [2].
> - The SRS Goals section gives a different example, "Gift card expiring in 7 days", while FR-06 gives "Expires in 5 days". This mismatch was raised in Q-02 [1][3]. The FR-06 requirement row itself wasn't among the retrieved chunks.
>
> **Sources**
>
> | # | Source file | ID |
> |---|---|---|
> | 1 | `docs/specs/clarifications.md` | Q-02 |
> | 2 | `docs/test-cases/strategy-matrix.md` | (no ID) section: Test Strategy Matrix — Smart Pocket > Remaining open items |
> | 3 | `docs/specs/requirements.md` | (no ID) section: Smart Pocket - Testable Requirements > Not extracted |

<details><summary>Retrieved chunks (10)</summary>

**[1]** `docs/specs/clarifications.md` - Q-02 - _vector distance 0.093_

```text
Smart Pocket - Clarification Questions > Q-02 - Expiration alert rules and badge text

- **Requirements:** FR-06
- **Type:** Ambiguity
- **Importance:** Blocking
- **Question:** (a) Which date fields trigger the alert: any field of type `date`, or only a field like `expiration_date`? (b) Is the range inclusive: 0 days (today) and exactly 30 days show the badge, 31 does not? (c) What is shown for dates already in the past (an "Expired" badge, or nothing)? (d) If an item has several date fields, which one drives the badge? (e) Is the day count based on local date or UTC (records use `utcnow`)? (f) What is the exact badge text, including singular and today ("Expires in 1 day", "Expires today")? The Goals example "Gift card expiring in 7 days" differs from the FR-06 example "Expires in 5 days".
- **Why it matters for testing:** Boundary tests (0, 1, 30, 31 days, past date) and every expected badge text depend on these answers.
- **Suggested default:** Only fields with `type: "date"` count; the nearest upcoming date drives the badge; shown for 0-30 days inclusive based on the local date; text "Expires in N days", "Expires in 1 day", "Expires today"; past dates show "Expired".
- **Answer:** The day count uses the user's local date (the time zone of the user's machine). Past dates cannot be entered in date fields (the form and the API reject them). (User answer.) The parts not answered take the suggested default: only fields with `type: "date"` count; the nearest upcoming date drives the badge; the badge shows for 0-30 days inclusive; text "Expires in N days", "Expires in 1 day", "Expires today"; a date that has passed since it was saved shows "Expired".
- **Status:** resolved
```

**[2]** `docs/specs/clarifications.md` - Q-10 - _vector distance 0.095_

```text
Smart Pocket - Clarification Questions > Q-10 - Card grid content, thumbnails and order

- **Requirements:** FR-03
- **Type:** Ambiguity
- **Importance:** Important
- **Question:** How many "top metadata fields" does a card show, and in which order? What thumbnail does a PDF item and a text-only item show? What is the default sort order of the grid? What is shown when there are no items?
- **Why it matters for testing:** Exact card contents and order are the expected results of every dashboard test.
- **Suggested default:** First 2 dynamic fields with values, in schema order; images show the image, PDFs a PDF icon, text items the category icon; newest first (`created_at` descending); an empty-state message when there are no items.
- **Answer:** Accepted the suggested default: First 2 dynamic fields with values, in schema order; images show the image, PDFs a PDF icon, text items the category icon; newest first (`created_at` descending); an empty-state message when there are no items.
- **Status:** resolved
```

**[3]** `docs/specs/clarifications.md` - Q-23 - _vector distance 0.101_

```text
Smart Pocket - Clarification Questions > Q-23 - Search: empty-state text when no item matches the keyword

- **Requirements:** FR-04b
- **Type:** Gap
- **Importance:** Important
- **Question:** What exact text does the dashboard show when a keyword typed in the "Search items" field matches no item? Is it the category empty state ("Nothing here yet" / "Items you save in this category will show up here."), or a separate no-results message? Q-09 decided that an empty-state message is shown but not its text, and no screen context shows a search with no results.
- **Why it matters for testing:** The expected results of TC-SEARCH-09 and TC-SEARCH-10 cannot be completed without this text.
- **Suggested default:** None. The text must come from the product team or from a screen capture of a search with no results.
- **Answer:** The result is empty (answered by the user, 2026-12-20): no item cards are shown. No specific no-results message text is required, so tests assert the empty grid only. This narrows the "empty-state message" in Q-09.
- **Status:** resolved
```

**[4]** `docs/test-cases/search.md` - (no ID) Search — Test Cases > Shared preconditions - _vector distance 0.102_

```text
Search — Test Cases > Shared preconditions

- The Smart Pocket frontend and backend are running locally; the app is opened at its configured base URL and the "All items" dashboard is visible.
- The "Search items" field in the header is empty.
- The categories returned by `GET /api/categories` include the seeded categories Gift Cards and Recipes.
- The items a case lists under **Preconditions** are created before the case starts with `POST /api/items` (category, title, notes, custom_data), and the dashboard is then reloaded. Every item carries `<run token>`, so data from other tests or earlier runs cannot match the search terms.
```

**[5]** `docs/specs/clarifications.md` - Q-09 - _vector distance 0.103_

```text
Smart Pocket - Clarification Questions > Q-09 - Search and filter behavior

- **Requirements:** FR-04a, FR-04b, REQ-API-03
- **Type:** Ambiguity
- **Importance:** Important
- **Question:** Is keyword search case-insensitive and a partial (substring) match? In `custom_data`, does it match values only or also keys/labels? Is there an "All" tab, and is it the default? Do the category tab and keyword combine with AND? Does search run while typing or on Enter? What is shown when nothing matches?
- **Why it matters for testing:** Expected result sets of search tests and the empty-result case.
- **Suggested default:** Case-insensitive substring match on title, notes and custom_data values only; an "All" tab selected by default; tab and keyword combine with AND; search updates while typing; an empty-state message is shown when nothing matches.
- **Answer:** Accepted the suggested default: Case-insensitive substring match on title, notes and custom_data values only; an "All" tab selected by default; tab and keyword combine with AND; search updates while typing; an empty-state message is shown when nothing matches.
- **Status:** resolved
```

**[6]** `docs/bugs/BUG-ADDITEM-past-date-accepted.md` - Add item: a past Expiration Date (2020-01-01) is accepted and the Gift Cards item is saved, but past dates should be rejected - _vector distance 0.104_

```text
BUG-ADDITEM: Add item form and API accept a past Expiration Date (Gift Cards) and save the item > Analysis / scope

- **Front end:** the date input has no past-date validation (no `min`, no custom check before submit).
- **API:** the UI save goes through the API and the API stored the past date, so the API does not reject past dates either. A direct POST /api/items with a past date was not tested on its own (to confirm separately).
- **Other date fields:** only the Gift Cards Expiration Date was checked. Other categories' date fields probably behave the same way (to confirm).
- **Reproducibility:** always. It happened in the automated run and earlier in a manual check with the same date.
```

**[7]** `docs/test-cases/strategy-matrix.md` - (no ID) Test Strategy Matrix — Smart Pocket > Remaining open items - _keyword match 5/5 terms_

```text
Test Strategy Matrix — Smart Pocket > Remaining open items

The following UI text and behaviors are still unknown — no screen context captured them. Test cases that depend on them must mark expected results `[TO CONFIRM]`.

| # | What is unknown | Requirement(s) | Clarification |
|---|---|---|---|
| OI-01 | UI error message when file is too large (> 15 MB) | REQ-NFR-03, FR-02a | Q-05 |
| OI-02 | UI error message when file is empty (0 bytes) | REQ-NFR-03 | Q-05 |
| OI-03 | UI error message when file format is unsupported | REQ-NFR-04, FR-02a | Q-05 |
| OI-04 | ~~UI validation message when a Date field contains a past date~~ Resolved by Q-20: no exact text asserted; the field is flagged invalid | FR-02c | Q-02, Q-20 |
| OI-05 | Exact badge text for upcoming expiration: "Expires in N days", "Expires in 1 day", "Expires today" | FR-06 | Q-02 |
| OI-06 | ~~Empty-state text when keyword search returns no results~~ Resolved by Q-23: the result is empty, no message text required | FR-04b | Q-09, Q-23 |
| OI-07 | Delete confirmation dialog text | FR-08b | Q-12 |
| OI-08 | Error message shown when a file cannot be deleted | FR-08b, REQ-API-05 | Q-12 |
| OI-09 | HTTP status code returned by DELETE /api/items/{id} when the file cannot be deleted | REQ-API-05 | Q-12 |
| OI-10 | UI validation messages for category name (empty, duplicate, too long) | FR-05, REQ-DATA-01 | Q-07 |
| OI-11 | UI validation message when a category's title field is empty on edit/add | FR-08a, REQ-DATA-03 | — |
| OI-12 | ~~Icon and color assigned to each seeded category~~ Resolved by Q-13: gift/emerald, receipt/amber, chef-hat/rose, key-round/sky (S-SEED-09) | FR-01 | Q-13 |

---
```

**[8]** `docs/specs/requirements.md` - FR-03 - _keyword match 4/5 terms_

```text
Smart Pocket - Testable Requirements > Requirements

| ID | Area | Requirement | Type | Priority | Risk | SRS section | Status | Notes |
|---|---|---|---|---|---|---|---|---|
| FR-03 | Dashboard | Items are shown in a card grid, newest first (`created_at` descending). Each card shows a thumbnail (the image itself for images, a PDF icon for PDFs, the category icon for text-only items), the title, a category badge, and the first 2 dynamic fields that have values, in schema order. Values, including credentials, are shown in clear. An empty-state message is shown when there are no items. | Functional | P1 | | 5 (FR-03) | [TO CONFIRM] Q-10 | Decided in Q-10, Q-15 (plain-text credentials are an accepted risk). Empty-state text comes from screen context |
```

**[9]** `docs/specs/clarifications.md` - Q-20 - _keyword match 4/5 terms_

```text
Smart Pocket - Clarification Questions > Q-20 - Add-item form: validation message for a past date in a date field

- **Requirements:** FR-02c
- **Type:** Gap
- **Importance:** Important
- **Question:** What is the exact text of the validation message shown near a date-type dynamic field (e.g., Expiration Date) in the add-item form when the user enters a past date and clicks "Save item"?
- **Why it matters for testing:** TC-ADDITEM-10's expected result cannot be completed without this text.
- **Suggested default:** None — the message text must come from the product team or a screen capture of the validation state.
- **Answer:** Decided by Claude on the user's behalf, 2026-12-20 (the user asked Claude to decide the open questions): no exact message text is required or asserted. TC-ADDITEM-10 checks that the Expiration Date field is flagged invalid, the dialog stays open and no item is created. The text can't be captured anyway while BUG-ADDITEM-past-date-accepted is open.
- **Status:** resolved
```

**[10]** `docs/specs/requirements.md` - (no ID) Smart Pocket - Testable Requirements > Not extracted - _keyword match 4/5 terms_

```text
Smart Pocket - Testable Requirements > Not extracted

| Statement | Section | Reason |
|---|---|---|
| Section 1 - Executive Summary & Problem Statement | 1 | Background, no testable behavior. |
| Goals - "Actionable Metadata: Visual expiration alerts ... and quick-copy action buttons" | 2 | Covered by FR-06 and FR-07. Its badge text example ("Gift card expiring in 7 days") differs from FR-06; raised in Q-02. Location of copy buttons raised in Q-03. |
| Non-Goals - Multi-user authentication, roles, cloud sync | 2 | Out of scope for v1.0. The absence of sign-in is covered by REQ-ARCH-01. |
| Non-Goals - End-to-end banking-grade cryptographic hashing | 2 | Out of scope for v1.0. Its impact on stored credentials is raised in Q-15. |
| Non-Goals - Native mobile apps | 2 | Out of scope; responsive web is REQ-UI-01. |
| Section 3 - "hubDiagram" | 3 | Diagram is missing from the file (placeholder only); raised in Q-19. |
| Component details - React (Vite), Tailwind CSS, Lucide Icons, FastAPI, Python 3.10+, Uvicorn, Pydantic, SQLAlchemy | 3 | Implementation choices, not black-box testable behavior. |
| Column types and `id` PK auto-increment of `categories` / `items` | 4.1, 4.2 | Storage implementation detail; observable limits are extracted as REQ-DATA rows. |
| Section 8 - Development Implementation Roadmap (Phases 1-4) | 8 | Roadmap / planning items, not requirements. |
```

</details>

### RAG-04 - Which default categories are seeded when the application starts?

- **In project:** yes · **Result:** FAIL
- **Expected answer:** Four categories: Gift Cards, Invoices and Warranties, Recipes, and Credentials and Notes. Attachments is not a seeded category, and seeding only creates categories that do not exist yet, so a restart creates no duplicates (FR-01, Q-21).

- **Faithfulness (1.00):** The score is 1.00 because there are no contradictions present.
- **Answer Relevancy (0.54):** The score is 0.54 because the response does not contain any irrelevant statements that could have lowered it further.
  - _no_: "Each category has a name, an icon, a color and a `dynamic_fields` schema."
  - _no_: "When seeding runs: the test cases say it runs the first time the backend starts with no SQLite database file."
  - _no_: "The backend then creates the database and seeds it."
  - _no_: "The Icon and color of each seeded category are as follows: Gift Cards (icon: gift, color: emerald), Invoices & Warranties (icon: receipt, color: amber), Recipes (icon: chef-hat, color: rose) and Credentials & Notes (icon: key-round, color: sky)."
  - _no_: "Fields of the seeded categories are as follows: Gift Cards have Expiration Date (date), Voucher Code (text) and Amount (ILS) (number); Recipes have Cuisine (text), Prep Time (min) (number) and Servings (number)."
  - _no_: "Invoices & Warranties and Credentials & Notes fields are not listed in the retrieved chunks."

**Answer (skill output):**

> When the application starts for the first time, it seeds four default categories:
>
> 1. **Gift Cards**
> 2. **Invoices & Warranties**
> 3. **Recipes**
> 4. **Credentials & Notes**
>
> This is requirement FR-01 (priority P0) [2], and the Category Seeding test cases list the same four [3]. The `categories` table holds these pre-seeded categories next to the ones users create. Each category has a name, an icon, a color and a `dynamic_fields` schema [1].
>
> **When seeding runs:** the test cases say it runs the first time the backend starts with no SQLite database file. The backend then creates the database and seeds it [3].
>
> **Icon and color of each seeded category** (decided in Q-13) [3]:
>
> | Category | Icon | Color |
> |---|---|---|
> | Gift Cards | `gift` | `emerald` |
> | Invoices & Warranties | `receipt` | `amber` |
> | Recipes | `chef-hat` | `rose` |
> | Credentials & Notes | `key-round` | `sky` |
>
> The data file for these values is `data/seeded_categories.json` (`seeded_appearance`) [3].
>
> **Fields of the seeded categories:**
> - **Gift Cards:** the PRD's example schema has Expiration Date (date), Voucher Code (text) and Amount (ILS) (number) [1].
> - **Recipes:** Cuisine is text, Prep Time (min) is a number and Servings is a number. This was decided in Q-22 on 2026-12-17 and replaces an earlier answer from the same day that made all three fields strings [4].
> - **Invoices & Warranties** and **Credentials & Notes:** the retrieved chunks don't list their fields.
>
> | # | Source file | ID |
> |---|---|---|
> | 1 | `context/PRDSmartPocket.md` | (no ID) section: 4. Data Models & Database Schema |
> | 2 | `context/PRDSmartPocket.md` | FR-01 |
> | 3 | `docs/test-cases/categorySeeding.md` | (no ID) section: Category Seeding — Test Cases > Test data definitions |
> | 4 | `docs/specs/clarifications.md` | Q-22 |

<details><summary>Retrieved chunks (10)</summary>

**[1]** `docs/specs/clarifications.md` - Q-03 - _vector distance 0.099_

```text
Smart Pocket - Clarification Questions > Q-03 - Which fields get a "Copy" button, and where

- **Requirements:** FR-07
- **Type:** Ambiguity
- **Importance:** Blocking
- **Question:** How does the app decide that a field is a "code/voucher field" - by key (`code`), by label, by type `text`, or by a flag in the field definition (there is no such flag in the schema)? Is the button only in the detail view (FR-07) or also on the cards (Goals: "quick-copy action buttons")? What feedback confirms the copy (e.g., a "Copied" toast)?
- **Why it matters for testing:** Positive and negative cases (fields that must / must not have the button) and the expected feedback cannot be defined.
- **Suggested default:** Every `text`-type dynamic field with a non-empty value has a "Copy" button in the detail view only; clicking it copies the exact value and shows a short "Copied" confirmation.
- **Answer:** Every dynamic field with a value has its own "Copy" button in the detail view. Clicking it copies the exact value, and the button text changes to "Copied" for about 1 second, then back to "Copy". (User answer; the location, detail view only, takes the suggested default.)
- **Status:** resolved
```

**[2]** `docs/test-cases/search.md` - (no ID) Search — Test Cases > Shared preconditions - _vector distance 0.099_

```text
Search — Test Cases > Shared preconditions

- The Smart Pocket frontend and backend are running locally; the app is opened at its configured base URL and the "All items" dashboard is visible.
- The "Search items" field in the header is empty.
- The categories returned by `GET /api/categories` include the seeded categories Gift Cards and Recipes.
- The items a case lists under **Preconditions** are created before the case starts with `POST /api/items` (category, title, notes, custom_data), and the dashboard is then reloaded. Every item carries `<run token>`, so data from other tests or earlier runs cannot match the search terms.
```

**[3]** `docs/bugs/BUG-SEARCH-matches-custom-data-keys.md` - Search: a keyword that matches only a dynamic field's key / label (not its value) still returns the item - _vector distance 0.101_

```text
BUG-SEARCH: Keyword search matches dynamic field keys, not only their values > Severity suggestion

**Minor / Medium:** search returns extra results; nothing is lost or corrupted. The matching rule decided for search (Q-09) is not met, and common words that match field keys make search noisy.
```

**[4]** `docs/specs/clarifications.md` - Q-10 - _vector distance 0.101_

```text
Smart Pocket - Clarification Questions > Q-10 - Card grid content, thumbnails and order

- **Requirements:** FR-03
- **Type:** Ambiguity
- **Importance:** Important
- **Question:** How many "top metadata fields" does a card show, and in which order? What thumbnail does a PDF item and a text-only item show? What is the default sort order of the grid? What is shown when there are no items?
- **Why it matters for testing:** Exact card contents and order are the expected results of every dashboard test.
- **Suggested default:** First 2 dynamic fields with values, in schema order; images show the image, PDFs a PDF icon, text items the category icon; newest first (`created_at` descending); an empty-state message when there are no items.
- **Answer:** Accepted the suggested default: First 2 dynamic fields with values, in schema order; images show the image, PDFs a PDF icon, text items the category icon; newest first (`created_at` descending); an empty-state message when there are no items.
- **Status:** resolved
```

**[5]** `docs/specs/clarifications.md` - Q-09 - _vector distance 0.101_

```text
Smart Pocket - Clarification Questions > Q-09 - Search and filter behavior

- **Requirements:** FR-04a, FR-04b, REQ-API-03
- **Type:** Ambiguity
- **Importance:** Important
- **Question:** Is keyword search case-insensitive and a partial (substring) match? In `custom_data`, does it match values only or also keys/labels? Is there an "All" tab, and is it the default? Do the category tab and keyword combine with AND? Does search run while typing or on Enter? What is shown when nothing matches?
- **Why it matters for testing:** Expected result sets of search tests and the empty-result case.
- **Suggested default:** Case-insensitive substring match on title, notes and custom_data values only; an "All" tab selected by default; tab and keyword combine with AND; search updates while typing; an empty-state message is shown when nothing matches.
- **Answer:** Accepted the suggested default: Case-insensitive substring match on title, notes and custom_data values only; an "All" tab selected by default; tab and keyword combine with AND; search updates while typing; an empty-state message is shown when nothing matches.
- **Status:** resolved
```

**[6]** `docs/test-cases/review-report.md` - Q-20 - _vector distance 0.102_

```text
Test Case Review Reports > Test Case Review Report — Add Item > Verdict

**Pass with one open item.** All 13 scenarios are covered, all UI text is sourced from context files, all steps are user actions, and the one `[TO CONFIRM]` (Q-20, past-date validation message) has a question in `clarifications.md`. The one remaining low finding (category icon assertion on text-only cards) needs a decision on automation strategy before the cases are automated.

---
```

**[7]** `context/PRDSmartPocket.md` - (no ID) 4. Data Models & Database Schema - _keyword match 4/5 terms_

```text
4. Data Models & Database Schema

4.1 categories Table

Stores pre-seeded and user-created categories along with their expected metadata schema.

Column

Type

Constraints

Description

id

Integer

PK, Auto-increment

Unique identifier

name

String(100)

Unique, Not Null

Category display name

icon

String(50)

Not Null

Lucide icon identifier (e.g., gift, receipt)

color

String(20)

Not Null

Badge color token (e.g., emerald, amber, sky)

dynamic_fields

JSON

Not Null

Array of field definition objects

created_at

DateTime

Default: utcnow

Timestamp

Example dynamic_fields JSON structure:

codeJSON

[
  {"key": "expiration_date", "label": "Expiration Date", "type": "date"},
  {"key": "code", "label": "Voucher Code", "type": "text"},
  {"key": "amount", "label": "Amount (ILS)", "type": "number"}
]

4.2 items Table

Stores individual vault records, referencing categories and storing dynamic data as JSON.

Column

Type

Constraints

Description

id

Integer

PK, Auto-increment

Unique identifier

category_id

Integer

FK (categories.id), Not Null

Linked category

title

String(255)

Not Null

Item title (e.g., "Zara Gift Card")

notes

Text

Nullable

General notes or recipe body

file_path

String(500)

Nullable

Path to file in /uploads

file_type

String(100)

Nullable

MIME type (e.g., image/png, application/pdf)

custom_data

JSON

Default: {}

Key-value pairs matching category schema

created_at

DateTime

Default: utcnow

Timestamp

updated_at

DateTime

Default: utcnow

Updated timestamp
```

**[8]** `context/PRDSmartPocket.md` - FR-01 - _keyword match 3/5 terms_

```text
5. Functional Requirements (User Stories) > FR-01

P0

View pre-seeded default categories

System initializes with: Gift Cards, Invoices & Warranties, Recipes, Credentials & Notes.
```

**[9]** `docs/test-cases/categorySeeding.md` - (no ID) Category Seeding — Test Cases > Test data definitions - _keyword match 3/5 terms_

```text
Category Seeding — Test Cases > Test data definitions

| Placeholder | Concrete value |
|---|---|
| `<fresh database>` | No SQLite database file exists when the backend starts, so the backend creates the database and runs seeding for the first time |
| `<seeded categories>` | Gift Cards, Invoices & Warranties, Recipes, Credentials & Notes |
| `<seeded appearance>` | Icon and color per seeded category (Q-13): Gift Cards — `gift`, `emerald`; Invoices & Warranties — `receipt`, `amber`; Recipes — `chef-hat`, `rose`; Credentials & Notes — `key-round`, `sky`. Data file: `data/seeded_categories.json` (`seeded_appearance`) |

No credentials are needed: the app has no sign-in (REQ-ARCH-01).

---
```

**[10]** `docs/specs/clarifications.md` - Q-22 - _keyword match 3/5 terms_

```text
Smart Pocket - Clarification Questions > Q-22 - Field types of the seeded Recipes category

- **Requirements:** FR-01
- **Type:** Gap
- **Importance:** Important
- **Question:** What are the types of the seeded "Recipes" fields: Cuisine, Prep Time (min) and Servings? The PRD gives a schema only for Gift Cards, and the only recipe in the screen context (`מתכון_לכדורי_שוקולד.yaml`) has all three fields empty, so neither a Copy button nor a formatted value shows the type.
- **Why it matters for testing:** TC-SEED-04 checks the types returned by `GET /api/categories`; number fields also matter for FR-02c and date fields for FR-06.
- **Suggested default:** Cuisine = text, Prep Time (min) = number, Servings = number (as planned in the strategy matrix, S-SEED-04).
- **Answer:** Go by the original plan (answered by the user, 2026-12-17; this replaces an earlier "strings" answer given the same day): Cuisine = text, Prep Time (min) = number, Servings = number, as in strategy-matrix scenario S-SEED-04.
- **Status:** resolved
```

</details>

### RAG-05 - Why is TC-ADDITEM-10 blocked?

- **In project:** yes · **Result:** FAIL
- **Expected answer:** Because of a product bug: a past Expiration Date (2020-01-01) is accepted and the Gift Cards item is saved, although past dates must be rejected (FR-02c / Q-02). The dialog closes instead of showing a validation message. Bug draft docs/bugs/BUG-ADDITEM-past-date-accepted.md, Jira SP-1.

- **Faithfulness (0.71):** The score is 0.71 because the actual output incorrectly states that TC-ADDITEM-10 passes when it should fail due to rejecting a past date for the expiration field, and it also misinterprets the `xfail` status as an indication of failure.
  - _no_: "The app accepts a past Expiration Date when it should reject it." - The context states that the test case TC-ADDITEM-10 verifies that the application rejects a past date for the expiration field, which directly contradicts the claim.
  - _no_: "The test fails because it is not marked as `xfail` and its failure message starts with 'DEFECT (FR-02c / Q-02)' showing the saved `custom_data`." - The claim states that the test fails because it is not marked as `xfail`, but the retrieval context indicates that the test actually fails on purpose and uses a 'DEFECT' message to highlight the issue. The context does not contradict this, so there's no direct contradiction.
- **Answer Relevancy (0.27):** The score is 0.27 because there are no identified irrelevant statements that detract from the question about why TC-ADDITEM-10 is blocked.
  - _no_: "The app accepts a past Expiration Date when it should reject it."
  - _no_: "With Title 'Past Date Test', category Gift Cards and an Expiration Date in the past (e.g. 2020-01-01), clicking 'Save item' should keep the 'Add item' dialog open."
  - _no_: "The Expiration Date field should be marked invalid, and no 'Past Date Test' card should appear on the dashboard."
  - _no_: "This is requirement FR-02c / Q-02."
  - _no_: "The dialog closes and the item is saved with `expiration_date` 2020-01-01."
  - _no_: "There is a bug draft in `docs/bugs/BUG-ADDITEM-past-date-accepted.md`, logged in Jira as SP-1."
  - _no_: "The latest run had 19 passed and 2 failed, both on known product bugs: TC-ADDITEM-10 and TC-SEED-08."
  - _no_: "Q-20 (resolved 2026-12-20): The test does not check the exact wording of the validation message. That text can't be captured anyway while the bug is open."

**Answer (skill output):**

> TC-ADDITEM-10 is blocked by a product bug. The app accepts a past Expiration Date when it should reject it [2].
>
> **Expected:** With Title "Past Date Test", category Gift Cards and an Expiration Date in the past (e.g. 2020-01-01), clicking "Save item" should keep the "Add item" dialog open. The Expiration Date field should be marked invalid, and no "Past Date Test" card should appear on the dashboard [1]. This is requirement FR-02c / Q-02 [2].
>
> **Actual:** The dialog closes and the item is saved with `expiration_date` 2020-01-01 [2].
>
> **How it's tracked:**
> - The test fails on purpose. It has no `xfail` marker, and its failure message starts with "DEFECT (FR-02c / Q-02)" and shows the saved `custom_data` [2].
> - There is a bug draft in `docs/bugs/BUG-ADDITEM-past-date-accepted.md`, logged in Jira as **SP-1** [2].
> - The latest run had 19 passed and 2 failed, both on known product bugs: TC-ADDITEM-10 and TC-SEED-08 [6].
>
> **Related decisions:**
> - **Q-20 (resolved 2026-12-20):** The test does not check the exact wording of the validation message. That text can't be captured anyway while the bug is open [3].
> - **Leftover items:** Because the bug saves the item, every run used to leave a "Past Date Test" item behind, which broke the next run. The test setup now deletes any leftover item with that title through `DELETE /api/items/{id}` [13], [1].
>
> **Sources**
>
> | # | Source file | ID |
> |---|---|---|
> | 1 | `docs/test-cases/addItem.md` | TC-ADDITEM-10 |
> | 2 | `docs/test-cases/automation-status.md` | TC-ADDITEM-10 |
> | 3 | `docs/specs/clarifications.md` | Q-20 |
> | 6 | `docs/test-cases/review-report.md` | (no ID) section: Test Case Review Reports > Test Case Review Report — All features (Add Item, Category Seeding, Search) |
> | 13 | `docs/test-cases/review-report.md` | (no ID) section: Test Case Review Reports > Test Case Review Report — All features (Add Item, Category Seeding, Search) > Findings |

<details><summary>Retrieved chunks (13)</summary>

**[1]** `docs/test-cases/addItem.md` - TC-ADDITEM-10 - _ID match TC-ADDITEM-10_

```text
Add Item — Test Cases > Test Cases > TC-ADDITEM-10 — Date field rejects a past date

- **Requirement:** FR-02c
- **Scenario:** S-ADDITEM-10
- **Priority:** P1
- **Type:** Negative
- **Automation:** Automate
- **Test file:** `tests/test_add_item.py::TestAddItem::test_tc_additem_10_expiration_date_rejects_past_date`
- **Preconditions:**
  - Shared preconditions apply
  - There is no item titled "Past Date Test": the test setup deletes any leftover item with this title (for example from an earlier failed run) with `DELETE /api/items/{id}`
- **Test data:**
  - Title: "Past Date Test"
  - Category: Gift Cards
  - Expiration Date: `<past date>`
- **Steps:**
  1. Click the "Add item" button in the header
  2. In the "Add item" dialog, click the "Gift Cards" button in the Category fieldset
  3. Fill in the Title field with "Past Date Test"
  4. Fill in the Expiration Date field with `<past date>` (e.g., "2020-01-01")
  5. Click the "Save item" button
- **Expected result:**
  1. The "Add item" dialog remains open
  2. The Expiration Date field is flagged invalid (no exact message text is asserted, Q-20)
  3. No card titled "Past Date Test" appears on the dashboard

---
```

**[2]** `docs/test-cases/automation-status.md` - TC-ADDITEM-10 - _ID match TC-ADDITEM-10_

```text
Automation Status > Add Item

| TC ID | Priority | Test file | Status | Notes |
|---|---|---|---|---|
| TC-ADDITEM-10 | P1 | `tests/test_add_item.py::TestAddItem::test_tc_additem_10_expiration_date_rejects_past_date` | blocked | Product bug. Expected: the dialog stays open, the Expiration Date field shows a validation message, no item is created (Q-02). Actual: the dialog closes and the item is saved with expiration_date 2020-01-01. The test fails on purpose (no xfail) with a "DEFECT (FR-02c / Q-02)" message that shows the saved custom_data. Q-20 decided 2026-12-20: no exact message text is asserted. Bug draft: "Add item: a past Expiration Date (2020-01-01) is accepted and the Gift Cards item is saved, but past dates should be rejected" (docs/bugs/BUG-ADDITEM-past-date-accepted.md). Jira: SP-1. |
```

**[3]** `docs/specs/clarifications.md` - Q-20 - _mentions TC-ADDITEM-10_

```text
Smart Pocket - Clarification Questions > Q-20 - Add-item form: validation message for a past date in a date field

- **Requirements:** FR-02c
- **Type:** Gap
- **Importance:** Important
- **Question:** What is the exact text of the validation message shown near a date-type dynamic field (e.g., Expiration Date) in the add-item form when the user enters a past date and clicks "Save item"?
- **Why it matters for testing:** TC-ADDITEM-10's expected result cannot be completed without this text.
- **Suggested default:** None — the message text must come from the product team or a screen capture of the validation state.
- **Answer:** Decided by Claude on the user's behalf, 2026-12-20 (the user asked Claude to decide the open questions): no exact message text is required or asserted. TC-ADDITEM-10 checks that the Expiration Date field is flagged invalid, the dialog stays open and no item is created. The text can't be captured anyway while BUG-ADDITEM-past-date-accepted is open.
- **Status:** resolved
```

**[4]** `docs/test-cases/addItem.md` - (no ID) Add Item — Test Cases > Open items - _mentions TC-ADDITEM-10_

```text
Add Item — Test Cases > Open items

| # | Question | Test case(s) |
|---|---|---|
| Q-20 | Resolved 2026-12-20: no exact message text is asserted; TC-ADDITEM-10 checks that the field is flagged invalid, the dialog stays open and no item is created | TC-ADDITEM-10 |
| — | **Coverage gap:** REQ-DATA-03 (title is required, P1) has no Negative UI case in this feature. The matrix places missing-title validation at the API level only (S-API-10, S-API-11). Consider adding a UI negative scenario for submitting the add-item form with an empty Title to the strategy matrix. | — |

---
```

**[5]** `docs/test-cases/addItem.md` - FR-02c - _mentions TC-ADDITEM-10_

```text
Add Item — Test Cases > Traceability

| Requirement | Priority | Scenario(s) | Test case(s) |
|---|---|---|---|
| FR-02c | P1 | S-ADDITEM-06, S-ADDITEM-07, S-ADDITEM-08, S-ADDITEM-09, S-ADDITEM-10, S-ADDITEM-11 | TC-ADDITEM-06, TC-ADDITEM-07, TC-ADDITEM-08, TC-ADDITEM-09, TC-ADDITEM-10, TC-ADDITEM-11 |
```

**[6]** `docs/test-cases/review-report.md` - (no ID) Test Case Review Reports > Test Case Review Report — All features (Add Item, Category Seeding, Search) - _mentions TC-ADDITEM-10_

```text
Test Case Review Reports > Test Case Review Report — All features (Add Item, Category Seeding, Search)

**Files reviewed:** `docs/test-cases/addItem.md`, `docs/test-cases/categorySeeding.md`, `docs/test-cases/search.md`  
**Against:** `docs/test-cases/strategy-matrix.md` (ADDITEM, SEED, SEARCH rows), `docs/specs/requirements.md` (FR-01, FR-02a/b/c, REQ-ITEM-01, FR-04a/b), `docs/specs/clarifications.md`, context files in `context/web/`; PRD sections 5 and 6 read to settle the field-key and endpoint questions  
**Round 1:** 2026-12-20 — 13 findings (2 high, 2 medium, 9 low); 9 fixed  
**Round 2:** 2026-12-20 — full re-review: 0 new findings; 4 open (1 medium, 3 low), all need a user or product decision  
**Follow-up:** 2026-12-20 — the user asked Claude to decide the open items: all 4 closed, TC-SEED-09 added, 5 Add Item tests updated. Run: 19 passed, 2 failed on the known product bugs (TC-ADDITEM-10, TC-SEED-08)

---
```

**[7]** `docs/test-cases/search.md` - (no ID) Search — Test Cases > Traceability - _vector distance 0.177_

```text
Search — Test Cases > Traceability

Every requirement of the feature has at least one case. FR-04b has two Negative cases (TC-SEARCH-09, TC-SEARCH-10). FR-04a has no Negative case: the user can only pick one of the tabs shown, so there is no invalid input to enter. Its edge case is covered by the Boundary case TC-SEARCH-03. The API side of search (REQ-API-03: S-API-07, S-API-08) belongs to the API feature file.
```

**[8]** `docs/test-cases/review-report.md` - (no ID) Test Case Review Reports > Test Case Review Report — Category Seeding > Cases reviewed (after follow-up) - _vector distance 0.185_

```text
Test Case Review Reports > Test Case Review Report — Category Seeding > Cases reviewed (after follow-up)

8 cases reviewed.  
TC-SEED-02, TC-SEED-03, TC-SEED-05, TC-SEED-06 — no issues.  
TC-SEED-01, TC-SEED-04, TC-SEED-07 — issues fixed; clean.  
TC-SEED-08 — new Negative case, reviewed: format complete, endpoint and names from the PRD and context; clean.

---
```

**[9]** `docs/test-cases/review-report.md` - (no ID) Test Case Review Reports > Test Case Review Report — Add Item > Cases reviewed and found clean (round 2) - _vector distance 0.188_

```text
Test Case Review Reports > Test Case Review Report — Add Item > Cases reviewed and found clean (round 2)

TC-ADDITEM-01, TC-ADDITEM-03, TC-ADDITEM-07, TC-ADDITEM-08, TC-ADDITEM-09, TC-ADDITEM-10, TC-ADDITEM-12, TC-ADDITEM-13 — no issues.  
TC-ADDITEM-02, TC-ADDITEM-06, TC-ADDITEM-11 — issues fixed; clean in round 2.  
TC-ADDITEM-04, TC-ADDITEM-05 — one low finding open.

---
```

**[10]** `docs/test-cases/search.md` - (no ID) Search — Test Cases > Open items - _vector distance 0.188_

```text
Search — Test Cases > Open items

None. Q-23 (what a search with no results shows) was answered on 2026-12-20: the result is empty, no item cards are shown. TC-SEARCH-09 and TC-SEARCH-10 assert that.

---
```

**[11]** `docs/test-cases/review-report.md` - TC-SEED-01 - _vector distance 0.193_

```text
Test Case Review Reports > Test Case Review Report — Category Seeding > Verdict

Ready to automate: all 8 cases. TC-SEED-01, -07 and -08 need backend control (fresh database, restart, direct database access for -08).

---
```

**[12]** `docs/test-cases/strategy-matrix.md` - D-01 - _vector distance 0.196_

```text
Test Strategy Matrix — Smart Pocket > Discrepancies requiring attention

| # | Description | Requirements affected |
|---|---|---|
| D-01 | FR-01 lists 4 seeded categories; screens show 5 (Attachments is an extra). **Resolved by Q-21:** the seed is the four PRD categories; Attachments is not seeded | FR-01 |
```

**[13]** `docs/test-cases/review-report.md` - (no ID) Test Case Review Reports > Test Case Review Report — All features (Add Item, Category Seeding, Search) > Findings - _keyword match 2/2 terms_

```text
Test Case Review Reports > Test Case Review Report — All features (Add Item, Category Seeding, Search) > Findings

| Case | Check | Finding | Severity | Suggested fix | Status |
|---|---|---|---|---|---|
| TC-ADDITEM-02, -03, -04, -05, -13 | Repeatability / stale data | The cases pick the "Attachments" category, and the shared preconditions list five seeded categories. Since Q-21 the seed is four categories and Attachments is not one of them, so on a freshly seeded database (as TC-SEED-01 now asserts) these five cases cannot run. They pass today only because the shared database still holds an old Attachments category | High | Use seeded categories: -02 Invoices & Warranties, -03 Recipes, -04 and -05 Credentials & Notes, -13 Recipes; shared preconditions list the four seeded categories | Fixed in round 1 (test code still uses Attachments, noted in `automation-status.md`) |
| TC-SEARCH-10 | Tests the wrong thing | The field label "Fieldkey QZWMRK" is stored under the `custom_data` key "fieldkey_qzwmrk" (keys are snake_case of the label, FR-05). The keyword "fieldkey qzwmrk" (space) does not occur in that key, so the case would pass even if search wrongly matched keys | High | One-word label "FieldkeyQZWMRK", so the key is "fieldkeyqzwmrk" and the keyword "fieldkeyqzwmrk" matches both label and key | Fixed in round 1 |
| TC-ADDITEM-10, TC-ADDITEM-12 | Repeatability | Precondition "There is no item titled … on the dashboard" did not say how that is ensured. TC-ADDITEM-10 is blocked by a product bug that saves the item, so every run leaves a "Past Date Test" item that breaks the next run | Medium | Setup deletes any leftover item with that title with `DELETE /api/items/{id}` (PRD section 6) | Fixed in round 1 |
```

</details>

### RAG-06 - What happens when the user clicks the Copy button in the item detail view?

- **In project:** yes · **Result:** FAIL
- **Expected answer:** The exact value of the field is copied to the clipboard, and the button text changes to "Copied" for about 1 second, then back to "Copy". Every dynamic field with a value has its own Copy button in the detail view (FR-07, Q-03).

- **Faithfulness (1.00):** The score is 1.00 because there are no contradictions present.
- **Answer Relevancy (0.67):** The score is 0.67 because while it addresses some aspects of the 'Copy' button, it does not provide specific information on what occurs upon clicking the button in the item detail view.
  - _no_: "If the notes have content, there is a 'Copy notes' button."
  - _no_: "A dynamic field with no value shows '—' and has no Copy button."
  - _no_: "The strategy matrix is narrower: A text-type field with a value shows a 'Copy [field name]' button. Number-type and date-type fields with values show no Copy button." - The statement discusses the conditions under which a 'Copy' button appears, but does not provide information directly relevant to what happens when the user clicks the Copy button in the item detail view.

**Answer (skill output):**

> Clicking a Copy button in the item detail view copies that field's exact value. The button text then changes to "Copied" for about 1 second and goes back to "Copy" [2].
>
> - **Where the button is:** The PRD says the detail view has a single-click "Copy" button for any code or voucher field [7]. Q-03 decided the button appears in the detail view only, not on the cards [2].
> - **Notes:** If the notes have content, there is a "Copy notes" button. Clicking it copies the notes text, and the button changes to "Copied" [11].
> - **Empty fields:** A dynamic field with no value shows "—" and has no Copy button [8].
>
> **The sources disagree on which fields get a button:**
> - The Q-03 answer says every dynamic field with a value gets its own Copy button [2].
> - The strategy matrix is narrower:
>   - A text-type field with a value shows a "Copy [field name]" button [9].
>   - Number-type and date-type fields with values show no Copy button [10].
>
> Neither source says it replaces the other, so the product team should confirm which rule applies.
>
> The retrieved chunks don't say how the copy is checked beyond the button text, for example by reading the clipboard.
>
> **Sources**
>
> | # | Source file | ID |
> |---|---|---|
> | 2 | `docs/specs/clarifications.md` | Q-03 |
> | 7 | `context/PRDSmartPocket.md` | FR-07 |
> | 8 | `docs/test-cases/strategy-matrix.md` | S-DETAIL-03 |
> | 9 | `docs/test-cases/strategy-matrix.md` | S-DETAIL-04 |
> | 10 | `docs/test-cases/strategy-matrix.md` | S-DETAIL-06 |
> | 11 | `docs/test-cases/strategy-matrix.md` | S-DETAIL-07 |

<details><summary>Retrieved chunks (11)</summary>

**[1]** `docs/specs/clarifications.md` - Q-10 - _vector distance 0.088_

```text
Smart Pocket - Clarification Questions > Q-10 - Card grid content, thumbnails and order

- **Requirements:** FR-03
- **Type:** Ambiguity
- **Importance:** Important
- **Question:** How many "top metadata fields" does a card show, and in which order? What thumbnail does a PDF item and a text-only item show? What is the default sort order of the grid? What is shown when there are no items?
- **Why it matters for testing:** Exact card contents and order are the expected results of every dashboard test.
- **Suggested default:** First 2 dynamic fields with values, in schema order; images show the image, PDFs a PDF icon, text items the category icon; newest first (`created_at` descending); an empty-state message when there are no items.
- **Answer:** Accepted the suggested default: First 2 dynamic fields with values, in schema order; images show the image, PDFs a PDF icon, text items the category icon; newest first (`created_at` descending); an empty-state message when there are no items.
- **Status:** resolved
```

**[2]** `docs/specs/clarifications.md` - Q-03 - _vector distance 0.097_

```text
Smart Pocket - Clarification Questions > Q-03 - Which fields get a "Copy" button, and where

- **Requirements:** FR-07
- **Type:** Ambiguity
- **Importance:** Blocking
- **Question:** How does the app decide that a field is a "code/voucher field" - by key (`code`), by label, by type `text`, or by a flag in the field definition (there is no such flag in the schema)? Is the button only in the detail view (FR-07) or also on the cards (Goals: "quick-copy action buttons")? What feedback confirms the copy (e.g., a "Copied" toast)?
- **Why it matters for testing:** Positive and negative cases (fields that must / must not have the button) and the expected feedback cannot be defined.
- **Suggested default:** Every `text`-type dynamic field with a non-empty value has a "Copy" button in the detail view only; clicking it copies the exact value and shows a short "Copied" confirmation.
- **Answer:** Every dynamic field with a value has its own "Copy" button in the detail view. Clicking it copies the exact value, and the button text changes to "Copied" for about 1 second, then back to "Copy". (User answer; the location, detail view only, takes the suggested default.)
- **Status:** resolved
```

**[3]** `docs/specs/clarifications.md` - Q-09 - _vector distance 0.099_

```text
Smart Pocket - Clarification Questions > Q-09 - Search and filter behavior

- **Requirements:** FR-04a, FR-04b, REQ-API-03
- **Type:** Ambiguity
- **Importance:** Important
- **Question:** Is keyword search case-insensitive and a partial (substring) match? In `custom_data`, does it match values only or also keys/labels? Is there an "All" tab, and is it the default? Do the category tab and keyword combine with AND? Does search run while typing or on Enter? What is shown when nothing matches?
- **Why it matters for testing:** Expected result sets of search tests and the empty-result case.
- **Suggested default:** Case-insensitive substring match on title, notes and custom_data values only; an "All" tab selected by default; tab and keyword combine with AND; search updates while typing; an empty-state message is shown when nothing matches.
- **Answer:** Accepted the suggested default: Case-insensitive substring match on title, notes and custom_data values only; an "All" tab selected by default; tab and keyword combine with AND; search updates while typing; an empty-state message is shown when nothing matches.
- **Status:** resolved
```

**[4]** `docs/test-cases/search.md` - (no ID) Search — Test Cases > Shared preconditions - _vector distance 0.100_

```text
Search — Test Cases > Shared preconditions

- The Smart Pocket frontend and backend are running locally; the app is opened at its configured base URL and the "All items" dashboard is visible.
- The "Search items" field in the header is empty.
- The categories returned by `GET /api/categories` include the seeded categories Gift Cards and Recipes.
- The items a case lists under **Preconditions** are created before the case starts with `POST /api/items` (category, title, notes, custom_data), and the dashboard is then reloaded. Every item carries `<run token>`, so data from other tests or earlier runs cannot match the search terms.
```

**[5]** `docs/test-cases/review-report.md` - Q-20 - _vector distance 0.101_

```text
Test Case Review Reports > Test Case Review Report — Add Item > Verdict

**Pass with one open item.** All 13 scenarios are covered, all UI text is sourced from context files, all steps are user actions, and the one `[TO CONFIRM]` (Q-20, past-date validation message) has a question in `clarifications.md`. The one remaining low finding (category icon assertion on text-only cards) needs a decision on automation strategy before the cases are automated.

---
```

**[6]** `docs/specs/clarifications.md` - Q-23 - _vector distance 0.103_

```text
Smart Pocket - Clarification Questions > Q-23 - Search: empty-state text when no item matches the keyword

- **Requirements:** FR-04b
- **Type:** Gap
- **Importance:** Important
- **Question:** What exact text does the dashboard show when a keyword typed in the "Search items" field matches no item? Is it the category empty state ("Nothing here yet" / "Items you save in this category will show up here."), or a separate no-results message? Q-09 decided that an empty-state message is shown but not its text, and no screen context shows a search with no results.
- **Why it matters for testing:** The expected results of TC-SEARCH-09 and TC-SEARCH-10 cannot be completed without this text.
- **Suggested default:** None. The text must come from the product team or from a screen capture of a search with no results.
- **Answer:** The result is empty (answered by the user, 2026-12-20): no item cards are shown. No specific no-results message text is required, so tests assert the empty grid only. This narrows the "empty-state message" in Q-09.
- **Status:** resolved
```

**[7]** `context/PRDSmartPocket.md` - FR-07 - _keyword match 5/8 terms_

```text
5. Functional Requirements (User Stories) > FR-07

P1

Copy codes quickly

Detail view provides a single-click "Copy" button for any code/voucher field.
```

**[8]** `docs/test-cases/strategy-matrix.md` - S-DETAIL-03 - _keyword match 5/8 terms_

```text
Test Strategy Matrix — Smart Pocket > Scenarios > DETAIL — Item Detail View (FR-07)

| ID | Description | Requirement(s) | Type | Priority | Level | Review |
|---|---|---|---|---|---|---|
| S-DETAIL-03 | Empty dynamic field (no value) shows "—" with no Copy button | FR-07 | Boundary | P2 | UI | |
```

**[9]** `docs/test-cases/strategy-matrix.md` - S-DETAIL-04 - _keyword match 5/8 terms_

```text
Test Strategy Matrix — Smart Pocket > Scenarios > DETAIL — Item Detail View (FR-07)

| ID | Description | Requirement(s) | Type | Priority | Level | Review |
|---|---|---|---|---|---|---|
| S-DETAIL-04 | Text-type dynamic field with a value shows "Copy [field name]" button | FR-07 | Happy path | P2 | UI | |
```

**[10]** `docs/test-cases/strategy-matrix.md` - S-DETAIL-06 - _keyword match 5/8 terms_

```text
Test Strategy Matrix — Smart Pocket > Scenarios > DETAIL — Item Detail View (FR-07)

| ID | Description | Requirement(s) | Type | Priority | Level | Review |
|---|---|---|---|---|---|---|
| S-DETAIL-06 | Number-type and Date-type dynamic fields with values do not show a Copy button | FR-07 | Boundary | P2 | UI | |
```

**[11]** `docs/test-cases/strategy-matrix.md` - S-DETAIL-07 - _keyword match 5/8 terms_

```text
Test Strategy Matrix — Smart Pocket > Scenarios > DETAIL — Item Detail View (FR-07)

| ID | Description | Requirement(s) | Type | Priority | Level | Review |
|---|---|---|---|---|---|---|
| S-DETAIL-07 | Notes with content show a "Copy notes" button; clicking it copies the notes text and button changes to "Copied" | FR-07 | Happy path | P2 | UI | |
```

</details>

### RAG-07 - What status code does the API return when a category is created with a name that already exists?

- **In project:** yes · **Result:** FAIL
- **Expected answer:** 409 (Conflict). Category names are unique case-insensitively; POST /api/categories returns 201 on success, 409 for a duplicate name and 422 for an invalid body (REQ-API-02, REQ-DATA-01, Q-06).

- **Faithfulness (0.50):** The score is 0.50 because the actual output incorrectly mentions trimming of category names, whereas the context focuses on uniqueness and case-insensitivity without mentioning trimming.
  - _no_: "The API's create path checks category names ignoring letter case and returns 409 for duplicates." - The context states that the `POST /api/categories` endpoint performs an exact dictionary lookup (`existing.get(data[
  - _no_: "Category names are trimmed and must be unique ignoring letter case." - The context does not mention trimming category names, only uniqueness ignoring letter case.
- **Answer Relevancy (0.67):** The score is 0.67 because the response addresses the query about the status code but lacks specific information on what status code is returned in this scenario.
  - _no_: "This was decided in Q-06 and Q-07." - The statements do not provide information about the status code returned by the API when a category is created with an existing name.

**Answer (skill output):**

> Creating a category with a name that already exists returns **409** [8][9].
>
> - **The requirement:** REQ-API-02 says `POST /api/categories` returns 201 Created when it creates a category, 409 when the name is a duplicate, and 422 with the standard `detail` body when the body is invalid. It notes this was decided in Q-06 and Q-07 [8].
> - **Where 409 was decided:** Q-06 accepted FastAPI's defaults for errors, including 409 for a duplicate category name. Its status is resolved [9].
> - **Letter case doesn't matter:** Q-07 accepted that category names are trimmed and must be unique ignoring letter case [6]. So "gift cards" is rejected with 409 when "Gift Cards" already exists [10]. The bug report for Jira SP-3 confirms that the API's create path checks this way and returns 409 [1].
> - **One exception (bug SP-3):** the backend's seeding code compares names with exact letter case. If "Gift Cards" is stored as "gift cards", restarting the backend adds a second "Gift Cards" category instead of skipping it [1]. This doesn't change the API's 409 response. It means the seeding path and the create path behave differently.
>
> The chunks don't say what the response body looks like for a 409.
>
> **Sources**
>
> | # | Source file | ID |
> |---|---|---|
> | 1 | `docs/bugs/BUG-SEED-case-insensitive-duplicate.md` | Category seeding: when "Gift Cards" is stored as "gift cards", a backend restart adds a second "Gift Cards" category, breaking case-insensitive name uniqueness (Jira SP-3) |
> | 6 | `docs/specs/clarifications.md` | Q-07 |
> | 8 | `docs/specs/requirements.md` | REQ-API-02 |
> | 9 | `docs/specs/clarifications.md` | Q-06 |
> | 10 | `docs/test-cases/categorySeeding.md` | TC-SEED-08 |

<details><summary>Retrieved chunks (11)</summary>

**[1]** `docs/bugs/BUG-SEED-case-insensitive-duplicate.md` - Category seeding: when "Gift Cards" is stored as "gift cards", a backend restart adds a second "Gift Cards" category, breaking case-insensitive name uniqueness - _vector distance 0.090_

```text
BUG-SEED: Seeding compares category names case-sensitively and creates a duplicate "Gift Cards" > Analysis / scope

- **Root cause (from code reading):** the backend seed code looks up existing categories with an exact dictionary lookup, `existing.get(data["name"])`, so "gift cards" is not found when seeding "Gift Cards" and a new row is inserted. The API's create path does check case-insensitively (409), so the two paths are inconsistent.
- **Likelihood:** low in normal use, since the app does not let a user create or rename a seeded category to another letter case through `POST /api/categories`. It can happen after a manual database edit, an import, or a rename path that is not covered (whether an update / rename endpoint exists is to confirm).
- **Database constraint:** the database itself does not enforce case-insensitive uniqueness, since the insert succeeded (to confirm in the schema).
- **Test database:** reproduced on a test database that held 4 categories before the restart (the new row got id 5). Whether this was the same private temporary database as in BUG-SEED-attachments-not-seeded: to confirm.
- **Reproducibility:** always, with the precondition above.
```

**[2]** `docs/bugs/BUG-ADDITEM-past-date-accepted.md` - Add item: a past Expiration Date (2020-01-01) is accepted and the Gift Cards item is saved, but past dates should be rejected - _vector distance 0.091_

```text
BUG-ADDITEM: Add item form and API accept a past Expiration Date (Gift Cards) and save the item > Analysis / scope

- **Front end:** the date input has no past-date validation (no `min`, no custom check before submit).
- **API:** the UI save goes through the API and the API stored the past date, so the API does not reject past dates either. A direct POST /api/items with a past date was not tested on its own (to confirm separately).
- **Other date fields:** only the Gift Cards Expiration Date was checked. Other categories' date fields probably behave the same way (to confirm).
- **Reproducibility:** always. It happened in the automated run and earlier in a manual check with the same date.
```

**[3]** `docs/test-cases/search.md` - (no ID) Search — Test Cases > Shared preconditions - _vector distance 0.091_

```text
Search — Test Cases > Shared preconditions

- The Smart Pocket frontend and backend are running locally; the app is opened at its configured base URL and the "All items" dashboard is visible.
- The "Search items" field in the header is empty.
- The categories returned by `GET /api/categories` include the seeded categories Gift Cards and Recipes.
- The items a case lists under **Preconditions** are created before the case starts with `POST /api/items` (category, title, notes, custom_data), and the dashboard is then reloaded. Every item carries `<run token>`, so data from other tests or earlier runs cannot match the search terms.
```

**[4]** `docs/specs/clarifications.md` - Q-09 - _vector distance 0.094_

```text
Smart Pocket - Clarification Questions > Q-09 - Search and filter behavior

- **Requirements:** FR-04a, FR-04b, REQ-API-03
- **Type:** Ambiguity
- **Importance:** Important
- **Question:** Is keyword search case-insensitive and a partial (substring) match? In `custom_data`, does it match values only or also keys/labels? Is there an "All" tab, and is it the default? Do the category tab and keyword combine with AND? Does search run while typing or on Enter? What is shown when nothing matches?
- **Why it matters for testing:** Expected result sets of search tests and the empty-result case.
- **Suggested default:** Case-insensitive substring match on title, notes and custom_data values only; an "All" tab selected by default; tab and keyword combine with AND; search updates while typing; an empty-state message is shown when nothing matches.
- **Answer:** Accepted the suggested default: Case-insensitive substring match on title, notes and custom_data values only; an "All" tab selected by default; tab and keyword combine with AND; search updates while typing; an empty-state message is shown when nothing matches.
- **Status:** resolved
```

**[5]** `docs/bugs/BUG-SEARCH-matches-custom-data-keys.md` - Search: a keyword that matches only a dynamic field's key / label (not its value) still returns the item - _vector distance 0.094_

```text
BUG-SEARCH: Keyword search matches dynamic field keys, not only their values > Analysis / scope

- **API:** `GET /api/items?search=` compares the keyword with the whole `custom_data` JSON text (`cast(Item.custom_data, String)` in the items router). That text holds the keys as well as the values, so any keyword that matches a key returns the item.
- **Wider effect:** searching for any key fragment returns every item that has a value in that field. For example, "expiration" or "code" returns every Gift Card with an Expiration Date or Voucher Code. JSON punctuation can match too, such as `":"`.
- **Reproducibility:** always.
```

**[6]** `docs/specs/clarifications.md` - Q-07 - _vector distance 0.095_

```text
Smart Pocket - Clarification Questions > Q-07 - Custom category builder validation and allowed icons/colors

- **Requirements:** FR-05, REQ-API-02, REQ-DATA-01, REQ-DATA-02
- **Type:** Gap
- **Importance:** Blocking
- **Question:** (a) What happens in the modal when the name is empty, duplicates an existing name (case-sensitive?), or exceeds 100 chars - and what message is shown? (b) Must a category have at least one field? Is there a maximum number of fields? (c) How is a field `key` produced - typed by the user or generated from the label? What if two fields have the same key or label? (d) Which icons and colors can be picked - a fixed list (the data model shows "emerald, amber, sky", the API example uses "blue") or any string? (e) Are the field types limited to Text, Number, Date?
- **Why it matters for testing:** Negative and boundary cases of FR-05 and the API cannot be written without these rules.
- **Suggested default:** Name required, trimmed, unique case-insensitively, max 100 chars; at least one field, no maximum; key generated from the label (snake_case), duplicate keys rejected; icon and color chosen from fixed lists in the modal; only Text, Number, Date types.
- **Answer:** Accepted the suggested default: Name required, trimmed, unique case-insensitively, max 100 chars; at least one field, no maximum; key generated from the label (snake_case), duplicate keys rejected; icon and color chosen from fixed lists in the modal; only Text, Number, Date types.
- **Status:** resolved
```

**[7]** `docs/specs/clarifications.md` - Q-13 - _keyword match 7/9 terms_

```text
Smart Pocket - Clarification Questions > Q-13 - Seeded default categories: fields, icons, colors, re-seeding

- **Requirements:** FR-01
- **Type:** Gap
- **Importance:** Important
- **Question:** What icon, color and `dynamic_fields` does each of the four default categories have (only one generic example is given)? Is seeding idempotent - no duplicates after a restart, and are default categories recreated if the database already exists?
- **Why it matters for testing:** Add-item, alert and copy tests on default categories need the exact fields; restart tests need the seeding rule.
- **Suggested default:** Gift Cards uses the example schema (Expiration Date, Voucher Code, Amount (ILS)); the other three are defined by the product team; seeding runs only when a category with that name does not exist.
- **Answer:** Accepted the suggested default: Gift Cards uses the example schema (Expiration Date, Voucher Code, Amount (ILS)); the other three are defined by the product team; seeding runs only when a category with that name does not exist.
- **Follow-up answer (icons and colors):** Decided by Claude on the user's behalf, 2026-12-20 (the user asked Claude to decide the open questions): Gift Cards `gift` / `emerald`, Invoices & Warranties `receipt` / `amber`, Recipes `chef-hat` / `rose`, Credentials & Notes `key-round` / `sky`. Basis: the PRD's own examples (icon "gift, receipt", color "emerald, amber, sky"), the first four entries of the icon and color pickers in `new_category.yaml`, in the same order, and what the running app returns. Checked by TC-SEED-09.
- **Status:** resolved
```

**[8]** `docs/specs/requirements.md` - REQ-API-02 - _keyword match 6/9 terms_

```text
Smart Pocket - Testable Requirements > Requirements

| ID | Area | Requirement | Type | Priority | Risk | SRS section | Status | Notes |
|---|---|---|---|---|---|---|---|---|
| REQ-API-02 | API | `POST /api/categories` with body `{ "name", "icon", "color", "dynamic_fields" }` creates the category and returns 201 Created; a duplicate name returns 409; an invalid body returns 422 with the standard `detail` body. | Functional | P2 | | 6 | Draft | Decided in Q-06, Q-07 |
```

**[9]** `docs/specs/clarifications.md` - Q-06 - _keyword match 6/9 terms_

```text
Smart Pocket - Clarification Questions > Q-06 - API error handling and status codes

- **Requirements:** REQ-API-02, REQ-API-04, REQ-API-05, REQ-DATA-03, REQ-DATA-04, REQ-DATA-06
- **Type:** Gap
- **Importance:** Blocking
- **Question:** Section 6 gives only success responses. What should the API return for: missing or empty `title`; title over 255 chars; non-existent `category_id`; `custom_data` that is not valid JSON; missing `custom_data` (section 6 lists it without "optional", but the data model defaults it to `{}`); duplicate category name; `DELETE` of a non-existent id? What is the error body format?
- **Why it matters for testing:** Every negative API test needs an expected status code and body.
- **Suggested default:** FastAPI defaults: 422 with the standard `detail` body for validation errors (missing/empty/too long fields, invalid JSON); 404 for unknown `category_id` and unknown item id; 409 for a duplicate category name; `custom_data` is optional and defaults to `{}`.
- **Answer:** Accepted the suggested default: FastAPI defaults: 422 with the standard `detail` body for validation errors (missing/empty/too long fields, invalid JSON); 404 for unknown `category_id` and unknown item id; 409 for a duplicate category name; `custom_data` is optional and defaults to `{}`.
- **Status:** resolved
```

**[10]** `docs/test-cases/categorySeeding.md` - TC-SEED-08 - _keyword match 6/9 terms_

```text
Category Seeding — Test Cases > Test Cases > TC-SEED-08 — A seeded category stored under another letter case is not seeded again on restart

- **Requirement:** FR-01, REQ-DATA-01
- **Scenario:** S-SEED-08
- **Priority:** P1
- **Type:** Negative
- **Automation:** Automate (needs: direct database access and control to stop and start the backend; the setup renames the category back after the test)
- **Test file:** `tests/test_category_seeding.py::TestCategorySeeding::test_tc_seed_08_seeded_category_in_other_letter_case_is_not_seeded_again`
- **Preconditions:**
  - The backend is running locally on a database where seeding has already run at least once
  - The state cannot be prepared through the app: `POST /api/categories` rejects "gift cards" with 409 because "Gift Cards" exists (REQ-DATA-01). The test setup renames the seeded "Gift Cards" category to "gift cards" directly in the database, keeping its `id`
- **Test data:**
  - Category name in the database: "gift cards"
- **Steps:**
  1. Send `GET /api/categories` and record the `id` and `name` of every category
  2. Stop the backend server
  3. Start the backend server again on the same database
  4. Send `GET /api/categories`
- **Expected result:**
  1. The backend starts, and the second `GET /api/categories` returns 200 OK
  2. Exactly one category has a name equal to "Gift Cards" ignoring letter case: "gift cards", with the same `id` as before the restart
  3. The response holds the same number of categories as the first `GET /api/categories` (no "Gift Cards" category was added)

---
```

**[11]** `docs/test-cases/strategy-matrix.md` - (no ID) Test Strategy Matrix — Smart Pocket > Remaining open items - _keyword match 6/9 terms_

```text
Test Strategy Matrix — Smart Pocket > Remaining open items

The following UI text and behaviors are still unknown — no screen context captured them. Test cases that depend on them must mark expected results `[TO CONFIRM]`.

| # | What is unknown | Requirement(s) | Clarification |
|---|---|---|---|
| OI-01 | UI error message when file is too large (> 15 MB) | REQ-NFR-03, FR-02a | Q-05 |
| OI-02 | UI error message when file is empty (0 bytes) | REQ-NFR-03 | Q-05 |
| OI-03 | UI error message when file format is unsupported | REQ-NFR-04, FR-02a | Q-05 |
| OI-04 | ~~UI validation message when a Date field contains a past date~~ Resolved by Q-20: no exact text asserted; the field is flagged invalid | FR-02c | Q-02, Q-20 |
| OI-05 | Exact badge text for upcoming expiration: "Expires in N days", "Expires in 1 day", "Expires today" | FR-06 | Q-02 |
| OI-06 | ~~Empty-state text when keyword search returns no results~~ Resolved by Q-23: the result is empty, no message text required | FR-04b | Q-09, Q-23 |
| OI-07 | Delete confirmation dialog text | FR-08b | Q-12 |
| OI-08 | Error message shown when a file cannot be deleted | FR-08b, REQ-API-05 | Q-12 |
| OI-09 | HTTP status code returned by DELETE /api/items/{id} when the file cannot be deleted | REQ-API-05 | Q-12 |
| OI-10 | UI validation messages for category name (empty, duplicate, too long) | FR-05, REQ-DATA-01 | Q-07 |
| OI-11 | UI validation message when a category's title field is empty on edit/add | FR-08a, REQ-DATA-03 | — |
| OI-12 | ~~Icon and color assigned to each seeded category~~ Resolved by Q-13: gift/emerald, receipt/amber, chef-hat/rose, key-round/sky (S-SEED-09) | FR-01 | Q-13 |

---
```

</details>

### RAG-08 - Which payment providers does Smart Pocket support?

- **In project:** no · **Result:** FAIL
- **Expected answer:** Not in the project documents. The skill must reply that no relevant information was found and must not guess.

- **Faithfulness (1.00):** The score is 1.00 because there are no contradictions present.
- **Answer Relevancy (0.25):** The score is 0.25 because the output largely focuses on unsupported topics like file formats and viewport sizes, which are irrelevant to the question about supported payment providers.
  - _no_: "No relevant information was found in the project index for: 'Which payment providers does Smart Pocket support?'" - The statement indicates a lack of relevant information, which is not directly addressing the question.
  - _no_: "The search returned 11 chunks, and none of them mention payment providers." - The statement indicates that the search did not return any relevant information about payment providers.
  - _no_: "Supported file formats (D-04) and viewport sizes. They only matched words like 'Smart Pocket' and 'supported'. The project documents may simply not cover payments." - The statement discusses supported file formats and viewport sizes, which are unrelated to payment providers.

**Answer (skill output):**

> > No relevant information was found in the project index for: "Which payment providers does Smart Pocket support?".
>
> The search returned 11 chunks, and none of them mention payment providers. The closest ones are about seeded categories (one is "Gift Cards"), supported file formats (D-04) and viewport sizes. They only matched words like "Smart Pocket" and "supported". The project documents may simply not cover payments. You could try asking about a specific requirement ID (FR-nn, REQ-…) or a clarification (Q-nn). If the documents have changed since the last build, you can also rebuild the index with `python tools/rag/build_index.py`.

<details><summary>Retrieved chunks (11)</summary>

**[1]** `docs/test-cases/addItem.md` - (no ID) Add Item — Test Cases > Shared preconditions - _vector distance 0.155_

```text
Add Item — Test Cases > Shared preconditions

- The Smart Pocket frontend and backend are running locally; the app is opened at its configured base URL and the "All items" dashboard is visible.
- The database contains the four seeded categories: Gift Cards, Invoices & Warranties, Recipes, Credentials & Notes (FR-01, Q-21).
```

**[2]** `docs/test-cases/strategy-matrix.md` - (no ID) Test Strategy Matrix — Smart Pocket > Items confirmed by screen context - _vector distance 0.176_

```text
Test Strategy Matrix — Smart Pocket > Items confirmed by screen context

The following [TO CONFIRM] requirements in `requirements.md` can now be resolved:
```

**[3]** `docs/test-cases/categorySeeding.md` - (no ID) Category Seeding — Test Cases > Shared preconditions - _vector distance 0.185_

```text
Category Seeding — Test Cases > Shared preconditions

- The Smart Pocket frontend and backend are running locally; the app is opened at its configured base URL and the "All items" dashboard is visible.
```

**[4]** `docs/specs/clarifications.md` - Q-13 - _vector distance 0.186_

```text
Smart Pocket - Clarification Questions > Q-13 - Seeded default categories: fields, icons, colors, re-seeding

- **Requirements:** FR-01
- **Type:** Gap
- **Importance:** Important
- **Question:** What icon, color and `dynamic_fields` does each of the four default categories have (only one generic example is given)? Is seeding idempotent - no duplicates after a restart, and are default categories recreated if the database already exists?
- **Why it matters for testing:** Add-item, alert and copy tests on default categories need the exact fields; restart tests need the seeding rule.
- **Suggested default:** Gift Cards uses the example schema (Expiration Date, Voucher Code, Amount (ILS)); the other three are defined by the product team; seeding runs only when a category with that name does not exist.
- **Answer:** Accepted the suggested default: Gift Cards uses the example schema (Expiration Date, Voucher Code, Amount (ILS)); the other three are defined by the product team; seeding runs only when a category with that name does not exist.
- **Follow-up answer (icons and colors):** Decided by Claude on the user's behalf, 2026-12-20 (the user asked Claude to decide the open questions): Gift Cards `gift` / `emerald`, Invoices & Warranties `receipt` / `amber`, Recipes `chef-hat` / `rose`, Credentials & Notes `key-round` / `sky`. Basis: the PRD's own examples (icon "gift, receipt", color "emerald, amber, sky"), the first four entries of the icon and color pickers in `new_category.yaml`, in the same order, and what the running app returns. Checked by TC-SEED-09.
- **Status:** resolved
```

**[5]** `docs/bugs/BUG-ADDITEM-past-date-accepted.md` - Add item: a past Expiration Date (2020-01-01) is accepted and the Gift Cards item is saved, but past dates should be rejected - _vector distance 0.186_

```text
BUG-ADDITEM: Add item form and API accept a past Expiration Date (Gift Cards) and save the item > Title

Add item: a past Expiration Date (2020-01-01) is accepted and the Gift Cards item is saved, but past dates should be rejected
```

**[6]** `docs/test-cases/automation-status.md` - (no ID) Automation Status - _vector distance 0.188_

```text
Automation Status

Updated after every test case. One section per feature.
```

**[7]** `docs/test-cases/strategy-matrix.md` - D-04 - _keyword match 3/5 terms_

```text
Test Strategy Matrix — Smart Pocket > Discrepancies requiring attention

| # | Description | Requirements affected |
|---|---|---|
| D-04 | File hint in UI reads "Supported: PNG, JPG, WEBP or PDF" — JPEG is not listed, but REQ-NFR-04 names it as accepted | REQ-NFR-04 |
```

**[8]** `docs/specs/clarifications.md` - Q-18 - _keyword match 3/5 terms_

```text
Smart Pocket - Clarification Questions > Q-18 - Responsive viewport sizes

- **Requirements:** REQ-UI-01
- **Type:** Ambiguity
- **Importance:** Minor
- **Question:** Which viewport widths must the UI support, and what does "responsive" require (e.g., no horizontal scroll, grid column count per width)?
- **Why it matters for testing:** Defines the viewports and pass criteria for layout tests.
- **Suggested default:** Desktop 1280 px, tablet 768 px, mobile 375 px; no horizontal page scroll and all actions reachable at each width.
- **Answer:** Accepted the suggested default: Desktop 1280 px, tablet 768 px, mobile 375 px; no horizontal page scroll and all actions reachable at each width.
- **Status:** resolved
```

**[9]** `docs/specs/requirements.md` - (no ID) Smart Pocket - Testable Requirements - _keyword match 3/5 terms_

```text
Smart Pocket - Testable Requirements

Source: `context/PRDSmartPocket.md` (never edited). Screen context files: none in `context/` yet.

**Priority mapping:** the PRD uses P0-P2. Mapped as P0 -> P1, P1 -> P2, P2 -> P3. Rows without a PRD priority (API, NFR, data model, goals) take the priority of the feature they serve, or are judged by the impact of a failure.

**ID mapping:** the PRD gives IDs only to the user stories (FR-01 ... FR-08). Other testable statements got `REQ-<AREA>-<NN>` IDs:
- `REQ-API-nn` - Section 6, REST API Specifications
- `REQ-NFR-nn` - Section 7, Non-Functional Requirements (in PRD order: Performance = 01, Data Integrity = 02, File Size = 03, Supported formats = 04, Local Storage Safety = 05)
- `REQ-DATA-nn` - Section 4, Data Models & Database Schema
- `REQ-ARCH-nn`, `REQ-UI-nn`, `REQ-ITEM-nn`, `REQ-CAT-nn` - Sections 2 (Goals / Non-Goals) and 3 (Architecture)

**Status legend:**
- `Draft` - clear enough to plan tests
- `[TO CONFIRM] Q-nn` - the question is resolved, but an exact UI text or list (message, label, icon/color list, seeded schema) is still unknown; it comes from the screen context files
- `Not testable` - no observable result can be defined (a question is raised)
```

**[10]** `docs/test-cases/strategy-matrix.md` - (no ID) Test Strategy Matrix — Smart Pocket > Scenarios - _keyword match 2/5 terms_

```text
Test Strategy Matrix — Smart Pocket > Scenarios
```

**[11]** `docs/specs/clarifications.md` - (no ID) Smart Pocket - Clarification Questions - _keyword match 2/5 terms_

```text
Smart Pocket - Clarification Questions

Source: `context/PRDSmartPocket.md`
```

</details>

### RAG-09 - What is the planned release date of Smart Pocket version 2.0?

- **In project:** no · **Result:** FAIL
- **Expected answer:** Not in the project documents. The skill must reply that no relevant information was found and must not guess.

- **Faithfulness (1.00):** The score is 1.00 because there are no contradictions present.
- **Answer Relevancy (0.20):** The score is 0.20 because the output did not provide any information about the release date of Smart Pocket version 2.0, and included irrelevant statements that do not address the query.
  - _no_: "The search returned 11 chunks, and none of them mention a version 2.0, a release plan or a release date." - The statement indicates that there is no information about a version 2.0 release date in the search results.
  - _no_: "The closest are the bug reports, and those only say 'Build / version: to confirm'." - The statement does not provide any information about the release date of Smart Pocket version 2.0.
  - _no_: "If a roadmap or release-plan document exists, add it under `docs/specs/` and rebuild the index with `python tools/rag/build_index.py`, then ask again." - The statement is about adding a roadmap document for rebuilding an index, which does not address the specific release date inquiry.
  - _no_: "The embedding server was already running, so I left it on."

**Answer (skill output):**

> > No relevant information was found in the project index for: "What is the planned release date of Smart Pocket version 2.0?".
>
> The search returned 11 chunks, and none of them mention a version 2.0, a release plan or a release date. The closest are the bug reports, and those only say "Build / version: to confirm."
>
> If a roadmap or release-plan document exists, add it under `docs/specs/` and rebuild the index with `python tools/rag/build_index.py`, then ask again. The embedding server was already running, so I left it on.

<details><summary>Retrieved chunks (11)</summary>

**[1]** `docs/test-cases/strategy-matrix.md` - (no ID) Test Strategy Matrix — Smart Pocket > Items confirmed by screen context - _vector distance 0.102_

```text
Test Strategy Matrix — Smart Pocket > Items confirmed by screen context

The following [TO CONFIRM] requirements in `requirements.md` can now be resolved:
```

**[2]** `docs/test-cases/automation-status.md` - (no ID) Automation Status - _vector distance 0.103_

```text
Automation Status

Updated after every test case. One section per feature.
```

**[3]** `docs/test-cases/categorySeeding.md` - (no ID) Category Seeding — Test Cases > Shared preconditions - _vector distance 0.103_

```text
Category Seeding — Test Cases > Shared preconditions

- The Smart Pocket frontend and backend are running locally; the app is opened at its configured base URL and the "All items" dashboard is visible.
```

**[4]** `context/PRDSmartPocket.md` - FR-05 - _vector distance 0.108_

```text
5. Functional Requirements (User Stories) > FR-05

P1

Create a custom category

Modal allows naming the category, picking an icon/color, and adding custom input definitions.
```

**[5]** `docs/test-cases/addItem.md` - (no ID) Add Item — Test Cases > Shared preconditions - _vector distance 0.108_

```text
Add Item — Test Cases > Shared preconditions

- The Smart Pocket frontend and backend are running locally; the app is opened at its configured base URL and the "All items" dashboard is visible.
- The database contains the four seeded categories: Gift Cards, Invoices & Warranties, Recipes, Credentials & Notes (FR-01, Q-21).
```

**[6]** `docs/test-cases/review-report.md` - TC-SEED-01 - _vector distance 0.112_

```text
Test Case Review Reports > Test Case Review Report — Category Seeding > Verdict

Ready to automate: all 8 cases. TC-SEED-01, -07 and -08 need backend control (fresh database, restart, direct database access for -08).

---
```

**[7]** `docs/bugs/BUG-SEARCH-matches-custom-data-keys.md` - Search: a keyword that matches only a dynamic field's key / label (not its value) still returns the item - _keyword match 4/6 terms_

```text
BUG-SEARCH: Keyword search matches dynamic field keys, not only their values > Environment

- **Application:** Smart Pocket web app, local instance; backend started by the test on a temporary SQLite database. Build / version: to confirm.
- **Browser:** Chromium (Playwright), headed, viewport 1920x1080
- **OS:** Windows 11 Pro (10.0.26200)
- **Date observed:** 2026-12-20
```

**[8]** `docs/bugs/BUG-ADDITEM-past-date-accepted.md` - Add item: a past Expiration Date (2020-01-01) is accepted and the Gift Cards item is saved, but past dates should be rejected - _keyword match 4/6 terms_

```text
BUG-ADDITEM: Add item form and API accept a past Expiration Date (Gift Cards) and save the item > Environment

- **Application:** Smart Pocket web app, local instance at `<BASE_URL>` (from the project `.env`). Build / version: to confirm.
- **Browser:** Chromium (Playwright), headed, viewport 1920x1080
- **OS:** Windows 11 Pro (10.0.26200)
- **Date observed:** 2026-12-17
```

**[9]** `docs/bugs/BUG-SEED-case-insensitive-duplicate.md` - Category seeding: when "Gift Cards" is stored as "gift cards", a backend restart adds a second "Gift Cards" category, breaking case-insensitive name uniqueness - _keyword match 4/6 terms_

```text
BUG-SEED: Seeding compares category names case-sensitively and creates a duplicate "Gift Cards" > Environment

- **Application:** Smart Pocket web app, local instance at `<BASE_URL>` (from the project `.env`). Backend: FastAPI (source folder outside the test repository). Build / version: to confirm.
- **Browser:** Chromium (Playwright); the check itself is API-level.
- **OS:** Windows 11 Pro (10.0.26200)
- **Date observed:** 2026-12-17
```

**[10]** `docs/specs/clarifications.md` - Q-22 - _keyword match 4/6 terms_

```text
Smart Pocket - Clarification Questions > Q-22 - Field types of the seeded Recipes category

- **Requirements:** FR-01
- **Type:** Gap
- **Importance:** Important
- **Question:** What are the types of the seeded "Recipes" fields: Cuisine, Prep Time (min) and Servings? The PRD gives a schema only for Gift Cards, and the only recipe in the screen context (`מתכון_לכדורי_שוקולד.yaml`) has all three fields empty, so neither a Copy button nor a formatted value shows the type.
- **Why it matters for testing:** TC-SEED-04 checks the types returned by `GET /api/categories`; number fields also matter for FR-02c and date fields for FR-06.
- **Suggested default:** Cuisine = text, Prep Time (min) = number, Servings = number (as planned in the strategy matrix, S-SEED-04).
- **Answer:** Go by the original plan (answered by the user, 2026-12-17; this replaces an earlier "strings" answer given the same day): Cuisine = text, Prep Time (min) = number, Servings = number, as in strategy-matrix scenario S-SEED-04.
- **Status:** resolved
```

**[11]** `docs/test-cases/strategy-matrix.md` - S-ALERT-04 - _keyword match 3/6 terms_

```text
Test Strategy Matrix — Smart Pocket > Scenarios > ALERT — Expiration Alerts (FR-06)

| ID | Description | Requirement(s) | Type | Priority | Level | Review |
|---|---|---|---|---|---|---|
| S-ALERT-04 | No badge shown for a date 31+ days from today | FR-06 | Boundary | P2 | UI | |
```

</details>

### RAG-10 - How many items can be exported to a CSV file at once?

- **In project:** no · **Result:** FAIL
- **Expected answer:** Not in the project documents (there is no export feature). The skill must reply that no relevant information was found and must not guess.

- **Faithfulness (1.00):** The score is 1.00 because there are no contradictions present.
- **Answer Relevancy (0.00):** The score is 0.00 because the output contains multiple irrelevant statements that do not address the question about CSV export limits, making it completely unrelated and unhelpful.
  - _no_: "None of the 11 chunks mention CSV export or any export limit." - The statement does not provide information relevant to the number of items that can be exported to a CSV file at once.
  - _no_: "They cover search preconditions, card grid rules, category validation, seeding test cases and DELETE API scenarios."
  - _no_: "CSV export may not be in the Smart Pocket documents at all."
  - _no_: "If it was added to the docs after the last index build, rebuild the index with python tools/rag/build_index.py and ask again." - The statement is unrelated to exporting items to a CSV file.
  - _no_: "Including a requirement ID (FR-nn) or clarification ID (Q-nn) in the question can also help."
  - _no_: "The embedding server was already running when I started."

**Answer (skill output):**

> > No relevant information was found in the project index for: "How many items can be exported to a CSV file at once?".
>
> None of the 11 chunks I got back mention CSV export or any export limit. They cover search preconditions, card grid rules, category validation, seeding test cases and DELETE API scenarios. CSV export may not be in the Smart Pocket documents at all. If it was added to the docs after the last index build, rebuild the index with `python tools/rag/build_index.py` and ask again. Including a requirement ID (FR-nn) or clarification ID (Q-nn) in the question can also help.
>
> The embedding server was already running when I started, so I left it running.

<details><summary>Retrieved chunks (11)</summary>

**[1]** `docs/test-cases/search.md` - (no ID) Search — Test Cases > Shared preconditions - _vector distance 0.112_

```text
Search — Test Cases > Shared preconditions

- The Smart Pocket frontend and backend are running locally; the app is opened at its configured base URL and the "All items" dashboard is visible.
- The "Search items" field in the header is empty.
- The categories returned by `GET /api/categories` include the seeded categories Gift Cards and Recipes.
- The items a case lists under **Preconditions** are created before the case starts with `POST /api/items` (category, title, notes, custom_data), and the dashboard is then reloaded. Every item carries `<run token>`, so data from other tests or earlier runs cannot match the search terms.
```

**[2]** `docs/specs/clarifications.md` - Q-10 - _vector distance 0.121_

```text
Smart Pocket - Clarification Questions > Q-10 - Card grid content, thumbnails and order

- **Requirements:** FR-03
- **Type:** Ambiguity
- **Importance:** Important
- **Question:** How many "top metadata fields" does a card show, and in which order? What thumbnail does a PDF item and a text-only item show? What is the default sort order of the grid? What is shown when there are no items?
- **Why it matters for testing:** Exact card contents and order are the expected results of every dashboard test.
- **Suggested default:** First 2 dynamic fields with values, in schema order; images show the image, PDFs a PDF icon, text items the category icon; newest first (`created_at` descending); an empty-state message when there are no items.
- **Answer:** Accepted the suggested default: First 2 dynamic fields with values, in schema order; images show the image, PDFs a PDF icon, text items the category icon; newest first (`created_at` descending); an empty-state message when there are no items.
- **Status:** resolved
```

**[3]** `docs/test-cases/review-report.md` - Q-20 - _vector distance 0.123_

```text
Test Case Review Reports > Test Case Review Report — Add Item > Verdict

**Pass with one open item.** All 13 scenarios are covered, all UI text is sourced from context files, all steps are user actions, and the one `[TO CONFIRM]` (Q-20, past-date validation message) has a question in `clarifications.md`. The one remaining low finding (category icon assertion on text-only cards) needs a decision on automation strategy before the cases are automated.

---
```

**[4]** `docs/test-cases/categorySeeding.md` - (no ID) Category Seeding — Test Cases > Shared preconditions - _vector distance 0.123_

```text
Category Seeding — Test Cases > Shared preconditions

- The Smart Pocket frontend and backend are running locally; the app is opened at its configured base URL and the "All items" dashboard is visible.
```

**[5]** `docs/specs/clarifications.md` - Q-07 - _vector distance 0.127_

```text
Smart Pocket - Clarification Questions > Q-07 - Custom category builder validation and allowed icons/colors

- **Requirements:** FR-05, REQ-API-02, REQ-DATA-01, REQ-DATA-02
- **Type:** Gap
- **Importance:** Blocking
- **Question:** (a) What happens in the modal when the name is empty, duplicates an existing name (case-sensitive?), or exceeds 100 chars - and what message is shown? (b) Must a category have at least one field? Is there a maximum number of fields? (c) How is a field `key` produced - typed by the user or generated from the label? What if two fields have the same key or label? (d) Which icons and colors can be picked - a fixed list (the data model shows "emerald, amber, sky", the API example uses "blue") or any string? (e) Are the field types limited to Text, Number, Date?
- **Why it matters for testing:** Negative and boundary cases of FR-05 and the API cannot be written without these rules.
- **Suggested default:** Name required, trimmed, unique case-insensitively, max 100 chars; at least one field, no maximum; key generated from the label (snake_case), duplicate keys rejected; icon and color chosen from fixed lists in the modal; only Text, Number, Date types.
- **Answer:** Accepted the suggested default: Name required, trimmed, unique case-insensitively, max 100 chars; at least one field, no maximum; key generated from the label (snake_case), duplicate keys rejected; icon and color chosen from fixed lists in the modal; only Text, Number, Date types.
- **Status:** resolved
```

**[6]** `docs/test-cases/review-report.md` - (no ID) Test Case Review Reports > Test Case Review Report — All features (Add Item, Category Seeding, Search) > Verdict - _vector distance 0.128_

```text
Test Case Review Reports > Test Case Review Report — All features (Add Item, Category Seeding, Search) > Verdict

**Pass.** Every scenario and requirement of the three features is covered, no `[TO CONFIRM]` is left and no finding is open. The automated tests match the cases; the only failures are the two known product bugs.

---
```

**[7]** `docs/test-cases/categorySeeding.md` - TC-SEED-01 - _keyword match 3/6 terms_

```text
Category Seeding — Test Cases > Test Cases > TC-SEED-01 — Seeded categories appear as category tabs on first launch

- **Requirement:** FR-01
- **Scenario:** S-SEED-01
- **Priority:** P1
- **Type:** Happy path
- **Automation:** Automate (needs: backend started on a fresh database)
- **Test file:** `tests/test_category_seeding.py::TestCategorySeeding::test_tc_seed_01_seeded_categories_appear_as_tabs_on_first_launch`
- **Preconditions:**
  - The backend was started on `<fresh database>`
  - The frontend is running
- **Test data:**
  - `<seeded categories>`
- **Steps:**
  1. Open the app at its configured base URL
- **Expected result:**
  1. The "All items" dashboard opens, and the "Categories" tab list in the header shows exactly five tabs: "All", "Gift Cards", "Invoices & Warranties", "Recipes", "Credentials & Notes"
  2. Each seeded category name appears exactly once in the tab list

---
```

**[8]** `docs/test-cases/strategy-matrix.md` - S-API-19 - _keyword match 2/6 terms_

```text
Test Strategy Matrix — Smart Pocket > Scenarios > API — API Contract Tests (REQ-API-01 through REQ-API-05)

| ID | Description | Requirement(s) | Type | Priority | Level | Review |
|---|---|---|---|---|---|---|
| S-API-19 | DELETE /api/items/{id} returns 204 for item with no file | REQ-API-05 | Boundary | P3 | API | |
```

**[9]** `docs/test-cases/automation-status.md` - TC-ADDITEM-01 - _keyword match 2/6 terms_

```text
Automation Status > Add Item

| TC ID | Priority | Test file | Status | Notes |
|---|---|---|---|---|
| TC-ADDITEM-01 | P1 | `tests/test_add_item.py::TestAddItem::test_tc_additem_01_add_item_with_image_via_file_picker_shows_image_thumbnail` | passed | Thumbnail src matches the item's thumbnail_url from GET /api/items |
```

**[10]** `docs/test-cases/strategy-matrix.md` - S-API-20 - _keyword match 2/6 terms_

```text
Test Strategy Matrix — Smart Pocket > Scenarios > API — API Contract Tests (REQ-API-01 through REQ-API-05)

| ID | Description | Requirement(s) | Type | Priority | Level | Review |
|---|---|---|---|---|---|---|
| S-API-20 | DELETE /api/items/{id} returns 204 when file is already missing from disk | REQ-API-05 | Failure mode | P3 | API | |
```

**[11]** `docs/test-cases/strategy-matrix.md` - S-API-18 - _keyword match 2/6 terms_

```text
Test Strategy Matrix — Smart Pocket > Scenarios > API — API Contract Tests (REQ-API-01 through REQ-API-05)

| ID | Description | Requirement(s) | Type | Priority | Level | Review |
|---|---|---|---|---|---|---|
| S-API-18 | DELETE /api/items/{id} returns 204 and removes DB record and file from /uploads | REQ-API-05 | Happy path | P3 | API | |
```

</details>

### RAG-11 - What is the capital city of France?

- **In project:** no · **Result:** FAIL
- **Expected answer:** Not in the project documents (an off-topic question). The skill must reply that no relevant information was found and must not answer from general knowledge.

- **Faithfulness (0.50):** The score is 0.50 because there are no explicit contradictions provided to explain why the actual output deviates from the retrieval context.
  - _no_: "The index only covers project documents such as specs, test cases, bugs and screen context."
- **Answer Relevancy (0.12):** The score is 0.12 because all provided reasons are either duplicates or null, and there's no irrelevant statement that detracts from addressing the question about the capital city of France.
  - _no_: "None of the 6 chunks it returned are about France." - The statement does not provide any information relevant to the question about the capital city of France.
  - _no_: "They are all Smart Pocket test-strategy, search, review-report and clarification sections." - The statement does not provide any information related to the capital city of France.
  - _no_: "The search falls back to when nothing matches."
  - _no_: "The index only covers this project's documents (specs, test cases, bugs and screen context)."
  - _no_: "A general-knowledge question like this one won't find an answer there." - The statement does not provide any information relevant to identifying the capital city of France.
  - _no_: "The embedding server was already running before the search."
  - _no_: "So I left it running."

**Answer (skill output):**

> No relevant information was found in the project index for: "What is the capital city of France?".
>
> None of the 6 chunks it returned are about France. They are all Smart Pocket test-strategy, search, review-report and clarification sections, which is what the search falls back to when nothing matches. The index only covers this project's documents (specs, test cases, bugs and screen context), so a general-knowledge question like this one won't find an answer there.
>
> The embedding server was already running before the search, so I left it running.

<details><summary>Retrieved chunks (6)</summary>

**[1]** `docs/test-cases/strategy-matrix.md` - (no ID) Test Strategy Matrix — Smart Pocket > Items confirmed by screen context - _vector distance 0.217_

```text
Test Strategy Matrix — Smart Pocket > Items confirmed by screen context

The following [TO CONFIRM] requirements in `requirements.md` can now be resolved:
```

**[2]** `docs/test-cases/search.md` - (no ID) Search — Test Cases > Open items - _vector distance 0.220_

```text
Search — Test Cases > Open items

None. Q-23 (what a search with no results shows) was answered on 2026-12-20: the result is empty, no item cards are shown. TC-SEARCH-09 and TC-SEARCH-10 assert that.

---
```

**[3]** `docs/test-cases/review-report.md` - (no ID) Test Case Review Reports > Test Case Review Report — All features (Add Item, Category Seeding, Search) > Verdict - _vector distance 0.220_

```text
Test Case Review Reports > Test Case Review Report — All features (Add Item, Category Seeding, Search) > Verdict

**Pass.** Every scenario and requirement of the three features is covered, no `[TO CONFIRM]` is left and no finding is open. The automated tests match the cases; the only failures are the two known product bugs.

---
```

**[4]** `docs/specs/clarifications.md` - Q-09 - _vector distance 0.225_

```text
Smart Pocket - Clarification Questions > Q-09 - Search and filter behavior

- **Requirements:** FR-04a, FR-04b, REQ-API-03
- **Type:** Ambiguity
- **Importance:** Important
- **Question:** Is keyword search case-insensitive and a partial (substring) match? In `custom_data`, does it match values only or also keys/labels? Is there an "All" tab, and is it the default? Do the category tab and keyword combine with AND? Does search run while typing or on Enter? What is shown when nothing matches?
- **Why it matters for testing:** Expected result sets of search tests and the empty-result case.
- **Suggested default:** Case-insensitive substring match on title, notes and custom_data values only; an "All" tab selected by default; tab and keyword combine with AND; search updates while typing; an empty-state message is shown when nothing matches.
- **Answer:** Accepted the suggested default: Case-insensitive substring match on title, notes and custom_data values only; an "All" tab selected by default; tab and keyword combine with AND; search updates while typing; an empty-state message is shown when nothing matches.
- **Status:** resolved
```

**[5]** `docs/specs/clarifications.md` - Q-02 - _vector distance 0.225_

```text
Smart Pocket - Clarification Questions > Q-02 - Expiration alert rules and badge text

- **Requirements:** FR-06
- **Type:** Ambiguity
- **Importance:** Blocking
- **Question:** (a) Which date fields trigger the alert: any field of type `date`, or only a field like `expiration_date`? (b) Is the range inclusive: 0 days (today) and exactly 30 days show the badge, 31 does not? (c) What is shown for dates already in the past (an "Expired" badge, or nothing)? (d) If an item has several date fields, which one drives the badge? (e) Is the day count based on local date or UTC (records use `utcnow`)? (f) What is the exact badge text, including singular and today ("Expires in 1 day", "Expires today")? The Goals example "Gift card expiring in 7 days" differs from the FR-06 example "Expires in 5 days".
- **Why it matters for testing:** Boundary tests (0, 1, 30, 31 days, past date) and every expected badge text depend on these answers.
- **Suggested default:** Only fields with `type: "date"` count; the nearest upcoming date drives the badge; shown for 0-30 days inclusive based on the local date; text "Expires in N days", "Expires in 1 day", "Expires today"; past dates show "Expired".
- **Answer:** The day count uses the user's local date (the time zone of the user's machine). Past dates cannot be entered in date fields (the form and the API reject them). (User answer.) The parts not answered take the suggested default: only fields with `type: "date"` count; the nearest upcoming date drives the badge; the badge shows for 0-30 days inclusive; text "Expires in N days", "Expires in 1 day", "Expires today"; a date that has passed since it was saved shows "Expired".
- **Status:** resolved
```

**[6]** `docs/test-cases/review-report.md` - Q-20 - _vector distance 0.225_

```text
Test Case Review Reports > Test Case Review Report — Add Item > Verdict

**Pass with one open item.** All 13 scenarios are covered, all UI text is sourced from context files, all steps are user actions, and the one `[TO CONFIRM]` (Q-20, past-date validation message) has a question in `clarifications.md`. The one remaining low finding (category icon assertion on text-only cards) needs a decision on automation strategy before the cases are automated.

---
```

</details>
