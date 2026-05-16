# ai-act-navigator

Interactive CLI that walks you through the EU AI Act risk classification with citations to the official text.

The tool asks a small number of yes/no questions about the AI system you are assessing and returns one of the five tiers defined by Regulation (EU) 2024/1689:

- Out of scope (Art. 3(1) definition not met)
- Prohibited (Art. 5)
- High-risk (Art. 6 + Annex III)
- Limited risk with transparency obligations (Art. 50)
- Minimal risk

If the system is a general-purpose AI model, the relevant GPAI obligations from Art. 53 and (where applicable) Art. 55 are layered on top.

## Why

Most teams hit the AI Act for the first time and start by reading a 458-article regulation cold. The official text is the only authoritative source, but a triage tool that gets you to the right tier in a few minutes - with pointers back into the regulation - removes a lot of friction. That is all this CLI tries to do. It is not a substitute for legal counsel.

## Install

Requires Python 3.10 or newer. No third-party runtime dependencies.

```bash
pip install ai-act-navigator
```

Or from a clone:

```bash
git clone https://github.com/linus131313/ai-act-navigator.git
cd ai-act-navigator
pip install -e .
```

## Usage

Start the interactive walkthrough:

```bash
ai-act-navigator
```

Write a Markdown report alongside:

```bash
ai-act-navigator --name "Resume screening service" --out classification.md
```

Or run the module directly without installing:

```bash
python -m ai_act_navigator
```

### Answering

Each question accepts:

- `y` / `yes` / `j` / `ja` / `1` / `true` for yes
- `n` / `no` / `0` / `false` or just Enter for no
- `?` for guidance on the current question

### Exit codes

- `0` when the result is out-of-scope, minimal-risk, or limited-risk
- `1` when the result is high-risk
- `2` when the result is prohibited

This makes the CLI scriptable inside CI checks ("fail if our self-classification ever comes back as high-risk or prohibited without an approved sign-off").

## Examples

### A chatbot that does not touch employment, justice, or other Annex III areas

```
$ ai-act-navigator
...
=== Classification: Limited risk (transparency obligations) ===

Why:
  - Limited-risk transparency obligations apply because of: transp_chatbot.

Key obligations:
  - Inform natural persons that they are interacting with an AI system (Art. 50(1)).
  - Mark synthetic / manipulated content as artificially generated (Art. 50(2) and (4)).
  - Disclose use of emotion recognition or biometric categorisation where applicable (Art. 50(3)).

Citations:
  * Art. 50 (Transparency obligations): Providers must inform users when they ...
```

### A CV-screening system used for hiring

The "employment" Annex III branch fires immediately and the tool returns the full high-risk obligation list (risk management, data governance, transparency, oversight, conformity assessment, EU database registration).

### A frontier foundation model trained with more than 10^25 FLOPS

The classifier sets `gpai=True` and `gpai_systemic=True`, layering Art. 51, Art. 53, and Art. 55 obligations on top of whatever tier the deployment context produces.

## Library usage

The classifier is a plain function over a dict-like `Answers` container, so the tool also works as a library inside compliance dashboards or CI pipelines:

```python
from ai_act_navigator import classify
from ai_act_navigator.questions import Answers

answers = Answers()
answers.set("is_ai_system", True)
answers.set("hr_annex3_employment", True)

result = classify(answers)
print(result.tier.label)        # 'High-risk'
print(result.obligations)
print(result.citations)
```

## Scope and limits

- The tool implements a reading of Regulation (EU) 2024/1689 (the AI Act) as adopted on 13 June 2024. It does not track delegated acts, implementing acts, or national transposition measures.
- It does not cover sector-specific overlays (MDR, Machinery Regulation, DSA, GDPR, etc.) except where the AI Act itself points at them.
- It does not produce a conformity-assessment file, technical documentation, or a Fundamental Rights Impact Assessment - those are non-trivial and remain a counsel-and-compliance job.
- Questions are intentionally coarse-grained for triage speed. Edge cases (mixed-purpose systems, dual-use deployments, ambiguous Annex III categories) need a human reviewer.

## Tests

```bash
pip install -e ".[dev]"
pytest
```

The test suite covers every prohibited and high-risk branch, the GPAI overlay logic, the CLI exit codes, and the Markdown report renderer.

## License

MIT. See `LICENSE`.

## Author

[Linus Teklenburg](https://linus-teklenburg.de) - independent researcher on AI governance and agent reliability.
