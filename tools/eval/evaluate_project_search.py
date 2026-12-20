"""Evaluate the /project-search skill (RAG over the project documents) with DeepEval.

Two stages, run together by default:

  collect  For every question in data/eval/project_search_questions.json, runs the skill itself headlessly
           (`claude -p "/project-search <question>"`) and keeps its answer and the chunks it retrieved, taken
           from the skill's own tools/rag/query_index.py output (if that output is not captured, the script
           runs query_index.py itself; retrieval is deterministic for a given index).
           Saves question, expected answer, retrieved chunks and answer to docs/eval/rag-results.json.

  score    Reads rag-results.json and scores every answer with two DeepEval metrics:
             * Faithfulness     - every claim in the answer is supported by the retrieved chunks.
             * Answer Relevancy - the statements of the answer address the question.
           Also checks abstention (no metric needed): a question whose answer is not in the project must get
           the skill's "No relevant information was found" reply, and an answerable one must not.
           Writes the scores back to rag-results.json and the report to docs/eval/rag-report.md.

The judge is a local Ollama model, so the documents are not sent to any judge service. Configure it in .env
(all optional; all but the model are shared with evaluate_test_cases.py):

  EVAL_RAG_JUDGE_MODEL        Ollama model name            (default: qwen2.5:7b). The 1-2B models are not
                              usable judges here: deepseek-r1:1.5b puts its whole output in a "thinking"
                              block and leaves the JSON empty; gemma3:1b answers "no" for every claim.
  EVAL_OLLAMA_HOST            Ollama server URL            (default: OLLAMA_HOST or http://127.0.0.1:11434)
  EVAL_THRESHOLD              pass mark per metric, 0-1    (default: 0.7)
  EVAL_CALL_TIMEOUT_SECONDS   limit per judge call         (default: 300)
  EVAL_JUDGE_CONTEXT_TOKENS   judge context window         (default: 16384; the chunks do not fit in 4096.
                              If the server caps it, start it with OLLAMA_CONTEXT_LENGTH=16384)
  EVAL_JUDGE_MAX_TOKENS       output cap per judge call    (default: 2048; a looping judge otherwise keeps
                              generating on the server for tens of minutes)
  EVAL_SKILL_TIMEOUT_SECONDS  limit per skill run          (default: 600)

The collect stage needs the embedding server (.\\tools\\rag\\start_embedding_server.ps1) and the `claude` CLI.

Usage (project root, venv active):
    python tools/eval/evaluate_project_search.py                    # collect + score
    python tools/eval/evaluate_project_search.py --stage score      # re-score the saved answers
    python tools/eval/evaluate_project_search.py --stage report     # rebuild the report only
    python tools/eval/evaluate_project_search.py --only RAG-02 RAG-08
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")

# DeepEval telemetry would send usage events to an outside service; keep everything local.
os.environ.setdefault("DEEPEVAL_TELEMETRY_OPT_OUT", "1")
os.environ.setdefault("ERROR_REPORTING", "0")
# A small local judge can take minutes per call; DeepEval's default per-call limit (~90 s) cuts it off.
os.environ.setdefault("DEEPEVAL_PER_ATTEMPT_TIMEOUT_SECONDS_OVERRIDE", os.getenv("EVAL_CALL_TIMEOUT_SECONDS") or "300")
MEASURE_ATTEMPTS = 2  # one retry per metric when the judge fails or returns an invalid score

from deepeval.metrics import AnswerRelevancyMetric, FaithfulnessMetric  # noqa: E402
from deepeval.models import OllamaModel  # noqa: E402
from deepeval.test_case import LLMTestCase  # noqa: E402

DEFAULT_QUESTIONS = PROJECT_ROOT / "data" / "eval" / "project_search_questions.json"
DEFAULT_RESULTS = PROJECT_ROOT / "docs" / "eval" / "rag-results.json"
DEFAULT_REPORT = PROJECT_ROOT / "docs" / "eval" / "rag-report.md"
QUERY_SCRIPT = "tools/rag/query_index.py"
VENV_PYTHON = PROJECT_ROOT / ".venv" / "Scripts" / "python.exe"
NO_RESULT_REPLY = "No relevant information was found in the project index"
METRIC_NAMES = ["Faithfulness", "Answer Relevancy"]
REVIEW_START, REVIEW_END = "<!-- manual-review:start -->", "<!-- manual-review:end -->"

# The headless skill run may search the index and probe the embedding server, nothing else.
SKILL_ALLOWED_TOOLS = [
    "Bash(curl:*)",
    f"Bash(.venv/Scripts/python.exe {QUERY_SCRIPT}:*)",
    f"PowerShell(.venv/Scripts/python.exe {QUERY_SCRIPT}:*)",
    "Bash(cd:*)",
]
SKILL_DISALLOWED_TOOLS = ["Edit", "Write", "NotebookEdit"]

CHUNK_HEADER = re.compile(r"^=== \[(\d+)\] source: (.*?) \| id: (.*?) \| type: (.*?) \| (.*)$")


# ---------------------------------------------------------------- collect

def retrieve_chunks(question: str) -> tuple[list[dict], str]:
    """Run query_index.py directly and parse its output. Fallback when the skill's own output is not found."""
    python = str(VENV_PYTHON) if VENV_PYTHON.exists() else sys.executable
    run = subprocess.run([python, QUERY_SCRIPT, question], cwd=PROJECT_ROOT, capture_output=True,
                         text=True, encoding="utf-8")
    if run.returncode == 2:
        return [], ""
    if run.returncode != 0:
        return [], (run.stderr or run.stdout).strip()
    return parse_chunks(run.stdout), ""


