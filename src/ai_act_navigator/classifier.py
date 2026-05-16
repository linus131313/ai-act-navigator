"""Decision-tree classifier mapping answers to an EU AI Act risk tier.

The classifier is intentionally conservative: when in doubt it escalates
(prohibited > high-risk > limited > minimal). It also adds GPAI obligations
on top of the tier where applicable, since a GPAI model can also be a
high-risk system depending on deployment context.

This module is not a substitute for legal advice. It implements a reading
of Regulation (EU) 2024/1689 that is good enough to be useful for early
triage but not good enough to replace counsel.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Iterable

from ai_act_navigator.articles import cite
from ai_act_navigator.questions import (
    PROHIBITED_QUESTIONS,
    HIGH_RISK_QUESTIONS,
    Answers,
)


class RiskTier(str, Enum):
    OUT_OF_SCOPE = "out_of_scope"
    PROHIBITED = "prohibited"
    HIGH_RISK = "high_risk"
    LIMITED_RISK = "limited_risk"
    MINIMAL_RISK = "minimal_risk"

    @property
    def label(self) -> str:
        return {
            RiskTier.OUT_OF_SCOPE: "Out of scope",
            RiskTier.PROHIBITED: "Prohibited",
            RiskTier.HIGH_RISK: "High-risk",
            RiskTier.LIMITED_RISK: "Limited risk (transparency obligations)",
            RiskTier.MINIMAL_RISK: "Minimal risk",
        }[self]


@dataclass
class Classification:
    tier: RiskTier
    reasons: list[str] = field(default_factory=list)
    citations: list[str] = field(default_factory=list)
    gpai: bool = False
    gpai_systemic: bool = False
    obligations: list[str] = field(default_factory=list)

    def render(self) -> str:
        lines: list[str] = []
        header = f"=== Classification: {self.tier.label} ==="
        lines.append(header)
        lines.append("")
        if self.reasons:
            lines.append("Why:")
            for r in self.reasons:
                lines.append(f"  - {r}")
            lines.append("")
        if self.gpai:
            tag = "GPAI with systemic risk" if self.gpai_systemic else "GPAI"
            lines.append(f"GPAI status: {tag}")
            lines.append("")
        if self.obligations:
            lines.append("Key obligations:")
            for o in self.obligations:
                lines.append(f"  - {o}")
            lines.append("")
        if self.citations:
            lines.append("Citations:")
            for c in self.citations:
                lines.append(f"  * {c}")
        lines.append("")
        lines.append(
            "Disclaimer: this is automated triage, not legal advice. "
            "Consult counsel and the official text of Regulation (EU) "
            "2024/1689 before acting."
        )
        return "\n".join(lines)


PROHIBITED_KEYS: list[str] = [q.key for q in PROHIBITED_QUESTIONS]
HIGH_RISK_KEYS: list[str] = [q.key for q in HIGH_RISK_QUESTIONS]


def _yes_keys(answers: Answers, keys: Iterable[str]) -> list[str]:
    return [k for k in keys if answers.get(k, False)]


def classify(answers: Answers) -> Classification:
    """Run the decision tree and return a Classification."""
    # Phase 1: scope gate.
    if not answers.get("is_ai_system", True):
        return Classification(
            tier=RiskTier.OUT_OF_SCOPE,
            reasons=[
                "The system does not appear to meet the Art. 3(1) "
                "definition of an AI system, so the AI Act does not apply.",
            ],
            citations=[cite("art3_definition")],
        )

    # Phase 2: prohibited.
    prohibited_hits = _yes_keys(answers, PROHIBITED_KEYS)
    if prohibited_hits:
        return Classification(
            tier=RiskTier.PROHIBITED,
            reasons=[
                f"Triggered prohibited practice question(s): {', '.join(prohibited_hits)}.",
                "Prohibited practices may not be placed on the EU market, "
                "put into service, or used.",
            ],
            citations=[cite("art5_prohibited")],
        )

    # Track GPAI context separately so it can layer on any tier below.
    is_gpai = answers.get("is_gpai", False)
    is_gpai_systemic = is_gpai and answers.get("gpai_systemic", False)

    # Phase 3: high-risk.
    high_risk_hits = _yes_keys(answers, HIGH_RISK_KEYS)
    if high_risk_hits:
        cls = Classification(
            tier=RiskTier.HIGH_RISK,
            reasons=[
                f"Matched high-risk criteria: {', '.join(high_risk_hits)}.",
            ],
            citations=[
                cite("art6_highrisk"),
                cite("annex3"),
                cite("art9_riskmgmt"),
                cite("art10_data"),
                cite("art13_transparency"),
                cite("art14_oversight"),
            ],
            obligations=[
                "Establish a continuous risk-management system (Art. 9).",
                "Apply data and data-governance requirements (Art. 10).",
                "Provide technical documentation and instructions for use.",
                "Ensure transparency and information to deployers (Art. 13).",
                "Design for effective human oversight (Art. 14).",
                "Conduct conformity assessment before placing on the market.",
                "Register the system in the EU database (Art. 49) where applicable.",
            ],
            gpai=is_gpai,
            gpai_systemic=is_gpai_systemic,
        )
        if is_gpai:
            cls.obligations.append(
                "GPAI baseline duties on top of high-risk obligations (Art. 53)."
            )
            cls.citations.append(cite("art53_gpai"))
        if is_gpai_systemic:
            cls.obligations.append(
                "Additional GPAI-systemic duties: evaluations, incident "
                "reporting, cybersecurity (Art. 55)."
            )
            cls.citations.append(cite("art51_gpai_systemic"))
            cls.citations.append(cite("art55_gpai_systemic"))
        return cls

    # Phase 4: transparency-only (Art. 50) systems.
    transparency_keys = ["transp_chatbot", "transp_deepfake", "transp_emotion_or_biocat"]
    transparency_hits = _yes_keys(answers, transparency_keys)
    if transparency_hits:
        cls = Classification(
            tier=RiskTier.LIMITED_RISK,
            reasons=[
                "Limited-risk transparency obligations apply because of: "
                + ", ".join(transparency_hits)
                + ".",
            ],
            citations=[cite("art50_transparency")],
            obligations=[
                "Inform natural persons that they are interacting with an AI "
                "system (Art. 50(1)).",
                "Mark synthetic / manipulated content as artificially "
                "generated (Art. 50(2) and (4)).",
                "Disclose use of emotion recognition or biometric "
                "categorisation where applicable (Art. 50(3)).",
            ],
            gpai=is_gpai,
            gpai_systemic=is_gpai_systemic,
        )
        if is_gpai:
            cls.obligations.append("GPAI baseline duties (Art. 53).")
            cls.citations.append(cite("art53_gpai"))
        if is_gpai_systemic:
            cls.obligations.append(
                "Systemic-risk GPAI duties: model evaluations, incident "
                "reporting, cybersecurity (Art. 55)."
            )
            cls.citations.extend(
                [cite("art51_gpai_systemic"), cite("art55_gpai_systemic")]
            )
        return cls

    # Phase 5: pure GPAI (no high-risk or transparency triggers).
    if is_gpai:
        cls = Classification(
            tier=RiskTier.MINIMAL_RISK,
            reasons=[
                "No prohibited, high-risk, or transparency triggers matched, "
                "but the system is a general-purpose AI model.",
            ],
            citations=[cite("art53_gpai")],
            obligations=[
                "GPAI baseline duties: technical documentation, training-data "
                "summary, copyright policy, downstream cooperation (Art. 53).",
            ],
            gpai=True,
            gpai_systemic=is_gpai_systemic,
        )
        if is_gpai_systemic:
            cls.obligations.append(
                "Systemic-risk GPAI duties on top of Art. 53 (Art. 55)."
            )
            cls.citations.extend(
                [cite("art51_gpai_systemic"), cite("art55_gpai_systemic")]
            )
        return cls

    # Phase 6: residual minimal risk.
    return Classification(
        tier=RiskTier.MINIMAL_RISK,
        reasons=[
            "No prohibited, high-risk, transparency, or GPAI triggers "
            "matched. The system is minimal-risk under the AI Act.",
        ],
        citations=[],
        obligations=[
            "Voluntary codes of conduct are encouraged (Art. 95) but no "
            "mandatory AI Act obligations apply beyond general product, "
            "data-protection, and consumer law.",
        ],
    )
