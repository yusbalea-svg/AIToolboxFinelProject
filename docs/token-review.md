# Token Usage Review

- **Date:** 2026-12-20
- **Scope:** every file that Claude Code loads into a conversation, either automatically or because a skill, agent or rule tells it to read the file.
- **Status:** report only. Nothing has been changed yet.

## How the numbers were measured

Sizes are file bytes converted to tokens: prose ÷ 4, and tables, YAML and JSON ÷ 3.5 because they use more tokens per byte. Expect ±20%. "Per conversation" means the cost is paid again in every new session or subagent.

## 1. Summary

| Load type | What | Approx. tokens |
|---|---|---|
| **Always loaded** (every conversation and every subagent) | `CLAUDE.md`, 4 rules with no path filter, 16 skill descriptions, 7 agent descriptions | **~2,900** |
| **Path-triggered** (loaded when a matching file is touched) | `pom-standard-layers.md`, `test-case-document-conventions.md` | ~1,700 |
| **Skill bodies** (loaded when a skill runs) | 16 `SKILL.md` files | ~13,000 in total; 400–1,800 each |
| **Docs that skills tell Claude to read** | `docs/specs/*`, `docs/test-cases/*` | ~40,000 in total |
| **Context files** | `context/web/*.yaml` (25 files), `context/PRDSmartPocket.md` | ~25,000 in total |
| **Not meant to be read, but found by searches** | `docs/eval/rag-report.md`, `docs/eval/rag-results.json` | **~88,000** |

The always-loaded set is small. Most of the cost comes from **what skills read in full**: a single `spec-to-test-cases` run reads 5 skill bodies, the conventions rule, `requirements.md`, `clarifications.md`, `strategy-matrix.md` and `review-report.md`. That is **~30,000 tokens before any test case is written**. The biggest risk is `docs/eval/`, where one broad Grep or Read can add 35,000–50,000 tokens.

## 2. Biggest sources, ranked

| # | Source | Bytes | ~Tokens | When it loads | Main fix |
|---|---|---|---|---|---|
| 1 | `docs/eval/rag-results.json` | 183,547 | 52,000 | Grep over `docs/` or the repo; reading eval results | Move out of `docs/`, block Read |
| 2 | `docs/eval/rag-report.md` | 142,317 | 36,000 | Same as above | Split summary from appendix |
| 3 | `context/web/*.yaml` (25 files) | 81,558 | 23,300 | Page objects, test cases, test writing | Remove duplicates, add index, strip empty nodes |
| 4 | `docs/test-cases/strategy-matrix.md` | 29,330 | 8,400 | plan-test-strategy, write-test-cases, spec-to-test-cases, review-test-cases | Split per area |
| 5 | `docs/specs/clarifications.md` | 28,376 | 7,100 | analyze-srs, plan-test-strategy, write-test-cases, spec-to-test-cases | Archive resolved questions |
| 6 | `docs/test-cases/addItem.md` / `search.md` / `categorySeeding.md` | 41,529 | 10,400 | write/review/automate-test-cases | Read one case at a time |
| 7 | `docs/test-cases/review-report.md` | 16,424 | 4,100 | review-test-cases, spec-to-test-cases | Keep only the latest report |
| 8 | `docs/specs/requirements.md` | 14,001 | 4,000 | Every spec/test-case skill | Read only the rows in scope |
| 9 | `docs/test-cases/automation-status.md` | 9,207 | 2,600 | automate-test-cases | Fine; read only the feature's rows |
| 10 | Skill bodies: analyze-srs (1,800), plan-test-strategy (1,700), scaffold (1,030), project-search (1,000), review-test-cases (960) | ~26,000 | 6,500 | When the skill runs | Shorten, move reference material to side files |
| 11 | Always loaded: `CLAUDE.md` (900), 4 rules (680), skill descriptions (1,100), agent descriptions (250) | ~11,500 | 2,900 | Every conversation | Add path filters, drop unused skills, remove duplicate text |
| 12 | `test-case-document-conventions.md` | 5,872 | 1,470 | Touching `docs/specs/**` or `docs/test-cases/**`, and every skill that says "read the conventions rule" | Split the format template from the rules |
| 13 | Skill helper scripts (`extract_*.py`, `discover_*.py`) | 10–13 KB each | ~3,000 each | Only if Claude opens them | Tell Claude to run them, not read them |