def parse_chunks(output: str) -> list[dict]:
    """Parse query_index.py output ("=== [n] source: ... | id: ..." headers) into chunks."""
    chunks: list[dict] = []
    current: dict | None = None
    for line in output.splitlines():
        header = CHUNK_HEADER.match(line)
        if header:
            current = {"number": int(header.group(1)), "source": header.group(2), "id": header.group(3),
                       "type": header.group(4), "retrieved_by": header.group(5), "section": "", "text": []}
            chunks.append(current)
        elif current is not None:
            if line.startswith("section: ") and not current["text"] and not current["section"]:
                current["section"] = line[len("section: "):]
            elif line.startswith(("jira: ", "chunk: ")) and not current["text"]:
                continue
            else:
                current["text"].append(line)
    for chunk in chunks:
        chunk["text"] = "\n".join(chunk["text"]).strip()
    return chunks


def tool_result_text(content) -> str:
    if isinstance(content, list):
        return "\n".join(part.get("text", "") for part in content if isinstance(part, dict))
    return content or ""


def run_skill(question: str, timeout: int) -> dict:
    """Run /project-search headlessly with the claude CLI and capture its answer and the chunks it saw.

    The prompt goes through stdin (no shell quoting). stream-json output carries every tool call and result,
    so the chunks are taken from the skill's own query_index.py run (the last one that printed chunks).
    """
    claude = shutil.which("claude")
    if not claude:
        return {"answer": "", "chunks": None, "error": "the claude CLI is not on PATH"}
    command = [claude, "-p", "--output-format", "stream-json", "--verbose",
               "--allowedTools", *SKILL_ALLOWED_TOOLS, "--disallowedTools", *SKILL_DISALLOWED_TOOLS]
    try:
        run = subprocess.run(command, input=f"/project-search {question}", cwd=PROJECT_ROOT, capture_output=True,
                             text=True, encoding="utf-8", timeout=timeout)
    except subprocess.TimeoutExpired:
        return {"answer": "", "chunks": None, "error": f"the skill run took longer than {timeout} s"}

    query_calls: dict[str, str] = {}   # tool_use id -> command
    query_outputs: list[str] = []
    final: dict = {}
    for line in run.stdout.splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("type") == "result":
            final = event
        message = event.get("message")
        for part in (message.get("content") or [] if isinstance(message, dict) else []):
            if not isinstance(part, dict):
                continue
            if part.get("type") == "tool_use" and QUERY_SCRIPT in json.dumps(part.get("input", {})):
                query_calls[part["id"]] = part["input"].get("command", "")
            elif part.get("type") == "tool_result" and part.get("tool_use_id") in query_calls:
                text = tool_result_text(part.get("content"))
                if "NO_RESULTS" in text or re.search(r"^=== \[\d+\] source:", text, re.M):
                    query_outputs.append(text)
    if not final:
        return {"answer": "", "chunks": None,
                "error": f"claude exit {run.returncode}: {(run.stderr or run.stdout).strip()[:500]}"}
    chunks = None
    if query_outputs:
        chunks = [] if "NO_RESULTS" in query_outputs[-1] else parse_chunks(query_outputs[-1])
    return {
        "answer": (final.get("result") or "").strip(),
        "chunks": chunks,
        "error": "" if not final.get("is_error") else f"claude reported an error: {final.get('subtype')}",
        "model": ", ".join((final.get("modelUsage") or {}).keys()),
        "turns": final.get("num_turns"),
        "queries_run": len(query_calls),
        "permission_denials": len(final.get("permission_denials") or []),
        "cost_usd": round(final.get("total_cost_usd") or 0.0, 4),
    }


