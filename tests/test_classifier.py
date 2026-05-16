"""Unit tests for the classifier decision tree."""

from __future__ import annotations

import pytest

from ai_act_navigator.classifier import RiskTier, classify
from ai_act_navigator.questions import Answers


def _baseline() -> Answers:
    """An Answers object with everything answered 'no' except the scope gate."""
    a = Answers()
    a.set("is_ai_system", True)
    return a


def test_out_of_scope_when_not_an_ai_system():
    a = Answers()
    a.set("is_ai_system", False)
    cls = classify(a)
    assert cls.tier is RiskTier.OUT_OF_SCOPE
    assert any("Art. 3" in c for c in cls.citations)


@pytest.mark.parametrize(
    "key",
    [
        "prohibited_subliminal",
        "prohibited_vulnerability",
        "prohibited_social_scoring",
        "prohibited_predictive_policing",
        "prohibited_face_scraping",
        "prohibited_emotion_workplace",
        "prohibited_biometric_categorisation",
        "prohibited_realtime_rbi",
    ],
)
def test_each_prohibited_trigger_classifies_as_prohibited(key: str):
    a = _baseline()
    a.set(key, True)
    cls = classify(a)
    assert cls.tier is RiskTier.PROHIBITED
    assert any("Art. 5" in c for c in cls.citations)


def test_prohibited_short_circuits_high_risk():
    a = _baseline()
    a.set("prohibited_social_scoring", True)
    a.set("hr_annex3_employment", True)
    cls = classify(a)
    assert cls.tier is RiskTier.PROHIBITED


@pytest.mark.parametrize(
    "key",
    [
        "hr_product_safety_component",
        "hr_annex3_biometrics",
        "hr_annex3_critical_infra",
        "hr_annex3_education",
        "hr_annex3_employment",
        "hr_annex3_essential_services",
        "hr_annex3_law_enforcement",
        "hr_annex3_migration",
        "hr_annex3_justice",
    ],
)
def test_each_high_risk_trigger_classifies_as_high_risk(key: str):
    a = _baseline()
    a.set(key, True)
    cls = classify(a)
    assert cls.tier is RiskTier.HIGH_RISK
    assert any("Art. 6" in c for c in cls.citations)


def test_high_risk_lists_oversight_obligation():
    a = _baseline()
    a.set("hr_annex3_employment", True)
    cls = classify(a)
    obligation_text = " ".join(cls.obligations)
    assert "human oversight" in obligation_text.lower()


def test_chatbot_alone_is_limited_risk():
    a = _baseline()
    a.set("transp_chatbot", True)
    cls = classify(a)
    assert cls.tier is RiskTier.LIMITED_RISK
    assert any("Art. 50" in c for c in cls.citations)


def test_deepfake_alone_is_limited_risk():
    a = _baseline()
    a.set("transp_deepfake", True)
    cls = classify(a)
    assert cls.tier is RiskTier.LIMITED_RISK


def test_minimal_risk_when_only_baseline():
    cls = classify(_baseline())
    assert cls.tier is RiskTier.MINIMAL_RISK
    assert cls.gpai is False
    assert cls.obligations  # at least the voluntary-codes note


def test_pure_gpai_falls_into_minimal_with_gpai_flag():
    a = _baseline()
    a.set("is_gpai", True)
    cls = classify(a)
    assert cls.tier is RiskTier.MINIMAL_RISK
    assert cls.gpai is True
    assert cls.gpai_systemic is False
    assert any("Art. 53" in c for c in cls.citations)


def test_gpai_with_systemic_risk_adds_art55_citation():
    a = _baseline()
    a.set("is_gpai", True)
    a.set("gpai_systemic", True)
    cls = classify(a)
    assert cls.gpai_systemic is True
    assert any("Art. 55" in c for c in cls.citations)
    assert any("Art. 51" in c for c in cls.citations)


def test_high_risk_plus_gpai_adds_art53_obligations():
    a = _baseline()
    a.set("hr_annex3_education", True)
    a.set("is_gpai", True)
    cls = classify(a)
    assert cls.tier is RiskTier.HIGH_RISK
    assert cls.gpai is True
    obligation_text = " ".join(cls.obligations)
    assert "GPAI" in obligation_text
    assert any("Art. 53" in c for c in cls.citations)


def test_high_risk_plus_systemic_gpai_adds_art55():
    a = _baseline()
    a.set("hr_annex3_law_enforcement", True)
    a.set("is_gpai", True)
    a.set("gpai_systemic", True)
    cls = classify(a)
    assert cls.tier is RiskTier.HIGH_RISK
    assert cls.gpai_systemic is True
    assert any("Art. 55" in c for c in cls.citations)
    obligation_text = " ".join(cls.obligations)
    assert "systemic" in obligation_text.lower()


def test_render_contains_disclaimer():
    a = _baseline()
    a.set("transp_chatbot", True)
    cls = classify(a)
    rendered = cls.render()
    assert "not legal advice" in rendered.lower()
    assert "Limited risk" in rendered


def test_render_lists_all_obligations():
    a = _baseline()
    a.set("hr_annex3_employment", True)
    cls = classify(a)
    rendered = cls.render()
    for o in cls.obligations:
        assert o in rendered


def test_prohibited_precedes_transparency():
    a = _baseline()
    a.set("prohibited_subliminal", True)
    a.set("transp_chatbot", True)
    cls = classify(a)
    assert cls.tier is RiskTier.PROHIBITED


def test_high_risk_precedes_transparency():
    a = _baseline()
    a.set("hr_annex3_employment", True)
    a.set("transp_chatbot", True)
    cls = classify(a)
    assert cls.tier is RiskTier.HIGH_RISK