## 3. Suggestions per source

### 3.1 `docs/eval/` (about 88,000 tokens at risk)

Claude does not load these files automatically. But they are inside `docs/`, so Grep for any requirement or test-case ID (`FR-04`, `TC-SEARCH-10`) returns dozens of matches from them. `rag-results.json` holds the full text of every retrieved chunk, so it repeats the real documents.

- **Move** `rag-results.json` to `tools/eval/results/` and list it in `.gitignore`, or keep it but change `DEFAULT_RESULTS` in `tools/eval/evaluate_project_search.py` (line 71). It is raw data, not documentation.
- **Split** `rag-report.md` into a short `rag-report.md` (run info, metrics, scores table, failures; under 2,000 tokens) and `rag-report-details.md` (full answers and judge verdicts). Change `DEFAULT_REPORT` (line 72) and the writer to match.
- **Block** accidental reads in `.claude/settings.json` with `permissions.deny` entries for `Read(docs/eval/rag-results.json)` and `Read(docs/eval/rag-report-details.md)`. Note that this also blocks reads when someone really wants one.
- **Saving:** up to ~85,000 tokens on any conversation that searches the repo broadly.

### 3.2 Context files in `context/web/` (~23,300 tokens)

- **Duplicates.** The 25 files cover only 16 screens:
  - `edit_item` ×4 (~4,600 tokens; the copies differ in 55–72 lines, mostly the data-driven field values)
  - `home_wi_fi` ×3, `email_password` ×2, `dishwasher_warranty` ×2, `תו_קנייה_שופרסל` ×2, `add_item` ×2
  - **12 files are the same item-detail view** with different sample data: `computer_lenovo`, `zara_gift_card`, `home_wi_fi*`, `email_password*`, `dishwasher_warranty*`, the Hebrew-named files. Together they are ~8,400 tokens.

  Keep one example per screen type: `item_detail.yaml`, plus one variant per category only if its fields really differ. Move the rest to `context/web/_variants/`. Keep them out of the default reading path, but leave them in the RAG index if they are useful there. **Saving: ~11,000 tokens** whenever Claude opens "all screens".
- **Index file.** Add `context/web/INDEX.md` with one line per screen: screen title, file, scope (page or modal) and the 3–5 key test ids. Skills and `CLAUDE.md` then say "open INDEX.md, then only the file you need". The index costs ~400 tokens, much less than opening several YAMLs to find the right one.
- **Empty structure nodes.** About 1,000 of the 3,201 YAML lines are bare `tag: div` / `children:` wrappers with no role, name or id. A post-processing step (or an ATID Studio option, if there is one) that collapses wrappers without role, name or id would cut **~30%** of each file. The parent scoping that `duplicateCount` needs is still kept, because named containers and dialogs stay.
- Fix the 1–3 `duplicateCount` hits in each Hebrew file when the variant is removed.

### 3.3 `docs/test-cases/strategy-matrix.md` (~8,400 tokens)

The matrix has 149 scenarios in 17 areas. A skill working on one feature (for example SEARCH, 15 rows) needs ~10% of it.

- **Split** into `strategy-matrix.md` (header, legend, discrepancies, summary; ~1,500 tokens) and one file per area: `strategy/SEARCH.md`, `strategy/ADDITEM.md`, and so on. Or keep one file and change write-test-cases and review-test-cases to "read the header and then only the `### <AREA>` section". Grep with `-A` or Read with an offset works for that.
- **Move** the "Traceability — Requirement → Scenario(s)" section to its own file. Only traceability-auditor needs it.
- **Saving:** ~6,000–7,000 tokens per write/review run.

### 3.4 `docs/specs/clarifications.md` (~7,100 tokens)

23 of the 24 questions are resolved, and their decisions are already in `requirements.md` (`Decided in Q-nn` in Notes). Skills still read the full question, the default, the reasoning and the answer for every question.

- **Archive** the resolved blocks to `docs/specs/clarifications-archive.md`. Keep in `clarifications.md` only the summary, the open questions (now only Q-24), and a one-line-per-question decisions table (`Q-nn | requirements | decision in one sentence`).
- Change analyze-srs and plan-test-strategy to append new questions to the short file and move them to the archive when resolved.
- For "why was X decided?" questions, use `/project-search Q-nn` (the archive stays indexed).
- **Saving:** ~5,500–6,000 tokens on every run of plan-test-strategy, write-test-cases or spec-to-test-cases.

