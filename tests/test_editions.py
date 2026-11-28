import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from build import ARTICLE_DIR, load_articles
from edition import check_date


class Editions(unittest.TestCase):
    def test_two_runs_observe_same_date_and_duplicate_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            source = sorted(ARTICLE_DIR.rglob("*.md"))[0]
            day = date.fromisoformat(source.name[:10])
            self.assertIsNone(check_date(folder, day))
            target = folder / source.relative_to(ARTICLE_DIR)
            target.parent.mkdir(parents=True)
            target.write_text(source.read_text())
            for _ in range(2):
                self.assertEqual(check_date(folder, day), source.stem)
            second = target.with_name(f"{day}-another-topic.md")
            second.write_text(target.read_text().replace(source.stem, second.stem))
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                check_date(folder, day)
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                load_articles(folder)


class GeneratedPages(unittest.TestCase):
    def test_second_issue_connects_archive_navigation_related_and_contents(self):
        from dataclasses import replace
        from unittest.mock import patch
        import build

        original = next(a for a in load_articles() if a.id == "2026-11-28-flipped-bit")
        next_day = date.fromisoformat("2026-11-29")
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            first = replace(original, id="2026-11-28-first", date=date(2026, 11, 28))
            second = replace(first, id="2026-11-29-second", date=next_day, minutes=12)
            with patch.object(build, "OUT", root):
                build.home([second, first])
                build.archive([second, first])
                build.article_page(first, None, second, [second])
                build.article_page(second, first, None, [first])
            latest = (root / second.url / "index.html").read_text()
            earliest = (root / first.url / "index.html").read_text()
            self.assertIn("Previous ·", latest)
            self.assertIn("Next ·", earliest)
            self.assertIn("Read next", latest)
            self.assertIn("<summary>Contents</summary>", latest)
            self.assertIn("Recent editions", (root / "index.html").read_text())
            archive = (root / "archive/index.html").read_text()
            self.assertLess(archive.index(second.url), archive.index(first.url))
