"""Classify the severity of every bug report in docs/bugs/ with a local model and with the cloud model.

Each bug report is sent twice, with the same system prompt and the same user prompt:
  1. Local:  gemma3:1b through Ollama (python `ollama` client).
  2. Cloud:  Claude, through the `claude` CLI in print mode (`claude -p`). It runs from an empty temporary
             folder with no tools, no MCP servers, no slash commands and no project settings, and with the
             system prompt replaced, so it gets the prompt and nothing else from this repository.

The models see the bug text only: the report's own "Severity suggestion" section is removed before sending,
so neither model sees the severity the reporter suggested. That suggestion is read separately and written
next to both answers in docs/eval/severity-comparison.md, with the time each call took.

Usage:
    python tools/local-llm/classify_bug_severity.py

Configuration (environment or .env, all optional):
  LOCAL_LLM_MODEL          Ollama model                    (default: gemma3:1b)
  LOCAL_LLM_OLLAMA_HOST    Ollama server                   (default: EVAL_OLLAMA_HOST or http://127.0.0.1:11434)
  CLOUD_LLM_MODEL          model passed to `claude --model` (default: claude-opus-5-5)
  LLM_CALL_TIMEOUT_SECONDS limit per model call            (default: 300)
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path

import ollama
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BUGS_DIR = PROJECT_ROOT / "docs" / "bugs"
REPORT_PATH = PROJECT_ROOT / "docs" / "eval" / "severity-comparison.md"

load_dotenv(PROJECT_ROOT / ".env")
LOCAL_MODEL = os.getenv("LOCAL_LLM_MODEL") or "gemma3:1b"
OLLAMA_HOST = os.getenv("LOCAL_LLM_OLLAMA_HOST") or os.getenv("EVAL_OLLAMA_HOST") or "http://127.0.0.1:11434"
CLOUD_MODEL = os.getenv("CLOUD_LLM_MODEL") or "claude-opus-5-5"
CALL_TIMEOUT = int(os.getenv("LLM_CALL_TIMEOUT_SECONDS") or 300)

SEVERITIES = ("critical", "major", "minor")

SYSTEM_PROMPT = "You are a QA lead who triages software bug reports."

USER_PROMPT_TEMPLATE = """Classify the severity of the bug report below as exactly one of: critical, major, minor.

- critical: crash, data loss or corruption, security hole, or a core flow is blocked with no workaround.
- major: an important function or a decided business rule does not work, but the product is still usable.
- minor: a small or cosmetic problem, a rare edge case, or a problem with an easy workaround.

Answer with a single JSON object and nothing else:
{{"severity": "<critical|major|minor>", "reason": "<one sentence>"}}

