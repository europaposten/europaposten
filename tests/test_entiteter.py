"""Entiteter (about/mentions) i NewsArticle-schema."""
import json
import re

from build import SITE, SECTIONS, Article, render_article


def lav_artikel(**over):
    fm = {
        "title": "Parlamentet stemmer om nye regler",
        "summary": "Eurostat har offentliggjort nye tal, og Kommissionen reagerer.",
        "date": "2026-12-10",
        "author": "Silas Graae",
        "section": "politik",
        "type": "nyhed",
        "kicker": "Europa-Parlamentet",
    }
    fm.update(over)
    return Article(path="test.md", fm=fm, body="Brødtekst uden entiteter.", slug="test")


def schema(html):
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
    assert m, "JSON-LD mangler"
    return json.loads(m.group(1))


def test_about_og_mentions_fra_front_matter():
    a = lav_artikel()
    ld = schema(render_article(SITE, SECTIONS, a, [a]))
    assert ld["about"] == {
        "@type": "Organization",
        "name": "Europa-Parlamentet",
        "sameAs": "https://www.wikidata.org/wiki/Q8889",
    }
    assert [e["name"] for e in ld["mentions"]] == ["Eurostat", "Europa-Kommissionen"]
    assert all(e["sameAs"].startswith("https://www.wikidata.org/wiki/Q")
               for e in ld["mentions"])


def test_ingen_entitet_ingen_felter():
    a = lav_artikel(title="En stille uge i Bruxelles", kicker="Baggrund",
                    summary="Ingen institutioner nævnes her.")
    ld = schema(render_article(SITE, SECTIONS, a, [a]))
    assert "about" not in ld
    assert "mentions" not in ld
