"""Evaluate test-case documents against their requirements with DeepEval.

For every test case in a feature file (default: docs/test-cases/addItem.md) the
script finds the requirement(s) named on its "Requirement:" line in
docs/specs/requirements.md and scores it with two G-Eval metrics:

  * Requirement Faithfulness  - the case verifies the requirement and does not
                                 invent behavior the requirement does not state.
  * Expected Result Verifiability - the expected results are specific,
                                 observable and checkable as pass / fail.

The judge is a local Ollama model, so nothing leaves the machine. Configure it
in .env (all optional):

  EVAL_JUDGE_MODEL   Ollama model name           (default: deepseek-r1:1.5b)
  EVAL_OLLAMA_HOST   Ollama server URL           (default: OLLAMA_HOST or http://127.0.0.1:11434)
  EVAL_THRESHOLD     pass mark per metric, 0-1   (default: 0.7)
  EVAL_CALL_TIMEOUT_SECONDS  limit per judge call (default: 300)

Usage:
    python tools/eval/evaluate_test_cases.py
    python tools/eval/evaluate_test_cases.py --test-cases docs/test-cases/addItem.md --only TC-ADDITEM-08
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from dataclasses import dataclass, field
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
MEASURE_ATTEMPTS = 2  # one retry per metric when the judge times out or returns an invalid score

from deepeval.metrics import GEval  # noqa: E402
from deepeval.models import OllamaModel  # noqa: E402
from deepeval.test_case import LLMTestCase, SingleTurnParams  # noqa: E402

DEFAULT_TEST_CASES = PROJECT_ROOT / "docs" / "test-cases" / "addItem.md"
DEFAULT_REQUIREMENTS = PROJECT_ROOT / "docs" / "specs" / "requirements.md"
DEFAULT_REPORT = PROJECT_ROOT / "docs" / "eval" / "test-cases-report.md"

# The judge sees DeepEval's "input" / "actual output" fields; small models otherwise read the test case as the
# result of a test run ("the dialog remained open, so it failed"). Every metric starts by stating what it reviews.
DOCUMENT_REVIEW_STEP = (
    "The input is a product requirement. The actual output is a test-case DOCUMENT written to verify it; it is "
    "NOT the result of running a test. Nothing was executed: judge only how the document is written. An expected "
    "result such as 'the dialog remains open' is what the tester will check, not an observed failure."
)

FAITHFULNESS_STEPS = [
    DOCUMENT_REVIEW_STEP,
    "Read the requirement in the input and list the behaviors, rules and limits it states.",
    "Read every step and expected result of the test case in the actual output.",
    "UI labels, button names, test data values, preconditions and navigation steps are not behavior: do not penalize them.",
    "Observable checks that confirm the requirement's effect (a dialog closes, the new item appears, a value is stored) are faithful.",
    "Penalize every expected result that asserts a rule, limit, message or effect the requirement does not state or imply, or that contradicts it.",
    "Penalize heavily if the test case does not actually verify the behavior of the requirement it names.",
]

VERIFIABILITY_STEPS = [
    DOCUMENT_REVIEW_STEP,
    "Read every expected result of the test case in the actual output.",
    "Each expected result must be one observable outcome a tester can mark pass or fail: an exact value, text, state, count or response code.",
    "Penalize vague wording such as 'works', 'correctly', 'as expected', 'appropriate' or 'successfully' without a concrete check.",
    "Penalize an expected result that leaves out a concrete value that is known from the test data.",
    "Penalize if the expected results do not check the behavior the test case title promises (for example, a case about a field value that never checks the value).",
]


@dataclass
class TestCaseBlock:
    tc_id: str
    title: str
    requirement_ids: list[str]
    text: str


@dataclass
class EvalRow:
    case: TestCaseBlock
    scores: dict[str, float] = field(default_factory=dict)
    reasons: dict[str, str] = field(default_factory=dict)
    error: str = ""


def parse_requirements(path: Path) -> dict[str, str]:
    """Map every requirement ID (including each part of a merged ID) to its text."""
    requirements: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) < 3 or not re.match(r"^(FR|REQ)-", cells[0]):
            continue
        for requirement_id in cells[0].split(" / "):
            requirements[requirement_id.strip()] = f"{cells[0]} ({cells[1]}): {cells[2]}"
    return requirements


def parse_test_cases(path: Path) -> tuple[list[TestCaseBlock], str]:
    """Return the test-case blocks and the shared context (preconditions + test data definitions)."""
    text = path.read_text(encoding="utf-8")
    shared = re.search(r"## Shared preconditions.*?(?=\n## Skipped scenarios)", text, re.S)
    shared_context = shared.group(0).replace("---", "").strip() if shared else ""

    cases: list[TestCaseBlock] = []
    for block in re.split(r"\n(?=### TC-)", text)[1:]:
        block = block.split("\n---")[0].split("\n## ")[0].strip()
        heading = re.match(r"### (TC-[A-Z]+-\d+)\s*[—-]\s*(.+)", block)
        requirement_line = re.search(r"\*\*Requirement:\*\*\s*(.+)", block)
        if not heading or not requirement_line:
            continue
        requirement_ids = [part.strip() for part in requirement_line.group(1).split(",")]
        cases.append(TestCaseBlock(heading.group(1), heading.group(2).strip(), requirement_ids, block))
    return cases, shared_context


def build_metrics(model: OllamaModel, threshold: float) -> list[GEval]:
    common = dict(
        evaluation_params=[SingleTurnParams.INPUT, SingleTurnParams.ACTUAL_OUTPUT],
        model=model,
        threshold=threshold,
        async_mode=False,
    )
    return [
        GEval(name="Requirement Faithfulness", evaluation_steps=FAITHFULNESS_STEPS, **common),
        GEval(name="Expected Result Verifiability", evaluation_steps=VERIFIABILITY_STEPS, **common),
    ]


def evaluate(cases: list[TestCaseBlock], requirements: dict[str, str], shared_context: str,
             metrics: list[GEval]) -> list[EvalRow]:
    rows: list[EvalRow] = []
    for case in cases:
        row = EvalRow(case)
        missing = [rid for rid in case.requirement_ids if rid not in requirements]
        if missing:
            row.error = f"requirement not found in requirements.md: {', '.join(missing)}"
            rows.append(row)
            continue
        requirement_text = "\n".join(requirements[rid] for rid in case.requirement_ids)
        test_case = LLMTestCase(
            input=f"Requirement(s) the test case must verify:\n{requirement_text}",
            actual_output=(f"Test-case document to review (not a test run result):\n\n{case.text}"
                           f"\n\nShared context of the feature file:\n{shared_context}"),
        )
        errors: list[str] = []
        for metric in metrics:
            failure = ""
            for _attempt in range(MEASURE_ATTEMPTS):
                try:
                    metric.measure(test_case)
                except Exception as error:  # a judge failure for this case; retry, then report it
                    failure = f"{metric.name}: {type(error).__name__}: {error}"
                    continue
                if 0.0 <= metric.score <= 1.0:
                    row.scores[metric.name] = metric.score
                    row.reasons[metric.name] = (metric.reason or "").strip()
                    failure = ""
                    break
                # The judge answered outside the 0-10 scale; DeepEval passes that through (e.g. 12/10 = 1.20).
                failure = f"{metric.name}: judge returned an out-of-range score {metric.score:.2f}"
            if failure:
                errors.append(failure)
        row.error = "; ".join(errors)
        print(f"{case.tc_id}: " + ", ".join(f"{n} = {s:.2f}" for n, s in row.scores.items())
              + (f"  [ERROR {row.error}]" if row.error else ""), flush=True)
        rows.append(row)
    return rows


def one_line(text: str) -> str:
    return re.sub(r"\s+", " ", text).replace("|", "\\|").strip()


def write_report(rows: list[EvalRow], metric_names: list[str], path: Path, test_cases_path: Path,
                 model_name: str, threshold: float) -> None:
    def fmt(row: EvalRow, name: str) -> str:
        return f"{row.scores[name]:.2f}" if name in row.scores else "n/a"

    def verdict(row: EvalRow) -> str:
        if row.error or len(row.scores) < len(metric_names):
            return "ERROR"
        return "PASS" if all(row.scores[n] >= threshold for n in metric_names) else "FAIL"

    lines = [
        "# Test-Case Evaluation Report",
        "",
        f"- **Test cases:** `{test_cases_path.relative_to(PROJECT_ROOT).as_posix()}`",
        f"- **Requirements:** `{DEFAULT_REQUIREMENTS.relative_to(PROJECT_ROOT).as_posix()}`",
        f"- **Run date:** {date.today().isoformat()}",
        f"- **Tool:** DeepEval G-Eval, judge model `{model_name}` (local Ollama)",
        f"- **Pass mark:** {threshold:.2f} on both metrics (scores range 0-1)",
        "",
        "**Metrics**",
        "- **Faithfulness** - the case verifies the behavior of its requirement and invents no rule, limit, message or effect the requirement does not state.",
        "- **Verifiability** - every expected result is a specific, observable outcome that can be marked pass or fail.",
        "",
        "## Scores per test case",
        "",
        "| TC ID | Requirement(s) | Faithfulness | Verifiability | Result |",
        "|---|---|---|---|---|",
    ]
    for row in rows:
        lines.append(f"| {row.case.tc_id} | {', '.join(row.case.requirement_ids)} | "
                     + " | ".join(fmt(row, n) for n in metric_names) + f" | {verdict(row)} |")

    scored = [r for r in rows if len(r.scores) == len(metric_names)]
    if scored:
        averages = [sum(r.scores[n] for r in scored) / len(scored) for n in metric_names]
        passed = sum(verdict(r) == "PASS" for r in rows)
        lines += ["", f"**Average:** Faithfulness {averages[0]:.2f} · Verifiability {averages[1]:.2f} · "
                      f"**{passed} of {len(rows)}** cases pass both metrics."]

    lines += ["", "## Judge reasons", ""]
    for row in rows:
        lines.append(f"### {row.case.tc_id} - {row.case.title}")
        lines.append("")
        for name in metric_names:
            if name in row.reasons:
                lines.append(f"- **{name} ({fmt(row, name)}):** {one_line(row.reasons[name])}")
        if row.error:
            lines.append(f"- **Error:** {one_line(row.error)}")
        lines.append("")

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--test-cases", type=Path, default=DEFAULT_TEST_CASES)
    parser.add_argument("--requirements", type=Path, default=DEFAULT_REQUIREMENTS)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    parser.add_argument("--only", nargs="*", help="evaluate only these TC IDs")
    args = parser.parse_args()

    model_name = os.getenv("EVAL_JUDGE_MODEL") or "deepseek-r1:1.5b"
    host = os.getenv("EVAL_OLLAMA_HOST") or os.getenv("OLLAMA_HOST") or "http://127.0.0.1:11434"
    threshold = float(os.getenv("EVAL_THRESHOLD") or 0.7)

    requirements = parse_requirements(args.requirements)
    cases, shared_context = parse_test_cases(args.test_cases.resolve())
    if args.only:
        cases = [c for c in cases if c.tc_id in set(args.only)]
    if not cases:
        print("ERROR: no test cases found.", file=sys.stderr)
        return 1

    print(f"Evaluating {len(cases)} test cases with {model_name} at {host}", flush=True)
    metrics = build_metrics(OllamaModel(model=model_name, base_url=host, temperature=0), threshold)
    rows = evaluate(cases, requirements, shared_context, metrics)
    write_report(rows, [m.name for m in metrics], args.report.resolve(), args.test_cases.resolve(),
                 model_name, threshold)
    print(f"Report written to {args.report}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
