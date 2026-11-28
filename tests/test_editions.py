import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from build import ARTICLE_DIR, load_articles
from edition import check_date, tracked_edition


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

    def test_publish_status_uses_the_fetched_commit_only(self):
        day = date(2026, 11, 28)
        folder = "content/articles/2026/11/"
        with patch("edition.git", return_value=f"{folder}2026-11-28-flipped-bit.md\0") as git:
            self.assertEqual(tracked_edition("remote-sha", day), "2026-11-28-flipped-bit")
            git.assert_called_once_with(
                "ls-tree", "-z", "--full-tree", "--name-only", "remote-sha", "--", folder
            )
        with patch("edition.git", return_value=""):
            self.assertIsNone(tracked_edition("remote-sha", day))


class GeneratedPages(unittest.TestCase):
    def test_second_issue_connects_archive_navigation_related_and_contents(self):
        from dataclasses import replace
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
