"""Report rendering helpers (plain text and Markdown)."""

from __future__ import annotations

from datetime import date

from ai_act_navigator.classifier import Classification


def to_markdown(classification: Classification, system_name: str | None = None) -> str:
    """Render the classification as a self-contained Markdown report."""
    parts: list[str] = []
    title = system_name or "AI system"
    parts.append(f"# EU AI Act risk classification: {title}")
    parts.append("")
    parts.append(f"_Generated {date.today().isoformat()} by ai-act-navigator._")
    parts.append("")
    parts.append(f"**Tier:** {classification.tier.label}")
    parts.append("")
    if classification.gpai:
        tag = "GPAI with systemic risk" if classification.gpai_systemic else "GPAI"
        parts.append(f"**GPAI status:** {tag}")
        parts.append("")
    if classification.reasons:
        parts.append("## Why")
        parts.append("")
        for r in classification.reasons:
            parts.append(f"- {r}")
        parts.append("")
    if classification.obligations:
        parts.append("## Key obligations")
        parts.append("")
        for o in classification.obligations:
            parts.append(f"- {o}")
        parts.append("")
    if classification.citations:
        parts.append("## Citations")
        parts.append("")
        for c in classification.citations:
            parts.append(f"- {c}")
        parts.append("")
    parts.append("---")
    parts.append("")
    parts.append(
        "Disclaimer: automated triage tool, not legal advice. Consult counsel "
        "and the official text of Regulation (EU) 2024/1689 before acting."
    )
    parts.append("")
    return "\n".join(parts)
