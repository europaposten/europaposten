"""Hver udgaves forside skal vise dagens/nyeste artikler.

1.1.2027 viste theeuropost.eu/mt/ ikke dagens tobak- og Indonesien-artikler,
selv om arkiv og sitemap havde dem; nyeste på forsiden var 31.12. Ingen test
sammenlignede den renderede forside med artikelsættet. Denne test renderer alle
27 forsider og kræver, at de tre nyeste artikler (lead + sidekort) står på
forsiden, og at enhver artikel dateret i dag (Europe/Copenhagen) er med blandt
forsidens kort, når der højst er 15 af dem (forsidens kortkapacitet).
"""
import datetime as dt
import re
import unittest

import build
from euro_post import render as euro_render
from euro_post.articles import EDITION_BY_CC, load_all_articles


def _kort_slugs(html):
    return re.findall(r'href="artikler/([^/"]+)/"', html)


class ForsideDagensArtikelTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.by_cc = load_all_articles()

    def test_alle_forsider_viser_nyeste_og_dagens_artikler(self):
        i_dag = dt.datetime.now(build.TZ).date()
        for cc, edition in EDITION_BY_CC.items():
            arts = self.by_cc[cc]
            self.assertTrue(arts, f"{cc}: ingen artikler")
            html = euro_render.render_index(edition, arts, self.by_cc)
            slugs = _kort_slugs(html)
            self.assertTrue(slugs, f"{cc}: forside uden artikelkort")
            for a in arts[:3]:
                self.assertIn(
                    a.slug, slugs,
                    f"{cc}: nyeste artikel {a.slug} ({a.date.date()}) mangler på forsiden",
                )
            dagens = [a for a in arts if a.date.astimezone(build.TZ).date() == i_dag]
            if 0 < len(dagens) <= 15:
                for a in dagens:
                    self.assertIn(
                        a.slug, slugs,
                        f"{cc}: dagens artikel {a.slug} mangler på forsiden",
                    )


if __name__ == "__main__":
    unittest.main()
