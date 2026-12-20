---
name: 'project-search'
description: 'Answer a question about the Smart Pocket project (requirements, clarifications, test cases, automation status, bugs, screens) by searching the local RAG index, using only the retrieved chunks and citing the source file and ID of each chunk used. Says so when nothing relevant is found, never guesses.'
argument-hint: '<question>'
---

# Project Search

Use this skill when the user asks a question about the project documents and wants it answered from the RAG index (`/project-search <question>`). The index covers `docs/specs/`, `docs/test-cases/`, `docs/bugs/` and `context/` (see `tools/rag/README.md`).

The question is the skill argument. If there is none, ask the user for the question and stop.

## Steps

1. **Embedding server.** Check whether the embedding server answers:
   `curl -s --max-time 3 http://127.0.0.1:11435/api/version`
   - If it answers, use it and do not stop it at the end.
   - If not, start it (PowerShell, project root): `.\tools\rag\start_embedding_server.ps1`. Note the process id it prints; you started it, so stop it in step 5.
2. **Search.** Run from the project root, quoting the question exactly as the user wrote it:
   `.venv/Scripts/python.exe tools/rag/query_index.py "<question>"`
   - Exit code 1 (no index, or Ollama error): report the error line and the fix it prints (for example `python tools/rag/build_index.py`). Do not answer from other sources.
   - Exit code 2 (`NO_RESULTS`): go to step 4, "nothing relevant".
3. **Judge relevance.** Read every retrieved chunk. A chunk is relevant only if its text states something that answers the question or part of it. Ignore how it was retrieved:
   - Vector distances from `deepseek-r1:1.5b` do not show relevance. Off-topic questions still return the nearest chunks, so a low distance proves nothing.
   - A keyword or ID match only means the words appear in the chunk; check that the text really answers the question.
   Keep the relevant chunks and drop the rest.
4. **Answer.**
   - **Use only the kept chunks.** Do not use general knowledge, earlier conversation, or other project files (no Read / Grep to fill gaps). Do not infer facts the chunks do not state.
   - **Nothing relevant:** reply exactly in this form and stop:
     > No relevant information was found in the project index for: "<question>".

     Do not guess, do not offer a likely answer, and do not list the irrelevant chunks as sources. You may suggest rephrasing with a specific ID (FR-nn, TC-…, Q-nn) or rebuilding the index if documents changed since the last build.
   - **Partly answered:** answer the part the chunks cover and say plainly which part they do not cover.
   - **Chunks disagree** (for example a requirement and a later clarification): give both, each with its citation; if one says it supersedes the other (a "decided in Q-nn" note, a newer date), say which.
   - Mark each statement with the number of the chunk it comes from, like `[1]`, `[3]`.
   - End with a **Sources** table listing every chunk you used and no others:

     | # | Source file | ID |
     |---|---|---|
     | 1 | `docs/test-cases/search.md` | TC-SEARCH-10 |
     | 2 | `docs/bugs/BUG-SEARCH-matches-custom-data-keys.md` | Search: a keyword that matches only a dynamic field's key / label (not its value) still returns the item (Jira SP-2) |
     | 3 | `docs/test-cases/strategy-matrix.md` | (no ID) section: Test Strategy Matrix — Smart Pocket > Legend |

     Take the file from `source:` and the ID from `id:` in the chunk header, numbered as in the script output. For a bug chunk the ID is the bug title; add the Jira key if the header shows one. When `id:` is `(none)`, write `(no ID)` and the chunk's `section:`.
5. **Clean up.** If you started the embedding server in step 1, stop it: `Stop-Process -Id <process id>`. Stop only that process.

## Notes
- The index reflects the documents at the last `build_index.py` run. It is not rebuilt by this skill (a full build takes 10-15 minutes).
- Never edit documents or the index while answering.
