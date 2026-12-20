"""Search the project vector index built by build_index.py.

Prints the retrieved chunks with their source file, ID and distance, for an
answer that uses only these chunks. Two kinds of retrieval are merged:
  1. ID lookup: every ID in the question (FR-01, TC-SEARCH-10, Q-02, SP-1, ...)
     fetches the chunks whose metadata ID is that ID, then chunks that mention it.
  2. Vector search: the question is embedded with the same Ollama model as the
     index and the nearest chunks are returned.
  3. Keyword match: chunks that contain the most distinct question words.
Distances from deepseek-r1 embeddings do not separate relevant from irrelevant
chunks reliably, so the caller must judge relevance from the chunk text.

Usage (from the project root, with the venv active):
    python tools/rag/query_index.py "Which bug is linked to TC-SEARCH-10?"
    python tools/rag/query_index.py "past expiration date" --k 8 --host http://127.0.0.1:11435

Exit codes: 0 chunks printed, 2 no chunk retrieved, 1 error (index or Ollama).
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

import chromadb
import ollama

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_index import DEFAULT_COLLECTION, DEFAULT_DB_PATH, DEFAULT_MODEL, ID_PATTERN  # noqa: E402

DEFAULT_QUERY_HOST = os.getenv("RAG_OLLAMA_HOST") or "http://127.0.0.1:11435"
ID_MENTION_LIMIT = 4  # chunks that only mention an ID, per ID


def id_lookup(collection, question: str) -> list[tuple[str, str, dict, str]]:
    found = []
    for identifier in dict.fromkeys(ID_PATTERN.findall(question)):
        exact = collection.get(where={"id": identifier})
        for chunk_id, text, meta in zip(exact["ids"], exact["documents"], exact["metadatas"]):
            found.append((chunk_id, text, meta, f"ID match {identifier}"))
        mentions = collection.get(where_document={"$contains": identifier}, limit=ID_MENTION_LIMIT + len(exact["ids"]))
        added = 0
        for chunk_id, text, meta in zip(mentions["ids"], mentions["documents"], mentions["metadatas"]):
            if chunk_id not in exact["ids"] and added < ID_MENTION_LIMIT:
                found.append((chunk_id, text, meta, f"mentions {identifier}"))
                added += 1
    return found


STOPWORDS = set(
    """a an and are as at be by can do does for from has have how i in is it its of on or that the this to was
    were what when where which who why will with does did should would could there their them they we you your
    my me our any all about into not no than then so if but which whose list show tell give find""".split()
)


def keyword_terms(question: str) -> list[str]:
    words = re.findall(r"[\w&-]+", question.lower())
    return list(dict.fromkeys(w for w in words if len(w) > 2 and w not in STOPWORDS))


def keyword_lookup(collection, question: str, limit: int) -> list[tuple[str, str, dict, str]]:
    """Rank chunks by how many distinct question terms they contain (case-insensitive)."""
    terms = keyword_terms(question)
    if not terms:
        return []
    everything = collection.get()
    needed = 2 if len(terms) >= 2 else 1
    scored = []
    for chunk_id, text, meta in zip(everything["ids"], everything["documents"], everything["metadatas"]):
        lowered = text.lower()
        hits = sum(1 for term in terms if re.search(rf"\b{re.escape(term)}", lowered))
        if hits >= needed:
            scored.append((hits, -len(text), chunk_id, text, meta))
    scored.sort(reverse=True)
    return [
        (chunk_id, text, meta, f"keyword match {hits}/{len(terms)} terms")
        for hits, _, chunk_id, text, meta in scored[:limit]
    ]


def main() -> int:
    # Chunks contain characters such as "✓" and "—" that a Windows console code
    # page (e.g. cp1255) cannot encode; always write UTF-8 so printing never crashes.
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("question", help="The question to search for")
    parser.add_argument("--k", type=int, default=6, help="Number of vector-search results (default 6)")
    parser.add_argument("--keyword-k", type=int, default=5, help="Number of keyword-match results (default 5)")
    parser.add_argument("--max-distance", type=float, default=None, help="Drop vector results farther than this cosine distance")
    parser.add_argument("--model", default=os.getenv("RAG_EMBED_MODEL", DEFAULT_MODEL), help="Ollama embedding model (must match the index)")
    parser.add_argument("--host", default=DEFAULT_QUERY_HOST, help="Ollama server with embeddings enabled (default port 11435)")
    parser.add_argument("--db", default=str(DEFAULT_DB_PATH), help="ChromaDB persistence folder")
    parser.add_argument("--collection", default=DEFAULT_COLLECTION, help="ChromaDB collection name")
    args = parser.parse_args()

    try:
        collection = chromadb.PersistentClient(path=args.db).get_collection(args.collection)
    except Exception as error:  # the collection does not exist yet
        print(f"ERROR: cannot open collection '{args.collection}' at {args.db}: {error}", file=sys.stderr)
        print("Build it first: python tools/rag/build_index.py", file=sys.stderr)
        return 1

    index_model = (collection.metadata or {}).get("embedding_model")
    if index_model and index_model != args.model:
        print(f"ERROR: the index was built with '{index_model}', not '{args.model}'.", file=sys.stderr)
        return 1

    results = id_lookup(collection, args.question)
    seen = {chunk_id for chunk_id, *_ in results}

    try:
        vector = ollama.Client(host=args.host).embed(model=args.model, input=[args.question]).embeddings
    except Exception as error:
        print(f"ERROR: embedding the question failed on {args.host}: {error}", file=sys.stderr)
        print("Start the embedding server: .\\tools\\rag\\start_embedding_server.ps1", file=sys.stderr)
        return 1
    nearest = collection.query(query_embeddings=vector, n_results=args.k)
    for chunk_id, text, meta, distance in zip(
        nearest["ids"][0], nearest["documents"][0], nearest["metadatas"][0], nearest["distances"][0]
    ):
        if chunk_id in seen or (args.max_distance is not None and distance > args.max_distance):
            continue
        results.append((chunk_id, text, meta, f"vector distance {distance:.3f}"))
        seen.add(chunk_id)

    for chunk_id, text, meta, how in keyword_lookup(collection, args.question, args.keyword_k):
        if chunk_id not in seen:
            results.append((chunk_id, text, meta, how))
            seen.add(chunk_id)

    if not results:
        print("NO_RESULTS: no chunk was retrieved for this question.")
        return 2

    print(f"QUESTION: {args.question}")
    print(f"RETRIEVED: {len(results)} chunks\n")
    for number, (chunk_id, text, meta, how) in enumerate(results, start=1):
        print(f"=== [{number}] source: {meta.get('source')} | id: {meta.get('id') or '(none)'} | type: {meta.get('id_type') or '-'} | {how}")
        if meta.get("section"):
            print(f"section: {meta['section']}")
        if meta.get("jira_key"):
            print(f"jira: {meta['jira_key']}")
        print(f"chunk: {chunk_id}")
        print(text)
        print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
