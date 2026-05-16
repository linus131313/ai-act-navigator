"""ai-act-navigator: Interactive EU AI Act risk classification CLI."""

from ai_act_navigator.classifier import (
    RiskTier,
    Classification,
    classify,
)

__version__ = "0.1.0"

__all__ = ["RiskTier", "Classification", "classify", "__version__"]