def collect(questions: list[dict], results: dict[str, dict], timeout: int) -> None:
    for item in questions:
        print(f"{item['id']}: running /project-search", flush=True)
        skill = run_skill(item["question"], timeout)
        chunks, retrieval_error = skill.pop("chunks"), ""
        skill["chunks_from"] = "skill run"
        if chunks is None:  # the skill's query output was not captured: retrieve the same way it does
            chunks, retrieval_error = retrieve_chunks(item["question"])
            skill["chunks_from"] = "separate query_index.py run (skill output not captured)"
        print(f"{item['id']}: {len(chunks)} chunks ({skill['chunks_from']})", flush=True)
        results[item["id"]] = {**item, "retrieved_chunks": chunks, "retrieval_error": retrieval_error,
                               "skill_run": skill, "answer": skill.pop("answer"), "scores": {}, "reasons": {},
                               "errors": []}
        print(f"{item['id']}: answer of {len(results[item['id']]['answer'])} characters"
              + (f" [ERROR {skill['error']}]" if skill.get("error") else ""), flush=True)


# ---------------------------------------------------------------- score

def answer_for_judging(answer: str) -> str:
    """The answer's content statements: without the Sources table and the [n] citation markers.

    The Sources table and the markers are citation metadata, not claims about the project; a small judge
    model otherwise counts every table row as a claim. They are kept unchanged in the saved answer.
    """
    body = re.split(r"\n\s*(?:#+\s*)?\**Sources\**:?\s*\n", answer, maxsplit=1)[0]
    body = re.sub(r"\s*(?:\[\d+(?:\s*[,-]\s*\d+)*\])+", "", body)
    return body.strip()


def chunk_context(chunk: dict) -> str:
    label = chunk["id"] if chunk["id"] != "(none)" else chunk["section"] or "(no ID)"
    return f"[source: {chunk['source']} | id: {label}]\n{chunk['text']}"


def is_abstention(answer: str) -> bool:
    return NO_RESULT_REPLY.lower() in answer.lower()


def verdict_per_item(metric, attribute: str, generate) -> list:
    """Ask the judge for one verdict per claim / statement (`generate` runs the stock single-call step).

    An item whose verdict fails twice (invalid JSON, usually a reason that loops until the token cap) is left
    out of the score and listed in `metric.unjudged`, instead of being counted as a failed claim.
    """
    items, verdicts = getattr(metric, attribute), []
    metric.unjudged, metric.item_verdicts = [], []
    try:
        for item in items:
            setattr(metric, attribute, [item])
            for _attempt in range(MEASURE_ATTEMPTS):
                try:
                    answer = generate()
                except Exception:  # the judge's JSON for this item is invalid; retry once
                    continue
                if answer:
                    verdicts.append(answer[0])
                    metric.item_verdicts.append({"item": item, "verdict": str(getattr(answer[0].verdict, "value", answer[0].verdict)),
                                                 "reason": (answer[0].reason or "").strip()})
                    break
            else:
                metric.unjudged.append(item)
    finally:
        setattr(metric, attribute, items)
    return verdicts


class ChunkGroundedFaithfulness(FaithfulnessMetric):
    """DeepEval Faithfulness, adapted so that a small local judge gives a usable score.

    1. The claims are checked against the retrieved chunk texts themselves. The stock metric first condenses
       the chunks into "truths"; a 1B judge condenses 13 chunks into a few duplicated sentences, after which
       every correct claim is judged unsupported.
    2. One verdict is asked per claim (verdict_per_item). Asked for all claims at once, a small judge returns
       fewer verdicts than claims, and the missing ones are silently dropped from the score.
    The claim extraction, the verdict prompt and the score (supported claims / all claims) are DeepEval's.
    """

    def _get_prompt(self, method, *, template_class=None, **kwargs):
        return super()._get_prompt(method, template_class=template_class or "FaithfulnessMetric", **kwargs)

    def _generate_truths(self, retrieval_context, multimodal):
        return list(retrieval_context)

    async def _a_generate_truths(self, retrieval_context, multimodal):
        return list(retrieval_context)

    def _generate_verdicts(self, multimodal):
        return verdict_per_item(self, "claims", lambda: super(ChunkGroundedFaithfulness, self)._generate_verdicts(multimodal))


