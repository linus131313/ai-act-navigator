"""Interactive terminal walkthrough.

The CLI deliberately uses only the standard library so the tool runs
anywhere Python 3.10+ runs without extra installs.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from ai_act_navigator import __version__
from ai_act_navigator.classifier import RiskTier, classify
from ai_act_navigator.questions import (
    DEFINITION_QUESTIONS,
    GPAI_QUESTIONS,
    HIGH_RISK_QUESTIONS,
    PROHIBITED_QUESTIONS,
    TRANSPARENCY_QUESTIONS,
    Answers,
    Question,
)
from ai_act_navigator.report import to_markdown


TRUE_TOKENS = {"y", "yes", "j", "ja", "true", "1"}
FALSE_TOKENS = {"n", "no", "nein", "false", "0", ""}


def _ask_bool(q: Question, stream_in=sys.stdin, stream_out=sys.stdout) -> bool:
    """Prompt for a yes/no answer with help support."""
    while True:
        stream_out.write(f"\n[{q.key}] {q.prompt}\n")
        suffix = "[y/N/?]" if q.default_no else "[Y/n/?]"
        stream_out.write(f"  {suffix} ")
        stream_out.flush()
        line = stream_in.readline()
        if not line:
            return not q.default_no  # EOF -> treat as default
        token = line.strip().lower()
        if token == "?":
            if q.help:
                stream_out.write(f"  help: {q.help}\n")
            else:
                stream_out.write("  (no extra guidance for this question)\n")
            continue
        if token in TRUE_TOKENS:
            return True
        if token in FALSE_TOKENS:
            return False
        stream_out.write("  Please answer y, n, or ? for help.\n")


def _ask_section(
    title: str,
    questions: list[Question],
    answers: Answers,
    stream_in,
    stream_out,
) -> None:
    stream_out.write(f"\n--- {title} ---\n")
    for q in questions:
        answers.set(q.key, _ask_bool(q, stream_in, stream_out))


def _tier_exit_code(tier: RiskTier) -> int:
    if tier == RiskTier.PROHIBITED:
        return 2
    if tier == RiskTier.HIGH_RISK:
        return 1
    return 0


def _finish(
    answers: Answers,
    stream_out,
    output_path: Path | None,
    system_name: str | None,
) -> int:
    cls = classify(answers)
    stream_out.write("\n" + cls.render() + "\n")
    if output_path:
        output_path.write_text(to_markdown(cls, system_name), encoding="utf-8")
        stream_out.write(f"\nReport written to {output_path}\n")
    return _tier_exit_code(cls.tier)


def run_interactive(
    stream_in=sys.stdin,
    stream_out=sys.stdout,
    output_path: Path | None = None,
    system_name: str | None = None,
) -> int:
    stream_out.write(
        "ai-act-navigator: interactive EU AI Act risk-tier walkthrough.\n"
        "Answer y / n for each question. Type ? for guidance.\n"
    )

    answers = Answers()

    _ask_section("Scope", DEFINITION_QUESTIONS, answers, stream_in, stream_out)
    if not answers.get("is_ai_system", True):
        return _finish(answers, stream_out, output_path, system_name)

    _ask_section(
        "Prohibited practices (Art. 5)",
        PROHIBITED_QUESTIONS,
        answers,
        stream_in,
        stream_out,
    )
    if answers.any_yes([q.key for q in PROHIBITED_QUESTIONS]):
        return _finish(answers, stream_out, output_path, system_name)

    _ask_section(
        "High-risk classification (Art. 6 + Annex III)",
        HIGH_RISK_QUESTIONS,
        answers,
        stream_in,
        stream_out,
    )
    _ask_section(
        "General-purpose AI (GPAI)",
        GPAI_QUESTIONS,
        answers,
        stream_in,
        stream_out,
    )
    _ask_section(
        "Transparency obligations (Art. 50)",
        TRANSPARENCY_QUESTIONS,
        answers,
        stream_in,
        stream_out,
    )

    return _finish(answers, stream_out, output_path, system_name)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="ai-act-navigator",
        description=(
            "Walks you through an EU AI Act risk-tier classification with "
            "citations to the official text of Regulation (EU) 2024/1689."
        ),
    )
    p.add_argument(
        "--version",
        action="version",
        version=f"ai-act-navigator {__version__}",
    )
    p.add_argument(
        "--name",
        type=str,
        default=None,
        help="Name of the system being assessed (used in the report title).",
    )
    p.add_argument(
        "--out",
        type=Path,
        default=None,
        help="Optional path to write a Markdown report of the result.",
    )
    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return run_interactive(output_path=args.out, system_name=args.name)
