import argparse
import asyncio
import json
import re
import sys
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

BACKEND_DIR = Path(__file__).resolve().parents[2]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.pipeline.runner import AblationMode, NL2SQLPipeline


EVAL_DIR = Path(__file__).resolve().parent
DEFAULT_CASES = EVAL_DIR / "test_cases.json"
DEFAULT_OUT = EVAL_DIR / "results"
MODES: tuple[AblationMode, ...] = (
    "full",
    "no_schema_linking",
    "no_query_plan",
    "no_correction",
)


@dataclass
class CaseResult:
    mode: str
    case_id: str
    difficulty: str
    question: str
    sql: str
    sql_success: bool
    selected_tables: list[str]
    row_count: int
    table_hit_rate: float
    keyword_hit_rate: float
    row_count_ok: bool
    passed: bool
    duration_ms: int
    total_agent_ms: int
    total_tokens: int
    trace_count: int
    error: str = ""


def normalize_sql(sql: str) -> str:
    return re.sub(r"\s+", " ", sql or "").strip().lower()


def keyword_hit_rate(sql: str, expected_keywords: list[str]) -> float:
    if not expected_keywords:
        return 1.0
    normalized = normalize_sql(sql)
    hits = sum(1 for kw in expected_keywords if kw.lower() in normalized)
    return hits / len(expected_keywords)


def table_hit_rate(sql: str, expected_tables: list[str]) -> float:
    if not expected_tables:
        return 1.0
    normalized = normalize_sql(sql)
    hits = 0
    for table in expected_tables:
        if re.search(rf"\b{re.escape(table.lower())}\b", normalized):
            hits += 1
    return hits / len(expected_tables)


def parse_row_count(sql_result: str) -> int:
    if not sql_result:
        return 0
    lines = [line for line in sql_result.splitlines() if line.strip()]
    if not lines:
        return 0
    data_lines = lines[1:]
    if data_lines and data_lines[-1].startswith("... ("):
        data_lines = data_lines[:-1]
    return len(data_lines)


def row_count_ok(case: dict[str, Any], row_count: int) -> bool:
    if "expected_row_count" in case:
        return row_count == int(case["expected_row_count"])
    if "expected_row_count_min" in case:
        return row_count >= int(case["expected_row_count_min"])
    return True


def case_passed(case: dict[str, Any], sql: str, sql_success: bool, row_count: int) -> bool:
    return (
        sql_success
        and table_hit_rate(sql, case.get("expected_tables", [])) == 1.0
        and keyword_hit_rate(sql, case.get("expected_sql_keywords", [])) == 1.0
        and row_count_ok(case, row_count)
    )


async def run_case(
    pipeline: NL2SQLPipeline,
    case: dict[str, Any],
    mode: AblationMode,
) -> CaseResult:
    start = time.perf_counter()
    error = ""
    try:
        state = await pipeline.run(
            question=case["question"],
            session_id=f"eval-{mode}-{case['id']}",
            ablation_mode=mode,
        )
        duration_ms = int((time.perf_counter() - start) * 1000)
        sql = state.final_sql()
        row_count = parse_row_count(state.sql_result)
        passed = case_passed(case, sql, state.sql_success, row_count)
        return CaseResult(
            mode=mode,
            case_id=case["id"],
            difficulty=case.get("difficulty", ""),
            question=case["question"],
            sql=sql,
            sql_success=state.sql_success,
            selected_tables=state.selected_tables,
            row_count=row_count,
            table_hit_rate=table_hit_rate(sql, case.get("expected_tables", [])),
            keyword_hit_rate=keyword_hit_rate(sql, case.get("expected_sql_keywords", [])),
            row_count_ok=row_count_ok(case, row_count),
            passed=passed,
            duration_ms=duration_ms,
            total_agent_ms=sum(t.duration_ms for t in state.traces),
            total_tokens=state.total_tokens,
            trace_count=len(state.traces),
            error=state.sql_error,
        )
    except Exception as exc:
        duration_ms = int((time.perf_counter() - start) * 1000)
        error = f"{type(exc).__name__}: {exc}"
        return CaseResult(
            mode=mode,
            case_id=case["id"],
            difficulty=case.get("difficulty", ""),
            question=case["question"],
            sql="",
            sql_success=False,
            selected_tables=[],
            row_count=0,
            table_hit_rate=0.0,
            keyword_hit_rate=0.0,
            row_count_ok=False,
            passed=False,
            duration_ms=duration_ms,
            total_agent_ms=0,
            total_tokens=0,
            trace_count=0,
            error=error,
        )


