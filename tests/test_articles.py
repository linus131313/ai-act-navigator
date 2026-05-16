"""Sanity checks on the citation registry."""

from __future__ import annotations

from ai_act_navigator.articles import CITATIONS, cite


def test_known_citations_render():
    for key, citation in CITATIONS.items():
        rendered = cite(key)
        assert citation.article in rendered
        assert citation.title in rendered
        assert citation.summary[:20] in rendered


def test_unknown_citation_marker():
    out = cite("does_not_exist")
    assert "unknown" in out.lower()


def test_no_dashes_in_summaries():
    # House style for this repo: no em-dash / en-dash. Refer to the
    # code points by name so the literal characters never appear in source.
    em_dash = chr(0x2014)
    en_dash = chr(0x2013)
    for citation in CITATIONS.values():
        for ch in (citation.summary, citation.title, citation.article):
            assert em_dash not in ch
            assert en_dash not in ch