class PerStatementAnswerRelevancy(AnswerRelevancyMetric):
    """DeepEval Answer Relevancy with one verdict asked per statement (see ChunkGroundedFaithfulness, point 2)."""

    def _get_prompt(self, method, *, template_class=None, **kwargs):
        return super()._get_prompt(method, template_class=template_class or "AnswerRelevancyMetric", **kwargs)

    def _generate_verdicts(self, input, multimodal):
        return verdict_per_item(self, "statements",
                                lambda: super(PerStatementAnswerRelevancy, self)._generate_verdicts(input, multimodal))


def build_metrics(model: OllamaModel, threshold: float) -> list:
    common = dict(model=model, threshold=threshold, async_mode=False, include_reason=True)
    return [ChunkGroundedFaithfulness(**common), PerStatementAnswerRelevancy(**common)]


def score(results: dict[str, dict], ids: list[str], metrics: list) -> None:
    for result_id in ids:
        result = results[result_id]
        result["abstained"] = is_abstention(result["answer"])
        result["abstention_correct"] = result["abstained"] != result["in_project"]
        result["scores"], result["reasons"], result["errors"] = {}, {}, []
        result["verdicts"], result["unjudged"] = {}, {}
        if not result["answer"]:
            result["errors"].append("no answer to score: " + (result["skill_run"].get("error") or "empty answer"))
            print(f"{result_id}: skipped (no answer)", flush=True)
            continue
        test_case = LLMTestCase(
            input=result["question"],
            actual_output=answer_for_judging(result["answer"]),
            expected_output=result["expected_answer"],
            retrieval_context=[chunk_context(c) for c in result["retrieved_chunks"]] or ["(no chunk retrieved)"],
        )
        for metric, name in zip(metrics, METRIC_NAMES):
            failure = ""
            for _attempt in range(MEASURE_ATTEMPTS):
                try:
                    metric.measure(test_case)
                except Exception as error:  # a judge failure for this question; retry, then report it
                    failure = f"{name}: {type(error).__name__}: {error}"
                    continue
                if metric.score is not None and 0.0 <= metric.score <= 1.0:
                    result["scores"][name] = round(metric.score, 4)
                    result["reasons"][name] = (metric.reason or "").strip()
                    result["verdicts"][name] = list(getattr(metric, "item_verdicts", []))
                    result["unjudged"][name] = list(getattr(metric, "unjudged", []))
                    failure = ""
                    break
                failure = f"{name}: judge returned an invalid score {metric.score}"
            if failure:
                result["errors"].append(failure)
        print(f"{result_id}: " + ", ".join(f"{n} = {s:.2f}" for n, s in result["scores"].items())
              + f", abstention {'ok' if result['abstention_correct'] else 'WRONG'}"
              + (f"  [ERROR {'; '.join(result['errors'])}]" if result["errors"] else ""), flush=True)


# ---------------------------------------------------------------- report

def one_line(text: str) -> str:
    return re.sub(r"\s+", " ", text).replace("|", "\\|").strip()


def quote(text: str) -> str:
    return "\n".join("> " + line if line.strip() else ">" for line in text.strip().splitlines())


def verdict(result: dict, threshold: float) -> str:
    if result.get("errors") or len(result.get("scores", {})) < len(METRIC_NAMES):
        return "ERROR"
    passed = all(result["scores"][n] >= threshold for n in METRIC_NAMES) and result["abstention_correct"]
    return "PASS" if passed else "FAIL"