def summarize(results: list[CaseResult]) -> list[dict[str, Any]]:
    summary: list[dict[str, Any]] = []
    for mode in sorted({r.mode for r in results}, key=lambda m: MODES.index(m)):  # type: ignore[arg-type]
        group = [r for r in results if r.mode == mode]
        hard = [r for r in group if r.difficulty == "hard"]
        total = len(group) or 1
        summary.append({
            "mode": mode,
            "cases": len(group),
            "pass_rate": round(sum(r.passed for r in group) / total, 4),
            "sql_success_rate": round(sum(r.sql_success for r in group) / total, 4),
            "avg_table_hit_rate": round(sum(r.table_hit_rate for r in group) / total, 4),
            "avg_keyword_hit_rate": round(sum(r.keyword_hit_rate for r in group) / total, 4),
            "row_count_ok_rate": round(sum(r.row_count_ok for r in group) / total, 4),
            "hard_pass_rate": round(sum(r.passed for r in hard) / len(hard), 4) if hard else None,
            "avg_duration_ms": round(sum(r.duration_ms for r in group) / total, 1),
            "avg_agent_ms": round(sum(r.total_agent_ms for r in group) / total, 1),
            "avg_tokens": round(sum(r.total_tokens for r in group) / total, 1),
        })
    return summary


def format_pct(value: float | None) -> str:
    if value is None:
        return "-"
    return f"{value * 100:.1f}%"


def write_markdown(summary: list[dict[str, Any]], results: list[CaseResult], path: Path) -> None:
    lines = [
        "# NL2SQL Ablation Evaluation",
        "",
        "## Summary",
        "",
        "| Mode | Cases | Pass | SQL Success | Table Hit | Keyword Hit | Row Count OK | Hard Pass | Avg Duration |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in summary:
        lines.append(
            "| {mode} | {cases} | {pass_rate} | {sql_success_rate} | {avg_table_hit_rate} | "
            "{avg_keyword_hit_rate} | {row_count_ok_rate} | {hard_pass_rate} | {avg_duration_ms}ms |".format(
                mode=row["mode"],
                cases=row["cases"],
                pass_rate=format_pct(row["pass_rate"]),
                sql_success_rate=format_pct(row["sql_success_rate"]),
                avg_table_hit_rate=format_pct(row["avg_table_hit_rate"]),
                avg_keyword_hit_rate=format_pct(row["avg_keyword_hit_rate"]),
                row_count_ok_rate=format_pct(row["row_count_ok_rate"]),
                hard_pass_rate=format_pct(row["hard_pass_rate"]),
                avg_duration_ms=row["avg_duration_ms"],
            )
        )

    lines.extend([
        "",
        "## Failures",
        "",
        "| Mode | Case | Difficulty | SQL Success | Table Hit | Keyword Hit | Row Count OK | Error |",
        "|---|---|---|---:|---:|---:|---:|---|",
    ])
    for r in results:
        if r.passed:
            continue
        lines.append(
            f"| {r.mode} | {r.case_id} | {r.difficulty} | {r.sql_success} | "
            f"{format_pct(r.table_hit_rate)} | {format_pct(r.keyword_hit_rate)} | "
            f"{r.row_count_ok} | {r.error[:120].replace('|', '/')} |"
        )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


async def run_eval(cases_path: Path, modes: tuple[AblationMode, ...], limit: int | None) -> dict[str, Any]:
    cases = json.loads(cases_path.read_text(encoding="utf-8"))
    if limit is not None:
        cases = cases[:limit]
    pipeline = NL2SQLPipeline()
    results: list[CaseResult] = []
    for mode in modes:
        for case in cases:
            print(f"[eval] mode={mode} case={case['id']} difficulty={case.get('difficulty', '')}")
            results.append(await run_case(pipeline, case, mode))
    return {
        "summary": summarize(results),
        "results": [asdict(r) for r in results],
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run NL2SQL ablation evaluation.")
    parser.add_argument("--cases", type=Path, default=DEFAULT_CASES)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument(
        "--modes",
        nargs="+",
        choices=MODES,
        default=list(MODES),
        help="Ablation modes to run.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    payload = asyncio.run(run_eval(args.cases, tuple(args.modes), args.limit))
    json_path = args.out_dir / "ablation_results.json"
    md_path = args.out_dir / "ablation_results.md"
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    write_markdown(
        payload["summary"],
        [CaseResult(**item) for item in payload["results"]],
        md_path,
    )
    print(json.dumps(payload["summary"], ensure_ascii=False, indent=2))
    print(f"[eval] wrote {json_path}")
    print(f"[eval] wrote {md_path}")


if __name__ == "__main__":
    main()
