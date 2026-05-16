"""Question definitions for the interactive walkthrough.

Each question maps to one or more answer keys consumed by the classifier.
Keeping questions as plain data lets the CLI and the unit tests share the
same source of truth without coupling logic to terminal I/O.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Question:
    key: str
    prompt: str
    help: str = ""
    default_no: bool = True


# Phase 1: gate the whole flow on whether the system meets the Art. 3(1)
# definition of an AI system.
DEFINITION_QUESTIONS: list[Question] = [
    Question(
        key="is_ai_system",
        prompt=(
            "Does your system infer outputs (predictions, content, "
            "recommendations, decisions) from inputs with some degree of "
            "autonomy?"
        ),
        help=(
            "If the system only applies fully deterministic, hand-written rules "
            "with no learned or inferred component, it likely falls outside "
            "the Art. 3(1) definition and the AI Act does not apply."
        ),
    ),
]


# Phase 2: prohibited practices under Art. 5. Any 'yes' here short-circuits
# the rest of the flow.
PROHIBITED_QUESTIONS: list[Question] = [
    Question(
        key="prohibited_subliminal",
        prompt=(
            "Does it use subliminal techniques beyond a person's consciousness "
            "or purposefully manipulative techniques that materially distort "
            "behaviour in a way likely to cause significant harm?"
        ),
    ),
    Question(
        key="prohibited_vulnerability",
        prompt=(
            "Does it exploit vulnerabilities of a specific group of persons "
            "due to their age, disability, or social/economic situation, in a "
            "way that may cause significant harm?"
        ),
    ),
    Question(
        key="prohibited_social_scoring",
        prompt=(
            "Does it evaluate or classify natural persons over time based on "
            "social behaviour or personality, leading to detrimental or "
            "disproportionate treatment in unrelated contexts?"
        ),
    ),
    Question(
        key="prohibited_predictive_policing",
        prompt=(
            "Does it assess the risk of a person committing a criminal offence "
            "based solely on profiling or personality traits?"
        ),
    ),
    Question(
        key="prohibited_face_scraping",
        prompt=(
            "Does it create or expand facial-recognition databases through "
            "untargeted scraping of facial images from the internet or CCTV?"
        ),
    ),
    Question(
        key="prohibited_emotion_workplace",
        prompt=(
            "Does it infer emotions of natural persons in workplaces or "
            "education institutions (outside of medical or safety reasons)?"
        ),
    ),
    Question(
        key="prohibited_biometric_categorisation",
        prompt=(
            "Does it categorise natural persons based on biometric data to "
            "infer race, political opinions, trade-union membership, religious "
            "or philosophical beliefs, sex life, or sexual orientation?"
        ),
    ),
    Question(
        key="prohibited_realtime_rbi",
        prompt=(
            "Is it a real-time remote biometric identification system used in "
            "publicly accessible spaces for law-enforcement purposes (outside "
            "the narrow exceptions in Art. 5(1)(h))?"
        ),
    ),
]


# Phase 3: high-risk classification under Art. 6 + Annex III.
HIGH_RISK_QUESTIONS: list[Question] = [
    Question(
        key="hr_product_safety_component",
        prompt=(
            "Is the system itself a product, or a safety component of a "
            "product, covered by Union harmonisation legislation listed in "
            "Annex I (e.g. machinery, toys, medical devices, vehicles) and "
            "subject to third-party conformity assessment?"
        ),
    ),
    Question(
        key="hr_annex3_biometrics",
        prompt=(
            "Is it a remote biometric identification system, a biometric "
            "categorisation system, or an emotion-recognition system not "
            "already prohibited or excepted?"
        ),
    ),
    Question(
        key="hr_annex3_critical_infra",
        prompt=(
            "Is it intended as a safety component for the management or "
            "operation of critical digital infrastructure, road traffic, or "
            "the supply of water, gas, heating, or electricity?"
        ),
    ),
    Question(
        key="hr_annex3_education",
        prompt=(
            "Is it used to determine access to or admission to educational or "
            "vocational training institutions, to evaluate learning outcomes, "
            "or to assess the appropriate level of education?"
        ),
    ),
    Question(
        key="hr_annex3_employment",
        prompt=(
            "Is it used to recruit or select candidates, evaluate candidates "
            "in interviews or tests, make decisions on promotion or "
            "termination, allocate tasks, or monitor and evaluate workers?"
        ),
    ),
    Question(
        key="hr_annex3_essential_services",
        prompt=(
            "Is it used by public authorities to evaluate eligibility for "
            "essential public benefits, or to evaluate creditworthiness, "
            "credit score, or to price life/health insurance?"
        ),
    ),
    Question(
        key="hr_annex3_law_enforcement",
        prompt=(
            "Is it intended for use by law-enforcement authorities to assess "
            "victim risk, evaluate evidence reliability, profile natural "
            "persons, or for crime-analytics work?"
        ),
    ),
    Question(
        key="hr_annex3_migration",
        prompt=(
            "Is it used by public authorities for migration, asylum, or "
            "border-control management (e.g. risk assessment of entrants, "
            "examining applications for asylum or residence)?"
        ),
    ),
    Question(
        key="hr_annex3_justice",
        prompt=(
            "Is it intended to assist a judicial authority in researching and "
            "interpreting facts and law, or to influence the outcome of "
            "elections, referenda, or voting behaviour?"
        ),
    ),
]


# Phase 4: GPAI / foundation-model checks.
GPAI_QUESTIONS: list[Question] = [
    Question(
        key="is_gpai",
        prompt=(
            "Is this a general-purpose AI model (a model trained on broad "
            "data using self-supervision at scale, capable of competently "
            "performing a wide range of distinct tasks)?"
        ),
    ),
    Question(
        key="gpai_systemic",
        prompt=(
            "Was the cumulative compute used for its training greater than "
            "10^25 floating-point operations?"
        ),
        help=(
            "10^25 FLOPS is the threshold in Art. 51(2) that creates a "
            "rebuttable presumption of systemic risk for GPAI models."
        ),
    ),
]


# Phase 5: limited-risk transparency obligations under Art. 50.
TRANSPARENCY_QUESTIONS: list[Question] = [
    Question(
        key="transp_chatbot",
        prompt=(
            "Does it interact directly with natural persons (e.g. a chatbot, "
            "voice agent, or conversational interface)?"
        ),
    ),
    Question(
        key="transp_deepfake",
        prompt=(
            "Does it generate or manipulate image, audio, or video content "
            "that resembles real persons, objects, places, or events?"
        ),
    ),
    Question(
        key="transp_emotion_or_biocat",
        prompt=(
            "Does it use emotion recognition or biometric categorisation in a "
            "way that is not prohibited and not classified as high-risk above?"
        ),
    ),
]


@dataclass
class Answers:
    """Container for boolean answers keyed by question key."""

    data: dict[str, bool] = field(default_factory=dict)

    def set(self, key: str, value: bool) -> None:
        self.data[key] = value

    def get(self, key: str, default: bool = False) -> bool:
        return self.data.get(key, default)

    def any_yes(self, keys: list[str]) -> bool:
        return any(self.data.get(k, False) for k in keys)
