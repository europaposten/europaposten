"""Entiteter (about/mentions) i NewsArticle-schema."""
import json
import re
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import build

SITE = {"navn": "Europaposten", "base_url": "https://europaposten.dk", "beskrivelse": "Test.",
        "seo_undertitel": "EU-nyheder med dansk vinkel", "seo_beskrivelse": "Test.", "redaktoer": "Silas Graae", "redaktoer_titel": "Chefredaktør og ansvarshavende redaktør", "kontakt_email": "redaktion@europaposten.dk", "undertitel": "Europa set fra Danmark", "vis_annoncepladser": False, "cf_analytics_token": "", "sprog": "da"}
SECTIONS = {"politik": "Politik", "oekonomi": "Økonomi"}


def lav_artikel(titel, kicker, summary):
    indhold = ("---\n"
               f"title: {titel}\n"
               f"summary: {summary}\n"
               "date: 2026-12-10\n"
               "author: Silas Graae\n"
               "section: politik\n"
               "type: nyhed\n"
               f"kicker: {kicker}\n"
               "---\n\nBrødtekst uden entiteter.\n")
    with TemporaryDirectory() as tmp:
        sti = Path(tmp) / "2026-12-10-test.md"
        sti.write_text(indhold, encoding="utf-8")
        return build.Article(sti, SECTIONS)


def schema(html):
    for blok in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S):
        ld = json.loads(blok)
        if ld.get("@type") == "NewsArticle":
            return ld
    raise AssertionError("NewsArticle-JSON-LD mangler")
    # NewsArticle-blokken returneres ovenfor


class EntiteterTest(unittest.TestCase):
    def test_about_og_mentions_fra_front_matter(self):
        a = lav_artikel("Parlamentet stemmer om nye regler", "Europa-Parlamentet",
                        "Eurostat har offentliggjort nye tal, og Kommissionen reagerer.")
        ld = schema(build.render_article(SITE, SECTIONS, a, [a]))
        self.assertEqual(ld["about"], {
            "@type": "Organization",
            "name": "Europa-Parlamentet",
            "sameAs": "https://www.wikidata.org/wiki/Q8889",
        })
        self.assertEqual([e["name"] for e in ld["mentions"]],
                         ["Eurostat", "Europa-Kommissionen"])
        for e in ld["mentions"]:
            self.assertTrue(e["sameAs"].startswith("https://www.wikidata.org/wiki/Q"))

    def test_ingen_entitet_ingen_felter(self):
        a = lav_artikel("En stille uge i Bruxelles", "Baggrund",
                        "Ingen institutioner nævnes her.")
        ld = schema(build.render_article(SITE, SECTIONS, a, [a]))
        self.assertNotIn("about", ld)
        self.assertNotIn("mentions", ld)


if __name__ == "__main__":
    unittest.main()