### 3.5 Test-case files and `automation-status.md` (~13,000 tokens)

- automate-test-cases works one case at a time. Have it Grep for `### TC-<AREA>-<NN>` and read only that block (~300 tokens) instead of the whole feature file (3,000–4,200).
- review-test-cases needs whole files. That is fine, but do not also re-read the matrix in full (see 3.3).
- `automation-status.md`: read only the rows of the feature being worked on.

### 3.6 `docs/test-cases/review-report.md` (~4,100 tokens)

The file collects all past reviews ("Latest review first"). Only the latest one matters for the next step.

- Keep only the latest report in `review-report.md` and move older ones to `docs/test-cases/review-history.md`.
- **Saving:** ~2,500–3,000 tokens per review-test-cases or spec-to-test-cases run.

### 3.7 `docs/specs/requirements.md` (~4,000 tokens)

The file is small enough to read whole once per session. In skills that work on one feature (write-test-cases, automate-test-cases), Grep the requirement IDs in scope instead of reading the whole table. Optionally move the "Not extracted" and "Merged requirements" lists to the end, so a partial read gets the table first.

### 3.8 Skill bodies (~13,000 tokens in total, 400–1,800 each)

- **analyze-srs (1,800) and plan-test-strategy (1,700):** most of the text explains how to think, which the model does not need in full on every run. Keep the steps and the output format. Move the long explanations (merge rules, status values, the "When the user answers" procedure, the techniques list) into `reference.md` next to `SKILL.md`, and point to it with "read reference.md if you need X". **Saving: ~1,500 tokens on each run.**
- **Duplicated conventions:** analyze-srs, plan-test-strategy, write-test-cases and review-test-cases all say "read the test-case document conventions rule" and then repeat parts of it (ID forms, status values, priority). Pick one place: the rule. Remove the repeats from the skills.
- **spec-to-test-cases:** it chains 4 skills, so a full run loads ~5,600 tokens of skill text plus every doc. Run each stage in a subagent (the agents `requirements-analyst`, `test-case-author` and `test-case-reviewer` already exist) so that only each stage's summary comes back to the main conversation.
- **project-search (1,000):** the Sources table example (~250 tokens) can be cut to one row.
- **scaffold-automation-project (1,030):** the project is already set up. The skill only costs tokens when it runs, so leave it as it is.
- **Helper scripts (10–13 KB, ~3,000 tokens each):** add one line to each extraction or discovery `SKILL.md`: "Run the script; do not open it unless it fails."

### 3.9 Always loaded: `CLAUDE.md` and the 4 rules without a path filter (~1,600 tokens)

- **Add `paths:` frontmatter** to `assertion-quality.md`, `locator-strategy.md` and `no-hard-waits.md`: `['**/tests/**', '**/pages/**', '**/conftest.py']`. These rules only matter for test code. Conversations about specs, test-case documents, RAG or eval then skip them. **Saving: ~500 tokens on those conversations.**
- `test-data-and-secrets.md` covers all code. Keep it global, or scope it to `['**/*.py', 'data/**', '.env*']`.
- **`CLAUDE.md`** (~900 tokens):
  - "Independent Tests Setup & State Healing" (~330 tokens) is only about `conftest.py` and tests. Move it to a path-scoped rule, for example `.claude/rules/test-setup.md` with `paths: ['**/conftest.py', '**/tests/**']`.
  - "Configuration and secrets" repeats `test-data-and-secrets.md`. "Working rules for the assistant" repeats the rule names. Cut both to one line each.
  - **Stale fact:** "Key files: `pages/login_page.py`". That file does not exist; the page objects are `base_page.py`, `dashboard_page.py` and `add_item_page.py`. Fix it so Claude does not go looking for it.
  - Add one line on how to look things up cheaply: "For questions about requirements, decisions, test cases or bugs, use `/project-search` before opening whole documents. Use `context/web/INDEX.md` to find screen files."
  - **Saving:** ~400 tokens in every conversation.

