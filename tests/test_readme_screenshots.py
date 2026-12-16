import datetime
import importlib.util
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("readme_screenshots", ROOT / "tools" / "readme-screenshots.py")
shots = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shots)


class DemoState(unittest.TestCase):
    NOW = datetime.datetime(2026, 12, 16, 12, 0, tzinfo=datetime.timezone.utc)

    def test_counts_agree_with_the_lists(self):
        for lang in ("en", "ru"):
            with self.subTest(lang=lang):
                s = shots.demo(lang, self.NOW)
                req = s["requirements"]
                statuses = [r["status"] for r in s["reqList"]]
                self.assertEqual(req["total"], len(statuses))
                self.assertEqual(req["done"], statuses.count("done"))
                self.assertEqual(req["inTicket"], statuses.count("in-ticket"))
                ids = {t["id"] for t in s["tickets"]}
                for t in s["tickets"]:
                    self.assertTrue(set(t["blockedBy"]) <= ids, t["id"])

    def test_english_has_no_cyrillic_and_russian_is_translated(self):
        en, ru = shots.demo("en", self.NOW), shots.demo("ru", self.NOW)
        cyr = re.compile("[Ѐ-ӿ]")
        self.assertFalse(any(cyr.search(t["title"] + t["routing"]["reason"]) for t in en["tickets"]))
        self.assertFalse(any(cyr.search(r["text"]) for r in en["reqList"]))
        self.assertTrue(all(cyr.search(t["title"]) for t in ru["tickets"]))

    def test_times_are_relative_to_now(self):
        s = shots.demo("en", self.NOW)
        self.assertEqual(s["updatedAt"], "2026-12-16T11:59:00+00:00")
        self.assertLess(s["tickets"][0]["startedAt"], s["tickets"][0]["finishedAt"])


if __name__ == "__main__":
    unittest.main()
