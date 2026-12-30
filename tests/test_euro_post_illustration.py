"""Hver udgivet The Euro Post-artikel skal have graf, billede eller satiretegning.

Regel fra Silas 30.12.2026: Alle samme regler som for europaposten.dk gælder
for The Euro Post-artikler — graf, billede eller satiretegning til alle artikler.
En udkommenteret illustration (f.eks. ``# illustration: TODO``) tæller ikke.
Kladder (``draft: ja``) er undtaget, indtil de udgives.
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EURO_POST = ROOT / "content" / "euro-post"
VISUAL_FIELDS = ("illustration", "image", "billede", "graf", "satiretegning")
DRAFT_TRUE = {"ja", "true", "yes", "1"}


def front_matter(text):
    match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    return match.group(1) if match else ""


def field(front, name):
    match = re.search(rf"^{name}:\s*(.+?)\s*$", front, re.M | re.I)
    if not match:
        return ""
    value = match.group(1).strip().strip('"').strip("'").strip()
    if value.lower().startswith(("todo", "<", "#")):
        return ""
    return value


def has_visual(text):
    front = front_matter(text)
    if any(field(front, name) for name in VISUAL_FIELDS):
        return True
    body = text[len(front):]
    return bool(re.search(r"!\[[^\]]*\]\([^)]+\)|<img\s", body, re.I))


def is_published(text):
    return field(front_matter(text), "draft").lower() not in DRAFT_TRUE


def story_visual(text):
    """Overlay til en fælles historiefil arver illustrationen fra story.md."""
    match = re.search(r"^story:\s*[\"']?([a-z0-9-]+)", front_matter(text), re.M)
    if not match:
        return False
    story = EURO_POST / "stories" / match.group(1) / "story.md"
    if not story.is_file():
        return False
    story_text = story.read_text(encoding="utf-8")
    front = front_matter(story_text)
    return has_visual(story_text) or bool(re.search(r"^illustration_template:\s*\S", front, re.M))


def missing_visuals():
    missing = []
    for path in sorted(EURO_POST.glob("*/artikler/*.md")):
        text = path.read_text(encoding="utf-8")
        if is_published(text) and not has_visual(text) and not story_visual(text):
            missing.append(str(path.relative_to(ROOT)))
    return missing


class TestEuroPostIllustration(unittest.TestCase):
    def test_all_published_articles_have_chart_image_or_satire(self):
        self.assertEqual(
            [],
            missing_visuals(),
            "Udgivne The Euro Post-artikler uden graf, billede eller "
            "satiretegning (sæt illustration: i front matter eller et "
            "billede i teksten): " + ", ".join(missing_visuals()),
        )

    def test_commented_out_illustration_does_not_count(self):
        text = "---\ndraft: nej\n# illustration: TODO grafik\n---\nTekst.\n"
        self.assertTrue(is_published(text))
        self.assertFalse(has_visual(text))

    def test_chart_image_and_satire_fields_count(self):
        for name in VISUAL_FIELDS:
            with self.subTest(field=name):
                text = f"---\ndraft: nej\n{name}: grafik/eksempel.svg\n---\nTekst.\n"
                self.assertTrue(has_visual(text))

    def test_markdown_image_in_body_counts(self):
        text = "---\ndraft: nej\n---\n![Satiretegning](satire.png)\nTekst.\n"
        self.assertTrue(has_visual(text))

    def test_draft_without_visual_is_not_published(self):
        text = "---\ndraft: ja\n---\nTekst uden billede.\n"
        self.assertFalse(is_published(text))
        self.assertFalse(has_visual(text))


if __name__ == "__main__":
    unittest.main()
