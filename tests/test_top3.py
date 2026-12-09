"""Top 3 SEO-rettelser: dateModified-synk, Person-forfatter og delingsbilleder."""
import json
import re
import unittest

import build

SITE = {"navn": "Europaposten", "base_url": "https://europaposten.dk", "beskrivelse": "Test.",
        "seo_undertitel": "EU-nyheder med dansk vinkel", "seo_beskrivelse": "Test.",
        "redaktoer": "Silas Grasø", "redaktoer_titel": "Chefredaktør og ansvarshavende redaktør",
        "kontakt_email": "redaktion@europaposten.dk", "undertitel": "Europa set fra Danmark",
        "vis_annoncepladser": False, "cf_analytics_token": "", "sprog": "da"}
SECTIONS = {"politik": "Politik"}


def lav_artikel(tmp, updated=None):
    fm = ["---", "title: Testartikel om EU", "date: 2026-12-09 06:08", "section: politik",
          "type: Nyhed", "summary: Første sætning er hele pointen. Anden sætning uddyber den med flere detaljer og tal fra kilderne.", "---", "Brødtekst."]
    if updated:
        fm.insert(3, f"updated: {updated}")
    p = tmp / "2026-12-09-testartikel.md"
    p.write_text("\n".join(fm), encoding="utf-8")
    return build.Article(p, SECTIONS)


class Top3Tests(unittest.TestCase):
    def setUp(self):
        import tempfile
        from pathlib import Path
        self.tmp = Path(tempfile.mkdtemp())
        build.REDAKTOER = "Silas Grasø"  # sættes normalt af build()

    def test_parse_dato_formater(self):
        self.assertEqual(build.parse_dato("2026-12-09").hour, 0)
        self.assertEqual(build.parse_dato("2026-12-09T10:31").minute, 31)
        self.assertEqual(build.parse_dato("2026-12-09 10:31:05").second, 5)

    def test_modified_synk(self):
        a = lav_artikel(self.tmp, updated="2026-12-09 10:31")
        self.assertEqual(a.modified.isoformat(), "2026-12-09T10:31:00+01:00")
        h = build.render_article(SITE, SECTIONS, a, [a])
        self.assertIn('article:modified_time" content="2026-12-09T10:31:00+01:00"', h)
        self.assertIn('"dateModified": "2026-12-09T10:31:00+01:00"', h)
        self.assertIn("Opdateret <time", h)
        s = build.render_sitemap(SITE, SECTIONS, [a])
        self.assertIn("<lastmod>2026-12-09T10:31:00+01:00</lastmod>", s)

    def test_uden_opdatering(self):
        a = lav_artikel(self.tmp)
        self.assertEqual(a.modified, a.date)
        h = build.render_article(SITE, SECTIONS, a, [a])
        self.assertIn('article:modified_time" content="2026-12-09T06:08:00+01:00"', h)
        self.assertNotIn("Opdateret <time", h)

    def test_forfatter_person_og_beskrivelse(self):
        a = lav_artikel(self.tmp)
        h = build.render_article(SITE, SECTIONS, a, [a])
        ld = [json.loads(x) for x in re.findall(r'application/ld\+json">(.*?)</script>', h)]
        news = [x for x in ld if x.get("@type") == "NewsArticle"][0]
        self.assertEqual(news["author"]["@type"], "Person")
        self.assertEqual(news["author"]["@id"], "https://europaposten.dk/forfatter/silas-grasoe/#person")
        self.assertIn('article:author" content="https://europaposten.dk/forfatter/silas-grasoe/"', h)
        self.assertIn('Redigeret af <a href="../../forfatter/silas-grasoe/">Silas Grasø</a>', h)
        og = re.search(r'og:description" content="([^"]*)"', h).group(1)
        meta = re.search(r'name="description" content="([^"]*)"', h).group(1)
        self.assertEqual(og, meta)
        self.assertLessEqual(len(og), 200)
        self.assertIn("og:image:width", h)
        self.assertIn("twitter:image", h)

    def test_forfatterside(self):
        a = lav_artikel(self.tmp)
        h = build.render_forfatter(SITE, SECTIONS, [a])
        self.assertIn("ProfilePage", h)
        self.assertIn("BreadcrumbList", h)
        s = build.render_sitemap(SITE, SECTIONS, [a])
        self.assertIn("https://europaposten.dk/forfatter/silas-grasoe/", s)


if __name__ == "__main__":
    unittest.main()
