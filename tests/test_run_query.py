import subprocess
import sys
from datetime import datetime
from pathlib import Path

import pytest

from src.run_query import (
    QueryRequest,
    build_graphrag_command,
    format_result_document,
    run_query,
    save_result,
)

FIXED_RUN_TIME = datetime(2026, 7, 2, 15, 30, 45)


@pytest.fixture
def global_request() -> QueryRequest:
    return QueryRequest(query_text="What is TapType?", method="global", community_level=None)


def test_build_graphrag_command_includes_method_and_query(global_request: QueryRequest) -> None:
    command = build_graphrag_command(global_request, Path("C:/project"))

    assert command[:3] == [sys.executable, "-m", "graphrag"]
    assert "query" in command
    assert command[command.index("--method") + 1] == "global"
    assert command[command.index("--query") + 1] == "What is TapType?"
    assert command[command.index("--root") + 1] == str(Path("C:/project"))


def test_build_graphrag_command_omits_community_level_when_none(
    global_request: QueryRequest,
) -> None:
    command = build_graphrag_command(global_request, Path("C:/project"))

    assert "--community-level" not in command


def test_build_graphrag_command_adds_community_level() -> None:
    request = QueryRequest(query_text="themes?", method="global", community_level=1)

    command = build_graphrag_command(request, Path("C:/project"))

    assert command[command.index("--community-level") + 1] == "1"


def test_format_result_document_contains_metadata_and_answer(
    global_request: QueryRequest,
) -> None:
    document = format_result_document(global_request, "The answer.", FIXED_RUN_TIME)

    assert "**Date:** 2026-07-02 15:30:45" in document
    assert "**Method:** global" in document
    assert "**Query:** What is TapType?" in document
    assert document.rstrip().endswith("The answer.")


def test_format_result_document_shows_community_level() -> None:
    request = QueryRequest(query_text="themes?", method="global", community_level=1)

    document = format_result_document(request, "answer", FIXED_RUN_TIME)

    assert "**Method:** global (community level 1)" in document


def test_save_result_writes_timestamped_file(tmp_path: Path) -> None:
    results_dir = tmp_path / "results"

    result_path = save_result("document body", "global", FIXED_RUN_TIME, results_dir)

    assert result_path == results_dir / "2026-07-02_153045_global.md"
    assert result_path.read_text(encoding="utf-8") == "document body"


def test_run_query_returns_stdout(global_request: QueryRequest, mocker) -> None:
    completed = subprocess.CompletedProcess(args=[], returncode=0, stdout="the answer\n", stderr="")
    mocked_run = mocker.patch("src.run_query.subprocess.run", return_value=completed)

    answer = run_query(global_request, Path("C:/project"))

    assert answer == "the answer"
    mocked_run.assert_called_once_with(
        build_graphrag_command(global_request, Path("C:/project")),
        capture_output=True,
        text=True,
        check=True,
    )
