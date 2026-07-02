"""Run a GraphRAG query and save the answer to a timestamped file in results/."""

from __future__ import annotations

import argparse
import subprocess
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = PROJECT_ROOT / "results"


@dataclass(frozen=True)
class QueryRequest:
    query_text: str
    method: str
    community_level: int | None


def build_graphrag_command(request: QueryRequest, project_root: Path) -> list[str]:
    command = [
        sys.executable,
        "-m",
        "graphrag",
        "query",
        "--root",
        str(project_root),
        "--method",
        request.method,
        "--query",
        request.query_text,
    ]
    if request.community_level is not None:
        command.extend(["--community-level", str(request.community_level)])
    return command


def run_query(request: QueryRequest, project_root: Path) -> str:
    completed_process = subprocess.run(
        build_graphrag_command(request, project_root),
        capture_output=True,
        text=True,
        check=True,
    )
    return completed_process.stdout.strip()


def format_result_document(request: QueryRequest, answer: str, run_time: datetime) -> str:
    method_label = request.method
    if request.community_level is not None:
        method_label += f" (community level {request.community_level})"
    return (
        "# GraphRAG Query Result\n"
        "\n"
        f"- **Date:** {run_time:%Y-%m-%d %H:%M:%S}\n"
        f"- **Method:** {method_label}\n"
        f"- **Query:** {request.query_text}\n"
        "\n"
        "---\n"
        "\n"
        f"{answer}\n"
    )


def save_result(document: str, method: str, run_time: datetime, results_dir: Path) -> Path:
    results_dir.mkdir(exist_ok=True)
    result_path = results_dir / f"{run_time:%Y-%m-%d_%H%M%S}_{method}.md"
    result_path.write_text(document, encoding="utf-8")
    return result_path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", help="The question to ask the index.")
    parser.add_argument(
        "--method",
        default="global",
        choices=["global", "local", "drift", "basic"],
        help="GraphRAG search method (default: global).",
    )
    parser.add_argument(
        "--community-level",
        type=int,
        default=None,
        help="Restrict global search to communities at or below this level.",
    )
    parsed_args = parser.parse_args()

    request = QueryRequest(
        query_text=parsed_args.query,
        method=parsed_args.method,
        community_level=parsed_args.community_level,
    )
    try:
        answer = run_query(request, PROJECT_ROOT)
    except subprocess.CalledProcessError as error:
        sys.stderr.write(error.stderr or "graphrag query failed\n")
        raise SystemExit(error.returncode)

    run_time = datetime.now()
    document = format_result_document(request, answer, run_time)
    result_path = save_result(document, request.method, run_time, RESULTS_DIR)
    print(answer)
    print(f"\nSaved to {result_path}")


if __name__ == "__main__":
    main()