### 3.10 Always loaded: skill and agent descriptions (~1,350 tokens)

- The project's domain is **Web UI**, but 4 skills are for other domains: `discover-mobile-screens`, `extract-mobile-screen`, `extract-api-spec` and `extract-database-schema` (~320 tokens of descriptions). Either add `disable-model-invocation: true` to their frontmatter, which keeps them available as slash commands without listing them for the model, or move them out of `.claude/skills/` until they are needed. Check first that plan-test-strategy does not need to call them automatically; it lists them as extraction options.
- Descriptions of 300+ characters (project-search 367, extract-database-schema 347, extract-web-screen 337) can be shortened to the trigger sentence. **Saving: ~150 tokens.**
- Agent descriptions (~250 tokens) are already short. No change.

### 3.11 Path-triggered: `test-case-document-conventions.md` (~1,470 tokens)

This rule loads whenever any file in `docs/specs/` or `docs/test-cases/` is touched, including a one-line status update.

- Split it: keep IDs, priority and "Where things live" in the rule (~600 tokens). Move the full test-case template and the feature-file layout into `write-test-cases/template.md`, which write-test-cases and review-test-cases read when they need it.
- **Saving:** ~850 tokens on every docs edit that is not test-case writing.

## 4. Where `/project-search` can replace reading whole files

The RAG index already covers `docs/specs/`, `docs/test-cases/`, `docs/bugs/` and `context/`. One query returns at most 11 chunks of up to ~1,800 characters each (`--k 6` plus `--keyword-k 5`), so **~2,000–5,000 tokens**, compared with 7,000–8,400 for reading one large document.

| Question type | Today | With project-search |
|---|---|---|
| "What was decided about X / Q-nn?" | Read `clarifications.md` (7,100) | `/project-search Q-nn` (~2,000–3,000) |
| "Which scenarios cover FR-04b?" | Read `strategy-matrix.md` (8,400) | `/project-search FR-04b scenarios` |
| "What does TC-SEARCH-10 check / is it automated?" | Read `search.md` + `automation-status.md` (5,800) | One query |
| "Is there a known bug for past dates?" | Open the `docs/bugs/` files | One query |
| "Which screen has the Edit button?" | Open several YAMLs | One query, then open one file |

**Limits, so it is not overused:**

- Use it for **lookups and questions**, not for **writing**. write-test-cases and review-test-cases need exact, complete text (all rows of a scope, exact UI strings), and the skill forbids filling gaps from other files. For writing, use targeted Grep and section reads (3.3–3.5).
- The index is only as fresh as the last `build_index.py` run (10–15 minutes). After a docs change, a search can return old text. Rebuild after each larger docs change, or note the build date in answers.
- Vector relevance from `deepseek-r1:1.5b` is weak (the skill says so itself). Queries that include an ID (`FR-nn`, `TC-…`, `Q-nn`) work best because of the keyword match.
- Each use has a fixed cost: checking or starting the embedding server, plus the skill body (~1,000 tokens). It pays off only when it replaces reading a document of more than ~4,000 tokens.

## 5. Suggested order of changes

| Step | Change | Effort | Saving |
|---|---|---|---|
| 1 | Move or split `docs/eval/` outputs and add deny rules (3.1) | Small | Up to ~85,000 per broad search |
| 2 | Remove duplicate context YAMLs and add `INDEX.md` (3.2) | Small | ~11,000 per "read all screens" |
| 3 | Archive resolved clarifications; keep only the latest review report (3.4, 3.6) | Small | ~8,500 per spec/test-case run |
| 4 | Split the strategy matrix per area (3.3) | Medium | ~6,500 per write/review run |
| 5 | Add path filters to rules, trim `CLAUDE.md`, fix the stale `login_page.py` reference (3.9) | Small | ~400–900 per conversation |
| 6 | Hide unused mobile/API/DB skills; shorten long descriptions (3.10) | Small | ~450 per conversation |
| 7 | Shorten analyze-srs and plan-test-strategy; split the conventions rule (3.8, 3.11) | Medium | ~1,500–2,500 per run |
| 8 | Strip empty YAML wrappers (3.2) | Medium (needs a script, re-check locators) | ~30% of each context file |

Steps 1–3 and 5 are mostly moving files and changing frontmatter. They carry little risk and give most of the saving.
