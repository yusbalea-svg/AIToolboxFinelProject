---
name: 'extract-database-schema'
description: 'Extract a database schema (tables, columns, types, keys, indexes, a few masked sample rows) into a context file, using the local ATID Studio app. Supports SQLite, MySQL/MariaDB, SQL Server, PostgreSQL and Oracle; connection details come from the project''s .env.'
script: 'extract_database_schema.py'
---

# Extract Database Schema

Saves the schema of the app's database as an ATID Studio context file: tables and views, columns, types, primary / foreign keys, indexes, and a few sample rows (sensitive columns masked).

## When to use
Before writing DB checks (data really saved, cascades, constraints) or test data, when `context/**/database/` has no schema file or it is outdated.

## Connection details: only from `.env`
The script reads the connection from the project's `.env` file. Never put a host, user or password in the command, in chat, in code or in this skill. If a value is missing, the script says which one; ask the student to add it to `.env` (and make sure `.env` is in `.gitignore`):
```
DB_TYPE=sqlite            # sqlite | mysql | mssql | postgresql | oracle
DB_PATH=data/app.db       # SQLite only
DB_HOST=localhost         # server databases
DB_PORT=3306
DB_NAME=shop              # Oracle: the service name
DB_USER=...
DB_PASSWORD=...
DB_SCHEMA=                # optional (default: dbo / public / the user / the database)
```

## Command
```
python .claude/skills/extract-database-schema/extract_database_schema.py
```
- `--no-samples`: do not read any rows (use for production-like data).
- `--samples <n>`: sample rows per table (default 3).
- `--exclude t1,t2`: skip tables. `--mask col1,col2`: mask more columns (passwords, tokens, card numbers etc. are always masked).
- `--output-dir <folder>`, `--format yaml|json`.

## Where the files go
Run the command from the project root. Files are saved under the project's `context/` folder (the script prints the exact path). If the project keeps one context folder per app version (`context/Ver<N>/`), pass `--output-dir context/Ver<N>`.

## After it runs
Read the saved file for table and column names, types, keys and constraints before writing queries or DB assertions. Do not copy sample rows into tests as expected data.

## If it fails
The script prints a plain-language `ERROR:` line and exits non-zero. Do not show a stack trace or guess a fix:
- **ATID Studio is not running / not logged in / too old:** tell the student exactly what the message says (usually: open ATID Studio with `run_studio.bat` and log in in the browser). Do not try to start ATID Studio or log in yourself, and do not retry in a loop.
- Any other error: relay the message and ask the student how to continue.