Bug report:
<<<
{bug_text}
>>>"""

SEVERITY_SECTION = re.compile(r"^##\s+Severity suggestion\s*$(.*?)(?=^##\s|\Z)", re.M | re.S | re.I)


def split_bug_report(markdown: str) -> tuple[str, str]:
    """Return (bug text without the severity suggestion section, suggested severity as written)."""
    match = SEVERITY_SECTION.search(markdown)
    if not match:
        return markdown.strip(), "(none in report)"
    body = match.group(1).strip()
    bold = re.search(r"\*\*(.+?)\*\*", body)
    suggestion = (bold.group(1) if bold else body.splitlines()[0]).strip().rstrip(":")
    bug_text = (markdown[:match.start()] + markdown[match.end():]).strip()
    return re.sub(r"\n{3,}", "\n\n", bug_text), suggestion


def parse_answer(raw: str) -> tuple[str, str]:
    """Return (severity, reason) from a model answer; severity is '?' when none can be read."""
    found = re.search(r"\{.*\}", raw, re.S)
    if found:
        try:
            data = json.loads(found.group(0))
            severity = str(data.get("severity", "")).strip().lower()
            if severity in SEVERITIES:
                return severity, str(data.get("reason", "")).strip()
        except json.JSONDecodeError:
            pass
    word = re.search(r"\b(critical|major|minor)\b", raw, re.I)
    return (word.group(1).lower() if word else "?"), raw.strip()


def ask_local(client: ollama.Client, prompt: str) -> dict:
    started = time.perf_counter()
    try:
        response = client.chat(model=LOCAL_MODEL, options={"temperature": 0},
                               messages=[{"role": "system", "content": SYSTEM_PROMPT},
                                         {"role": "user", "content": prompt}])
    except Exception as error:  # report the failure in the table instead of stopping the whole run
        return {"raw": "", "error": f"Ollama error: {error}", "seconds": time.perf_counter() - started}
    return {"raw": response.message.content or "", "error": "", "seconds": time.perf_counter() - started}


def ask_cloud(claude: str, prompt: str, empty_dir: str) -> dict:
    command = [claude, "-p", "--model", CLOUD_MODEL, "--output-format", "json",
               "--system-prompt", SYSTEM_PROMPT, "--tools", "", "--strict-mcp-config",
               "--setting-sources", "", "--disable-slash-commands", "--no-session-persistence"]
    started = time.perf_counter()
    try:
        run = subprocess.run(command, input=prompt, cwd=empty_dir, capture_output=True, text=True,
                             encoding="utf-8", timeout=CALL_TIMEOUT)
    except subprocess.TimeoutExpired:
        return {"raw": "", "error": f"took longer than {CALL_TIMEOUT} s", "seconds": time.perf_counter() - started}
    seconds = time.perf_counter() - started
    try:
        result = json.loads(run.stdout)
    except json.JSONDecodeError:
        return {"raw": "", "error": f"claude exit {run.returncode}: {(run.stderr or run.stdout).strip()[:300]}",
                "seconds": seconds}
    return {"raw": (result.get("result") or "").strip(),
            "error": f"claude reported an error: {result.get('subtype')}" if result.get("is_error") else "",
            "seconds": seconds,
            "model": answering_model(result.get("modelUsage") or {})}


def answering_model(model_usage: dict) -> str:
    """The CLI may also call a small model for its own housekeeping; report the model that answered.

    That is the requested model when it shows in the usage, otherwise (an alias or a fallback) the one with most output.
    """
    if not model_usage or CLOUD_MODEL in model_usage:
        return CLOUD_MODEL
    return max(model_usage, key=lambda name: (model_usage[name] or {}).get("outputTokens", 0))


def cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ").strip()


def suggested_level(suggestion: str) -> str:
    word = re.search(r"\b(critical|major|minor)\b", suggestion, re.I)
    return word.group(1).lower() if word else "?"


def write_report(rows: list[dict], cloud_model_name: str) -> None:
    local_matches = sum(r["local_severity"] == r["suggested_level"] for r in rows)
    cloud_matches = sum(r["cloud_severity"] == r["suggested_level"] for r in rows)
    both_agree = sum(r["local_severity"] == r["cloud_severity"] for r in rows)
    lines = [
        "# Bug severity: local model vs cloud model",
        "",
        f"- **Generated:** {datetime.now():%Y-%m-%d %H:%M} by `tools/local-llm/classify_bug_severity.py`",
        f"- **Local model:** `{LOCAL_MODEL}` through Ollama (`{OLLAMA_HOST}`), temperature 0",
        f"- **Cloud model:** `{cloud_model_name}` through `claude -p` (no tools, no MCP, no project settings, "
        "system prompt replaced; the CLI does not expose temperature)",
        "- **Input:** both models got the same system prompt and the same user prompt (below) with the bug text only. "
        "The report's own \"Severity suggestion\" section was removed before sending.",
        "- **Time:** wall-clock time of each call. The local model was loaded once before the first bug, so its times "
        "exclude model loading. Cloud times include starting the `claude` CLI and the network round trip.",
        "",
        "## Summary",
        "",
        f"| Bug | Suggested (report) | {LOCAL_MODEL} | Time (s) | Cloud | Time (s) |",
        "|---|---|---|---|---|---|",
    ]
    for r in rows:
        lines.append(f"| {r['bug']} | {cell(r['suggestion'])} | {r['local_severity']} | {r['local']['seconds']:.1f} "
                     f"| {r['cloud_severity']} | {r['cloud']['seconds']:.1f} |")
    total_local = sum(r["local"]["seconds"] for r in rows)
    total_cloud = sum(r["cloud"]["seconds"] for r in rows)
    lines += [
        "",
        f"- Matches the suggested severity: **{LOCAL_MODEL} {local_matches}/{len(rows)}**, "
        f"**cloud {cloud_matches}/{len(rows)}** (compared on the first level word of the suggestion, e.g. \"Major / Medium\" -> major).",
        f"- Local and cloud agree with each other: **{both_agree}/{len(rows)}**.",
        f"- Total time: {LOCAL_MODEL} {total_local:.1f} s, cloud {total_cloud:.1f} s.",
        "",
        "## Answers per bug",
        "",
    ]
    for r in rows:
        lines += [f"### {r['bug']}", "", f"- **Suggested in the report:** {r['suggestion']}"]
        for label, key, sev in ((LOCAL_MODEL, "local", "local_severity"), ("Cloud", "cloud", "cloud_severity")):
            answer = r[key]
            detail = answer["error"] or r[f"{key}_reason"] or "(no reason given)"
            lines.append(f"- **{label}:** {r[sev]} ({answer['seconds']:.1f} s) - {cell(detail)}")
        lines.append("")
    lines += ["## Prompt sent to both models", "", "System prompt:", "", "```text", SYSTEM_PROMPT, "```", "",
              "User prompt (`{bug_text}` is the bug report without its severity suggestion section):", "",
              "```text", USER_PROMPT_TEMPLATE.replace("{{", "{").replace("}}", "}"), "```", ""]
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    bug_files = sorted(BUGS_DIR.glob("*.md"))
    if not bug_files:
        print(f"ERROR: no bug reports in {BUGS_DIR}", file=sys.stderr)
        return 1
    claude = shutil.which("claude")
    if not claude:
        print("ERROR: the claude CLI is not on PATH", file=sys.stderr)
        return 1
    client = ollama.Client(host=OLLAMA_HOST)
    try:
        client.generate(model=LOCAL_MODEL, prompt="", keep_alive="10m")  # load the model before timing
    except Exception as error:
        print(f"ERROR: could not load {LOCAL_MODEL} on {OLLAMA_HOST}: {error}", file=sys.stderr)
        return 1

    rows: list[dict] = []
    cloud_model_name = CLOUD_MODEL
    with tempfile.TemporaryDirectory(prefix="severity-cloud-") as empty_dir:
        for path in bug_files:
            bug_text, suggestion = split_bug_report(path.read_text(encoding="utf-8"))
            prompt = USER_PROMPT_TEMPLATE.format(bug_text=bug_text)
            print(f"{path.stem}: asking {LOCAL_MODEL} ...", flush=True)
            local = ask_local(client, prompt)
            print(f"{path.stem}: asking cloud ({CLOUD_MODEL}) ...", flush=True)
            cloud = ask_cloud(claude, prompt, empty_dir)
            cloud_model_name = cloud.get("model") or cloud_model_name
            local_severity, local_reason = parse_answer(local["raw"]) if local["raw"] else ("error", "")
            cloud_severity, cloud_reason = parse_answer(cloud["raw"]) if cloud["raw"] else ("error", "")
            rows.append({"bug": path.stem, "suggestion": suggestion, "suggested_level": suggested_level(suggestion),
                         "local": local, "local_severity": local_severity, "local_reason": local_reason,
                         "cloud": cloud, "cloud_severity": cloud_severity, "cloud_reason": cloud_reason})
            print(f"  suggested={suggestion} | {LOCAL_MODEL}={local_severity} ({local['seconds']:.1f} s) "
                  f"| cloud={cloud_severity} ({cloud['seconds']:.1f} s)", flush=True)

    write_report(rows, cloud_model_name)
    print(f"Report written to {REPORT_PATH.relative_to(PROJECT_ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
