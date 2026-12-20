# RAG index

`build_index.py` builds a ChromaDB vector index over `docs/specs/`, `docs/test-cases/`, `docs/bugs/` and `context/`. Embeddings come from the local Ollama model `deepseek-r1:1.5b`. Each run rebuilds the collection from scratch.

## Re-run

From the project root, with the venv active (PowerShell):

```powershell
.\tools\rag\start_embedding_server.ps1                      # prints the process id
python tools/rag/build_index.py --host http://127.0.0.1:11435
Stop-Process -Id <process id>                               # when done
```

The Ollama desktop server (port 11434) answers "This server does not support embeddings" for chat models like `deepseek-r1:1.5b`. `start_embedding_server.ps1` starts a second server on port 11435 with embeddings on (`LLAMA_ARG_EMBEDDINGS=1`, `LLAMA_ARG_POOLING=mean`). It uses the same installed models and does not touch the desktop server. A full build takes about 10 to 15 minutes on this machine.

Options: `--model`, `--host` (or env `RAG_OLLAMA_HOST`), `--db` (default `tools/rag/chroma_db/`, git-ignored), `--collection` (default `smart_pocket_docs`).

## Chunks and metadata

| Source | One chunk per |
|---|---|
| Requirements, strategy matrix, automation status, traceability tables | table row whose first cell is an ID |
| Test cases, clarifications, review report, other markdown | heading section (split at about 1800 characters) |
| PRD | numbered section, and each FR-nn user story |
| Bug reports | heading section; every chunk carries the bug title |
| Screen YAML (`context/web/`) | up to 40 accessibility elements (role, name, id) of one screen |

Metadata on every chunk: `source`, `folder`, `doc_type`, `section`, `id`, `id_type` (`requirement`, `test_case`, `scenario`, `clarification`, `bug`, `screen`, ...), `ids` (every ID mentioned in the chunk, comma-separated), `chunk_index`. Bug chunks also have `bug_title`, `bug_id`, `jira_key` and `related_ids`; screen chunks have `screen_title`.

Look up by ID: `collection.get(where={"id": "TC-SEARCH-10"})`.

## Query

```powershell
python tools/rag/query_index.py "Which bug is linked to TC-SEARCH-10?"
```

It needs the embedding server on port 11435 (see above). It merges three retrievals: an ID lookup for every ID in the question, a vector search (`--k`, default 6) and a keyword match (`--keyword-k`, default 5). Each chunk is printed with its source file, ID and how it was found. Vector distances from `deepseek-r1:1.5b` do not separate relevant from irrelevant chunks, so relevance must be judged from the text. The `/project-search` skill (`.claude/skills/project-search/`) does this and answers from the chunks only.
