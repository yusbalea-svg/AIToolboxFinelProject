---
name: 'extract-api-spec'
description: 'Find and save a REST API''s OpenAPI / Swagger spec (endpoints, schemas, auth) into a context file, using the local ATID Studio app. Use before writing API or contract tests when the project has no spec file yet.'
script: 'extract_api_spec.py'
---

# Extract API Spec

Finds the OpenAPI / Swagger spec of a REST API (ATID Studio tries the usual locations such as `/openapi.json`, `/swagger.json`, `/v3/api-docs`) and saves it as a context file.

## When to use
Before writing API, contract or authorization tests, when `context/**/api/` has no spec for this API (or it is outdated).

## Command
```
python .claude/skills/extract-api-spec/extract_api_spec.py --url <API_BASE_URL>
```
- `--url`: the API base URL, or the spec URL itself if you know it.
- `--output-dir <folder>`, `--format yaml|json`.

If no spec is found, ask the student where the API documentation is (Swagger UI page, a spec file in the backend repo) instead of guessing endpoints.

## Where the files go
Run the command from the project root. Files are saved under the project's `context/` folder (the script prints the exact path). If the project keeps one context folder per app version (`context/Ver<N>/`), pass `--output-dir context/Ver<N>`.

## After it runs
Read the saved spec for paths, methods, request / response schemas, status codes and the security scheme. It is the source of truth for API tests.

## If it fails
The script prints a plain-language `ERROR:` line and exits non-zero. Do not show a stack trace or guess a fix:
- **ATID Studio is not running / not logged in / too old:** tell the student exactly what the message says (usually: open ATID Studio with `run_studio.bat` and log in in the browser). Do not try to start ATID Studio or log in yourself, and do not retry in a loop.
- Any other error: relay the message and ask the student how to continue.
