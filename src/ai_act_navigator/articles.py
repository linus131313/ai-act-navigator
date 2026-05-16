"""Canonical references to EU AI Act articles used by the classifier.

Source: Regulation (EU) 2024/1689 of the European Parliament and of the Council
of 13 June 2024 laying down harmonised rules on artificial intelligence
(Artificial Intelligence Act). Official Journal text:
https://eur-lex.europa.eu/eli/reg/2024/1689/oj

Citations are short titles, not full quotations. Consult the official text
before relying on them for compliance decisions.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Citation:
    article: str
    title: str
    summary: str

    def render(self) -> str:
        return f"{self.article} ({self.title}): {self.summary}"


CITATIONS: dict[str, Citation] = {
    "art3_definition": Citation(
        article="Art. 3(1)",
        title="Definitions",
        summary=(
            "An 'AI system' is a machine-based system designed to operate with "
            "varying levels of autonomy that, for explicit or implicit objectives, "
            "infers from the input it receives how to generate outputs such as "
            "predictions, content, recommendations, or decisions."
        ),
    ),
    "art5_prohibited": Citation(
        article="Art. 5",
        title="Prohibited AI practices",
        summary=(
            "Bans subliminal manipulation causing significant harm, exploitation "
            "of vulnerabilities of specific groups, social scoring by public "
            "authorities, untargeted scraping of facial images, emotion recognition "
            "in workplaces and education (with narrow exceptions), biometric "
            "categorisation inferring sensitive attributes, real-time remote "
            "biometric identification in public spaces by law enforcement "
            "(with narrow exceptions), and predictive policing based solely on "
            "profiling."
        ),
    ),
    "art6_highrisk": Citation(
        article="Art. 6",
        title="Classification rules for high-risk AI systems",
        summary=(
            "An AI system is high-risk if (a) it is a safety component of, or "
            "itself is, a product covered by Union harmonisation legislation "
            "listed in Annex I and subject to third-party conformity assessment, "
            "or (b) it falls within one of the use-cases listed in Annex III."
        ),
    ),
    "annex3": Citation(
        article="Annex III",
        title="High-risk use-cases",
        summary=(
            "Biometrics; critical infrastructure; education and vocational "
            "training; employment, workers management and access to self-"
            "employment; access to essential private and public services and "
            "benefits; law enforcement; migration, asylum and border control; "
            "administration of justice and democratic processes."
        ),
    ),
    "art50_transparency": Citation(
        article="Art. 50",
        title="Transparency obligations",
        summary=(
            "Providers must inform users when they interact with an AI system "
            "(e.g. chatbots), mark synthetic or manipulated content (including "
            "deepfakes) as artificially generated, and disclose the use of "
            "emotion recognition or biometric categorisation systems where "
            "those are not prohibited or high-risk."
        ),
    ),
    "art51_gpai_systemic": Citation(
        article="Art. 51",
        title="Classification of GPAI models with systemic risk",
        summary=(
            "A general-purpose AI model is presumed to have systemic risk when "
            "the cumulative amount of compute used for its training, measured "
            "in floating-point operations, is greater than 10^25."
        ),
    ),
    "art53_gpai": Citation(
        article="Art. 53",
        title="Obligations for providers of GPAI models",
        summary=(
            "Providers must keep technical documentation, publish a sufficiently "
            "detailed summary of training content, put in place a copyright "
            "policy compliant with Union law, and cooperate with downstream "
            "providers."
        ),
    ),
    "art55_gpai_systemic": Citation(
        article="Art. 55",
        title="Obligations for providers of GPAI with systemic risk",
        summary=(
            "Adds model evaluations, systemic-risk assessment and mitigation, "
            "incident tracking and reporting, and adequate cybersecurity "
            "protection on top of the baseline Art. 53 duties."
        ),
    ),
    "art9_riskmgmt": Citation(
        article="Art. 9",
        title="Risk management system",
        summary=(
            "High-risk providers must establish, implement, document, and "
            "maintain a risk-management system as a continuous, iterative "
            "process throughout the lifecycle of the AI system."
        ),
    ),
    "art10_data": Citation(
        article="Art. 10",
        title="Data and data governance",
        summary=(
            "Training, validation, and testing data sets must be relevant, "
            "representative, free of errors, and complete, with appropriate "
            "data governance and management practices."
        ),
    ),
    "art13_transparency": Citation(
        article="Art. 13",
        title="Transparency and information for deployers",
        summary=(
            "High-risk systems must be sufficiently transparent to enable "
            "deployers to interpret outputs and use the system appropriately."
        ),
    ),
    "art14_oversight": Citation(
        article="Art. 14",
        title="Human oversight",
        summary=(
            "High-risk systems must be designed so they can be effectively "
            "overseen by natural persons during their use."
        ),
    ),
}


def cite(key: str) -> str:
    """Return the rendered citation for a key, or a placeholder if unknown."""
    if key in CITATIONS:
        return CITATIONS[key].render()
    return f"[unknown citation: {key}]"