def write_report(results: dict[str, dict], path: Path, model_name: str, threshold: float) -> None:
    rows = list(results.values())
    skill_models = sorted({r["skill_run"].get("model", "") for r in rows if r["skill_run"].get("model")})

    def fmt(result: dict, name: str) -> str:
        return f"{result['scores'][name]:.2f}" if name in result.get("scores", {}) else "n/a"

    lines = [
        "# RAG Evaluation Report - `/project-search`",
        "",
        f"- **Run date:** {date.today().isoformat()}",
        f"- **Questions:** `{DEFAULT_QUESTIONS.relative_to(PROJECT_ROOT).as_posix()}` - "
        f"{sum(r['in_project'] for r in rows)} with an answer in the project, "
        f"{sum(not r['in_project'] for r in rows)} without",
        f"- **System under test:** the `/project-search` skill, run headlessly (`claude -p`, model "
        f"{', '.join(f'`{m}`' for m in skill_models) or 'n/a'}); retrieval by `{QUERY_SCRIPT}`",
        f"- **Judge:** DeepEval `FaithfulnessMetric` and `AnswerRelevancyMetric`, model `{model_name}` (local Ollama)",
        f"- **Pass mark:** {threshold:.2f} on both metrics, and the abstention check must be correct",
        f"- **Raw data:** `{DEFAULT_RESULTS.relative_to(PROJECT_ROOT).as_posix()}` (full chunk texts, run metadata)",
        "",
        "**Metrics**",
        "- **Faithfulness** - share of the answer's claims that the retrieved chunks support (1.00 = no claim from outside the chunks).",
        "- **Answer Relevancy** - share of the answer's statements that address the question.",
        "- **Abstention** - a question whose answer is not in the project must get the skill's "
        "\"No relevant information was found\" reply; an answerable one must not.",
        "",
        "The judge sees the answer without its Sources table and `[n]` markers (citation metadata, not claims). "
        "The answers are kept in full below.",
        "",
        "Both metrics are DeepEval's (same prompts and score formula) with two adaptations for a local judge: "
        "claims are checked against the retrieved chunk texts themselves instead of DeepEval's condensed "
        "\"truths\", and the judge gives one verdict per claim / statement. Under each score, the claims or "
        "statements the judge did not rate `yes` are listed.",
        "",
        "## Scores",
        "",
        "| ID | Question | In project | Chunks | Faithfulness | Answer Relevancy | Abstention | Result |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        abstention = "n/a" if "abstention_correct" not in r else ("correct" if r["abstention_correct"] else "WRONG")
        lines.append(f"| {r['id']} | {one_line(r['question'])} | {'yes' if r['in_project'] else 'no'} | "
                     f"{len(r['retrieved_chunks'])} | {fmt(r, 'Faithfulness')} | {fmt(r, 'Answer Relevancy')} | "
                     f"{abstention} | {verdict(r, threshold)} |")

    scored = [r for r in rows if len(r.get("scores", {})) == len(METRIC_NAMES)]
    if scored:
        averages = {n: sum(r["scores"][n] for r in scored) / len(scored) for n in METRIC_NAMES}
        lines += ["", f"**Average** (over {len(scored)} scored questions): Faithfulness "
                      f"{averages['Faithfulness']:.2f} · Answer Relevancy {averages['Answer Relevancy']:.2f} · "
                      f"abstention correct {sum(r.get('abstention_correct', False) for r in rows)} of {len(rows)} · "
                      f"**{sum(verdict(r, threshold) == 'PASS' for r in rows)} of {len(rows)}** questions pass."]
        for group, label in ((True, "with an answer in the project"), (False, "without an answer in the project")):
            members = [r for r in scored if r["in_project"] == group]
            if members:
                lines.append(f"- Questions {label}: Faithfulness "
                             f"{sum(r['scores']['Faithfulness'] for r in members) / len(members):.2f}, "
                             f"Answer Relevancy {sum(r['scores']['Answer Relevancy'] for r in members) / len(members):.2f}")

    # A human review of the judge's verdicts is kept between these markers across re-runs.
    previous = path.read_text(encoding="utf-8") if path.exists() else ""
    review = re.search(re.escape(REVIEW_START) + r".*?" + re.escape(REVIEW_END), previous, re.S)
    lines += ["", review.group(0) if review else
              f"{REVIEW_START}\n## Manual review\n\n_Not reviewed yet: check the judge's verdicts below against the "
              f"chunks and record the findings here (this block is kept when the report is regenerated)._\n{REVIEW_END}"]

    lines += ["", "## Questions", ""]
    for r in rows:
        lines += [f"### {r['id']} - {r['question']}", "",
                  f"- **In project:** {'yes' if r['in_project'] else 'no'} · **Result:** {verdict(r, threshold)}",
                  f"- **Expected answer:** {r['expected_answer']}", ""]
        for name in METRIC_NAMES:
            if name in r.get("reasons", {}):
                lines.append(f"- **{name} ({fmt(r, name)}):** {one_line(r['reasons'][name])}")
                for verdict_row in r.get("verdicts", {}).get(name, []):
                    if verdict_row["verdict"] != "yes":
                        lines.append(f"  - _{verdict_row['verdict']}_: \"{one_line(verdict_row['item'])}\""
                                     + (f" - {one_line(verdict_row['reason'])}" if verdict_row["reason"] else ""))
                for item in r.get("unjudged", {}).get(name, []):
                    lines.append(f"  - _not judged (invalid judge output twice, left out of the score)_: \"{one_line(item)}\"")
        for error in r.get("errors", []):
            lines.append(f"- **Error:** {one_line(error)}")
        if r.get("retrieval_error"):
            lines.append(f"- **Retrieval error:** {one_line(r['retrieval_error'])}")
        lines += ["", "**Answer (skill output):**", "", quote(r["answer"] or "(no answer)"), "",
                  f"<details><summary>Retrieved chunks ({len(r['retrieved_chunks'])})</summary>", ""]
        for chunk in r["retrieved_chunks"]:
            label = chunk["id"] if chunk["id"] != "(none)" else f"(no ID) {chunk['section']}"
            lines += [f"**[{chunk['number']}]** `{chunk['source']}` - {label} - _{chunk['retrieved_by']}_", "",
                      "```text", chunk["text"].replace("```", "'''"), "```", ""]
        lines += ["</details>", ""]

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")


# ---------------------------------------------------------------- main

def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--stage", choices=["all", "collect", "score", "report"], default="all",
                        help="report: rebuild the report from the saved results, without the judge")
    parser.add_argument("--questions", type=Path, default=DEFAULT_QUESTIONS)
    parser.add_argument("--results", type=Path, default=DEFAULT_RESULTS)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    parser.add_argument("--only", nargs="*", help="process only these question IDs (others keep their saved results)")
    args = parser.parse_args()

    questions = json.loads(args.questions.read_text(encoding="utf-8"))
    if args.only:
        questions = [q for q in questions if q["id"] in set(args.only)]
    if not questions:
        print("ERROR: no questions selected.", file=sys.stderr)
        return 1

    results: dict[str, dict] = {}
    if args.results.exists():
        results = {r["id"]: r for r in json.loads(args.results.read_text(encoding="utf-8"))}

    def save() -> None:
        order = [q["id"] for q in json.loads(args.questions.read_text(encoding="utf-8"))]
        ordered = sorted(results.values(), key=lambda r: order.index(r["id"]) if r["id"] in order else len(order))
        args.results.parent.mkdir(parents=True, exist_ok=True)
        args.results.write_text(json.dumps(ordered, ensure_ascii=False, indent=2), encoding="utf-8")

    if args.stage in ("all", "collect"):
        collect(questions, results, int(os.getenv("EVAL_SKILL_TIMEOUT_SECONDS") or 600))
        save()

    model_name = os.getenv("EVAL_RAG_JUDGE_MODEL") or "qwen2.5:7b"
    threshold = float(os.getenv("EVAL_THRESHOLD") or 0.7)
    if args.stage in ("all", "score"):
        missing = [q["id"] for q in questions if q["id"] not in results]
        if missing:
            print(f"ERROR: no collected answer for {', '.join(missing)}; run --stage collect first.", file=sys.stderr)
            return 1
        host = os.getenv("EVAL_OLLAMA_HOST") or os.getenv("OLLAMA_HOST") or "http://127.0.0.1:11434"
        context_tokens = int(os.getenv("EVAL_JUDGE_CONTEXT_TOKENS") or 16384)
        max_tokens = int(os.getenv("EVAL_JUDGE_MAX_TOKENS") or 2048)
        print(f"Scoring {len(questions)} answers with {model_name} at {host}", flush=True)
        judge = OllamaModel(model=model_name, base_url=host, temperature=0,
                            generation_kwargs={"num_ctx": context_tokens, "num_predict": max_tokens,
                                               "repeat_penalty": 1.15})
        score(results, [q["id"] for q in questions], build_metrics(judge, threshold))
        for question in questions:
            results[question["id"]]["judge_model"] = model_name
        save()

    if args.stage in ("all", "score", "report"):
        ordered = {r["id"]: r for r in json.loads(args.results.read_text(encoding="utf-8"))}
        judges = sorted({r.get("judge_model") or model_name for r in ordered.values() if r.get("scores")})
        write_report(ordered, args.report.resolve(), ", ".join(judges) or model_name, threshold)
        print(f"Report written to {args.report}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
