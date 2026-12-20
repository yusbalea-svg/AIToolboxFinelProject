"""Build a ChromaDB vector index over the project documents.

Indexes docs/specs/, docs/test-cases/, docs/bugs/ and context/ into a persistent
ChromaDB collection. Embeddings come from a local Ollama model (default
deepseek-r1:1.5b). Every chunk keeps the ID it belongs to (requirement ID,
TC ID, scenario ID, question ID, bug title, screen title) in its metadata.

Each run rebuilds the collection from scratch, so it is safe to re-run after
the documents change.

Usage (from the project root, with the venv active):
    python tools/rag/build_index.py
    python tools/rag/build_index.py --model deepseek-r1:1.5b --host http://127.0.0.1:11435

The Ollama server must have embeddings enabled; see tools/rag/README.md.
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

import chromadb
import ollama
import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SOURCE_FOLDERS = ["docs/specs", "docs/test-cases", "docs/bugs", "context"]
DEFAULT_DB_PATH = PROJECT_ROOT / "tools" / "rag" / "chroma_db"
DEFAULT_COLLECTION = "smart_pocket_docs"
DEFAULT_MODEL = "deepseek-r1:1.5b"
DEFAULT_HOST = os.getenv("RAG_OLLAMA_HOST") or os.getenv("OLLAMA_HOST") or "http://127.0.0.1:11434"

MAX_CHUNK_CHARS = 1800  # long sections are split on paragraph boundaries
SCREEN_ELEMENTS_PER_CHUNK = 40
EMBED_BATCH_SIZE = 16

# IDs used across the documents, most specific first.
ID_PATTERN = re.compile(
    r"\b(?:TC-[A-Z]+-\d+|S-[A-Z]+-\d+|REQ-[A-Z]+-\d+|FR-\d+[a-z]?|Q-\d+|D-\d+|SP-\d+)\b"
)
ID_TYPES = {
    "TC-": "test_case",
    "S-": "scenario",
    "REQ-": "requirement",
    "FR-": "requirement",
    "Q-": "clarification",
    "D-": "discrepancy",
    "SP-": "jira_issue",
}
DOC_TYPES = {
    "requirements.md": "requirements",
    "clarifications.md": "clarifications",
    "strategy-matrix.md": "strategy_matrix",
    "automation-status.md": "automation_status",
    "review-report.md": "review_report",
    "PRDSmartPocket.md": "prd",
}


@dataclass
class Chunk:
    text: str
    metadata: dict = field(default_factory=dict)


def id_type(identifier: str) -> str:
    for prefix, kind in ID_TYPES.items():
        if identifier.startswith(prefix):
            return kind
    return ""


def unique_ids(text: str) -> list[str]:
    return list(dict.fromkeys(ID_PATTERN.findall(text)))


def doc_type_for(path: Path) -> str:
    if path.suffix in (".yaml", ".yml"):
        return "screen"
    if path.parent.name == "bugs":
        return "bug"
    if path.name in DOC_TYPES:
        return DOC_TYPES[path.name]
    if path.parent.name == "test-cases":
        return "test_cases"
    return "document"


# ---------------------------------------------------------------- markdown


def markdown_heading(line: str) -> tuple[int, str] | None:
    match = re.match(r"^(#{1,6})\s+(.*)$", line)
    return (len(match.group(1)), match.group(2).strip()) if match else None


def prd_heading(line: str) -> tuple[int, str] | None:
    """The PRD is plain text: '5. Functional Requirements' and 'FR-01' lines are its headings."""
    if re.match(r"^\d+\.\s+[A-Z].*$", line) and len(line) < 80:
        return 1, line.strip()
    if re.match(r"^FR-\d+[a-z]?$", line.strip()):
        return 2, line.strip()
    return None


def split_sections(text: str, heading_of) -> list[tuple[list[str], list[str]]]:
    """Return (heading path, body lines) for every section, in document order."""
    sections: list[tuple[list[str], list[str]]] = []
    path: list[tuple[int, str]] = []
    body: list[str] = []
    for line in text.splitlines():
        heading = heading_of(line)
        if heading:
            sections.append(([h for _, h in path], body))
            level, title = heading
            path = [p for p in path if p[0] < level] + [(level, title)]
            body = []
        else:
            body.append(line)
    sections.append(([h for _, h in path], body))
    return [(p, b) for p, b in sections if p or "".join(b).strip()]


def split_long(text: str, prefix: str) -> list[str]:
    """Split text on blank lines into pieces of at most MAX_CHUNK_CHARS, each led by prefix."""
    if len(prefix) + len(text) <= MAX_CHUNK_CHARS:
        return [f"{prefix}{text}"]
    budget = MAX_CHUNK_CHARS - len(prefix)
    paragraphs: list[str] = []
    for paragraph in re.split(r"\n\s*\n", text):
        if len(paragraph) <= budget:
            paragraphs.append(paragraph)
            continue
        # A long block with no blank lines (for example a table): split it on lines.
        block = ""
        for line in paragraph.splitlines():
            if block and len(block) + len(line) + 1 > budget:
                paragraphs.append(block)
                block = ""
            block = f"{block}\n{line}" if block else line
        if block:
            paragraphs.append(block)

    pieces, current = [], ""
    for paragraph in paragraphs:
        if current and len(prefix) + len(current) + len(paragraph) > MAX_CHUNK_CHARS:
            pieces.append(current)
            current = ""
        current = f"{current}\n\n{paragraph}" if current else paragraph
    if current:
        pieces.append(current)
    return [f"{prefix}{piece}" for piece in pieces]


def id_table_rows(lines: list[str]) -> tuple[list[tuple[str, str, str]], list[str]]:
    """Find tables whose rows start with an ID. Return (header, separator, row) per row and the other lines."""
    rows, rest, i = [], [], 0
    while i < len(lines):
        is_table = (
            lines[i].startswith("|")
            and i + 1 < len(lines)
            and re.match(r"^\|[\s:|-]+\|\s*$", lines[i + 1])
        )
        if not is_table:
            rest.append(lines[i])
            i += 1
            continue
        header, separator, j = lines[i], lines[i + 1], i + 2
        table_rows = []
        while j < len(lines) and lines[j].startswith("|"):
            table_rows.append(lines[j])
            j += 1
        first_cells = [row.split("|")[1] if row.count("|") > 1 else "" for row in table_rows]
        if table_rows and all(ID_PATTERN.search(cell) for cell in first_cells):
            rows.extend((header, separator, row) for row in table_rows)
        else:
            rest.extend([header, separator, *table_rows])
        i = j
    return rows, rest


def chunk_markdown(path: Path, text: str, file_metadata: dict, heading_of=markdown_heading) -> list[Chunk]:
    chunks: list[Chunk] = []
    for heading_path, body in split_sections(text, heading_of):
        section = " > ".join(heading_path)
        heading_ids = unique_ids(heading_path[-1]) if heading_path else []
        prefix = f"{section}\n\n" if section else ""

        rows, rest = id_table_rows(body)
        for header, separator, row in rows:
            row_id = ID_PATTERN.search(row.split("|")[1]).group(0)
            chunks.append(Chunk(f"{prefix}{header}\n{separator}\n{row}", {"section": section, "id": row_id}))

        rest_text = "\n".join(rest).strip()
        if rest_text:
            for piece in split_long(rest_text, prefix):
                piece_ids = unique_ids(piece)
                section_id = heading_ids[0] if heading_ids else (piece_ids[0] if len(piece_ids) == 1 else "")
                chunks.append(Chunk(piece, {"section": section, "id": section_id}))
        elif not rows and section:
            chunks.append(Chunk(section, {"section": section, "id": heading_ids[0] if heading_ids else ""}))

    for chunk in chunks:
        chunk.metadata = {**file_metadata, **chunk.metadata}
        if file_metadata.get("bug_title"):
            # Every chunk of a bug report is identified by the bug title.
            chunk.metadata["id"] = file_metadata["bug_title"]
            chunk.metadata["id_type"] = "bug"
        else:
            chunk.metadata["id_type"] = id_type(chunk.metadata["id"])
    return chunks


def bug_metadata(text: str) -> dict:
    title_section = re.search(r"^## Title\s*\n+(.+)$", text, re.MULTILINE)
    bug_id = re.search(r"^# (BUG-[A-Z]+)", text, re.MULTILINE)
    jira = re.search(r"^\*\*Jira:\*\*.*?\b(SP-\d+)\b", text, re.MULTILINE)
    related = re.search(r"^\*\*Related:\*\*(.*)$", text, re.MULTILINE)
    return {
        "bug_title": title_section.group(1).strip() if title_section else "",
        "bug_id": bug_id.group(1) if bug_id else "",
        "jira_key": jira.group(1) if jira else "",
        "related_ids": ",".join(unique_ids(related.group(1))) if related else "",
    }


# ---------------------------------------------------------------- screens


def screen_element_lines(node, lines: list[str]) -> None:
    if not isinstance(node, dict):
        return
    role, name, element_id = node.get("role"), node.get("name"), node.get("id")
    if role or name or element_id:
        parts = [role or node.get("tag", "")]
        if name:
            parts.append(f'"{name}"')
        if element_id:
            parts.append(f"#{element_id}")
        if node.get("duplicateCount"):
            parts.append(f"(duplicateCount {node['duplicateCount']})")
        if node.get("hidden"):
            parts.append("(hidden)")
        lines.append(" ".join(parts))
    for child in node.get("children", []) or []:
        screen_element_lines(child, lines)


def chunk_screen(path: Path, text: str, file_metadata: dict) -> list[Chunk]:
    data = yaml.safe_load(text) or {}
    title = str(data.get("screenTitle", path.stem))
    via = data.get("discoveredVia") or {}
    element = via.get("element") or {}
    reached = (
        f'Reached from "{via.get("fromScreen")}" by {via.get("action")} on {element.get("role")} "{element.get("name")}"'
        if via
        else "Start screen"
    )
    header = f"Screen: {title}\nURL: {data.get('sourceUrl', '')}\n{reached}\nElements (role \"name\" #id):\n"
    elements: list[str] = []
    screen_element_lines(data.get("a11yTree"), elements)
    chunks = []
    for start in range(0, max(len(elements), 1), SCREEN_ELEMENTS_PER_CHUNK):
        part = elements[start : start + SCREEN_ELEMENTS_PER_CHUNK]
        chunks.append(
            Chunk(
                header + "\n".join(part),
                {**file_metadata, "section": title, "id": title, "id_type": "screen", "screen_title": title},
            )
        )
    return chunks


# ---------------------------------------------------------------- pipeline


def collect_chunks() -> list[Chunk]:
    chunks: list[Chunk] = []
    for folder in SOURCE_FOLDERS:
        for path in sorted((PROJECT_ROOT / folder).rglob("*")):
            if not path.is_file() or path.suffix not in (".md", ".yaml", ".yml"):
                continue
            text = path.read_text(encoding="utf-8")
            relative = path.relative_to(PROJECT_ROOT).as_posix()
            file_metadata = {"source": relative, "folder": folder, "doc_type": doc_type_for(path)}
            if path.suffix in (".yaml", ".yml"):
                file_chunks = chunk_screen(path, text, file_metadata)
            elif path.name == "PRDSmartPocket.md":
                file_chunks = chunk_markdown(path, text, file_metadata, heading_of=prd_heading)
            elif file_metadata["doc_type"] == "bug":
                file_chunks = chunk_markdown(path, text, {**file_metadata, **bug_metadata(text)})
            else:
                file_chunks = chunk_markdown(path, text, file_metadata)
            for index, chunk in enumerate(file_chunks):
                chunk.metadata["chunk_index"] = index
                chunk.metadata["ids"] = ",".join(unique_ids(chunk.text))
                chunk.metadata["section"] = chunk.metadata.get("section", "")[:300]
            chunks.extend(file_chunks)
    return chunks


def embed(client: ollama.Client, model: str, texts: list[str]) -> list[list[float]]:
    vectors: list[list[float]] = []
    for start in range(0, len(texts), EMBED_BATCH_SIZE):
        batch = texts[start : start + EMBED_BATCH_SIZE]
        vectors.extend(client.embed(model=model, input=batch).embeddings)
        print(f"  embedded {min(start + EMBED_BATCH_SIZE, len(texts))}/{len(texts)}", end="\r", flush=True)
    print()
    return vectors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--model", default=os.getenv("RAG_EMBED_MODEL", DEFAULT_MODEL), help="Ollama model for embeddings")
    parser.add_argument("--host", default=DEFAULT_HOST, help="Ollama server URL (env RAG_OLLAMA_HOST / OLLAMA_HOST)")
    parser.add_argument("--db", default=str(DEFAULT_DB_PATH), help="ChromaDB persistence folder")
    parser.add_argument("--collection", default=DEFAULT_COLLECTION, help="ChromaDB collection name")
    args = parser.parse_args()

    chunks = collect_chunks()
    print(f"Chunked {len(chunks)} pieces from {len({c.metadata['source'] for c in chunks})} files.")

    client = ollama.Client(host=args.host)
    try:
        vectors = embed(client, args.model, [c.text for c in chunks])
    except ollama.ResponseError as error:
        print(f"Ollama refused the embedding request: {error}", file=sys.stderr)
        print("See tools/rag/README.md: the server must run with embeddings enabled.", file=sys.stderr)
        return 1

    db = chromadb.PersistentClient(path=args.db)
    if args.collection in [c.name for c in db.list_collections()]:
        db.delete_collection(args.collection)
    collection = db.create_collection(
        args.collection,
        metadata={"hnsw:space": "cosine", "embedding_model": args.model},
    )
    ids = [f"{c.metadata['source']}#{c.metadata['chunk_index']}" for c in chunks]
    collection.add(ids=ids, documents=[c.text for c in chunks], embeddings=vectors, metadatas=[c.metadata for c in chunks])

    print(f"Indexed {collection.count()} chunks into collection '{args.collection}' at {args.db}")
    by_folder: dict[str, int] = {}
    for chunk in chunks:
        by_folder[chunk.metadata["folder"]] = by_folder.get(chunk.metadata["folder"], 0) + 1
    for folder, count in by_folder.items():
        print(f"  {folder}: {count}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
