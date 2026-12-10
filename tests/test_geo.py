"""Tests for GEO-formater: Kort fortalt-boks og FAQ med FAQPage-schema."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import build
import tempfile
import unittest
from pathlib import Path as _P


def _site():
    return build.load_config()[0]


def _sections():
    return build.load_config()[1]


def _article(tmp_path, extra_fm=""):
    p = tmp_path / "test-artikel.md"
    p.write_text(
        "---\n"
        "title: Testartikel om EU\n"
        "date: 2026-12-09 10:00\n"
        "section: politik\n"
        "summary: En testartikel om EU-beslutninger og Danmark.\n"
        + extra_fm
        + "---\n\nBrødtekst med fakta.\n",
        encoding="utf-8",
    )
    return build.Article(p, _sections())


def test_kort_fortalt_parses_and_renders(tmp_path):
    a = _article(tmp_path, "kort_fortalt:\n  - EU har besluttet X\n  - Danmark berøres med 42 mio. kr.\n")
    assert a.kort_fortalt == ["EU har besluttet X", "Danmark berøres med 42 mio. kr."]
    html = build.render_article(_site(), _sections(), a, [a])
    assert 'class="kort-fortalt"' in html
    assert "Kort fortalt" in html
    assert "42 mio. kr." in html


def test_faq_renders_with_faqpage_schema(tmp_path):
    a = _article(tmp_path, "faq:\n  - Hvad betyder det for Danmark? | Det betyder lavere priser.\n")
    assert a.faq == [("Hvad betyder det for Danmark?", "Det betyder lavere priser.")]
    html = build.render_article(_site(), _sections(), a, [a])
    assert 'class="faq"' in html
    assert '"@type": "FAQPage"' in html
    assert "Hvad betyder det for Danmark?" in html
    assert "Svar på de vigtigste spørgsmål" in html
    assert '<details class="faq-item">' in html


def test_faq_limited_to_three_questions(tmp_path):
    a = _article(tmp_path, "faq:\n  - Første spørgsmål? | Første svar.\n  - Andet spørgsmål? | Andet svar.\n  - Tredje spørgsmål? | Tredje svar.\n  - Fjerde spørgsmål? | Fjerde svar.\n")
    html = build.render_article(_site(), _sections(), a, [a])
    assert html.count('<details class="faq-item">') == 3
    assert "Fjerde spørgsmål?" not in html
    assert "Fjerde svar." not in html


def test_graphic_card_gets_card_graf_class(tmp_path):
    a = _article(tmp_path, "illustration: diversifyeu-afhaengighed-2026.png\nillustration_credit: Grafik: Europaposten. Data: test\n")
    assert "card-graf" in build.card(a, "")
    assert "list-thumb-graf" in build.list_item(a, "")


def test_photo_card_has_no_card_graf_class(tmp_path):
    a = _article(tmp_path, "illustration: berlaymont-kommissionen-2019.jpg\nillustration_credit: Foto: Test\n")
    assert "card-graf" not in build.card(a, "")
    assert "list-thumb-graf" not in build.list_item(a, "")


def test_no_geo_fields_no_boxes(tmp_path):
    a = _article(tmp_path)
    html = build.render_article(_site(), _sections(), a, [a])
    assert 'class="kort-fortalt"' not in html
    assert "FAQPage" not in html


class GeoTests(unittest.TestCase):
    def test_kort_fortalt(self):
        with tempfile.TemporaryDirectory() as d:
            test_kort_fortalt_parses_and_renders(_P(d))

    def test_faq(self):
        with tempfile.TemporaryDirectory() as d:
            test_faq_renders_with_faqpage_schema(_P(d))
    def test_faq_limited(self):
        with tempfile.TemporaryDirectory() as d:
            test_faq_limited_to_three_questions(_P(d))
    def test_graphic_card(self):
        with tempfile.TemporaryDirectory() as d:
            test_graphic_card_gets_card_graf_class(_P(d))
    def test_photo_card(self):
        with tempfile.TemporaryDirectory() as d:
            test_photo_card_has_no_card_graf_class(_P(d))

    def test_none(self):
        with tempfile.TemporaryDirectory() as d:
            test_no_geo_fields_no_boxes(_P(d))


if __name__ == "__main__":
    unittest.main()
