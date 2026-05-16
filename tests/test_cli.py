"""End-to-end tests of the interactive CLI using stream stubs."""

from __future__ import annotations

import io
from pathlib import Path

from ai_act_navigator.cli import build_parser, run_interactive
from ai_act_navigator.questions import (
    DEFINITION_QUESTIONS,
    GPAI_QUESTIONS,
    HIGH_RISK_QUESTIONS,
    PROHIBITED_QUESTIONS,
    TRANSPARENCY_QUESTIONS,
)


def _build_answers(yes_keys: set[str]) -> str:
    """Build a newline-separated answer string for the full question flow."""
    sections = [
        DEFINITION_QUESTIONS,
        PROHIBITED_QUESTIONS,
        HIGH_RISK_QUESTIONS,
        GPAI_QUESTIONS,
        TRANSPARENCY_QUESTIONS,
    ]
    lines: list[str] = []
    for section in sections:
        for q in section:
            lines.append("y" if q.key in yes_keys else "n")
    return "\n".join(lines) + "\n"


def test_cli_minimal_risk_path(tmp_path: Path):
    inp = io.StringIO(_build_answers({"is_ai_system"}))
    out = io.StringIO()
    rc = run_interactive(stream_in=inp, stream_out=out)
    assert rc == 0
    rendered = out.getvalue()
    assert "Minimal risk" in rendered


def test_cli_writes_markdown_report(tmp_path: Path):
    report = tmp_path / "report.md"
    inp = io.StringIO(_build_answers({"is_ai_system", "transp_chatbot"}))
    out = io.StringIO()
    rc = run_interactive(stream_in=inp, stream_out=out, output_path=report, system_name="MyBot")
    assert rc == 0
    assert report.exists()
    body = report.read_text(encoding="utf-8")
    assert "EU AI Act risk classification: MyBot" in body
    assert "Limited risk" in body
    assert "Art. 50" in body


def test_cli_returns_nonzero_for_high_risk():
    inp = io.StringIO(_build_answers({"is_ai_system", "hr_annex3_employment"}))
    out = io.StringIO()
    rc = run_interactive(stream_in=inp, stream_out=out)
    assert rc == 1
    assert "High-risk" in out.getvalue()


def test_cli_returns_two_for_prohibited():
    inp = io.StringIO(_build_answers({"is_ai_system", "prohibited_social_scoring"}))
    out = io.StringIO()
    rc = run_interactive(stream_in=inp, stream_out=out)
    assert rc == 2
    assert "Prohibited" in out.getvalue()


def test_cli_help_token_continues_loop():
    """Typing '?' should re-prompt without consuming the question."""
    # Sequence: '?' then 'n' for the very first question; then 'n' for the rest.
    n_questions = (
        len(DEFINITION_QUESTIONS)
        + len(PROHIBITED_QUESTIONS)
        + len(HIGH_RISK_QUESTIONS)
        + len(GPAI_QUESTIONS)
        + len(TRANSPARENCY_QUESTIONS)
    )
    # First question has gpai_systemic-style help, but DEFINITION's first
    # question carries help text too -- use that.
    answers = ["?", "y"]  # ? on is_ai_system, then yes
    answers += ["n"] * (n_questions - 1)
    inp = io.StringIO("\n".join(answers) + "\n")
    out = io.StringIO()
    rc = run_interactive(stream_in=inp, stream_out=out)
    assert rc == 0
    text = out.getvalue()
    assert "help:" in text


def test_cli_eof_in_scope_question_treats_as_default_no():
    inp = io.StringIO("")  # immediate EOF
    out = io.StringIO()
    rc = run_interactive(stream_in=inp, stream_out=out)
    # default_no=True for the scope question -> answered 'no' -> out of scope
    assert rc == 0
    assert "Out of scope" in out.getvalue()


def test_parser_has_version_flag():
    parser = build_parser()
    # argparse exits on --version; capture it.
    import pytest

    with pytest.raises(SystemExit):
        parser.parse_args(["--version"])
