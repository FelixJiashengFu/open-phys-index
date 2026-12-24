"""Seeds waiting for a sync, renamed seeds and guide checks."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from render_guides import problems  # noqa: E402
from seed_status import record_seed_aliases, seed_recall, with_aliases  # noqa: E402

SYNCED = "2026-12-21T13:34:44Z"


class SeedRecallTests(unittest.TestCase):
    def test_new_seed_is_pending_until_the_catalog_is_newer(self):
        seeds = [{"repo": "a/old"}, {"repo": "a/new", "added": "2026-12-23"}]
        before = seed_recall(seeds, {"a/old"}, SYNCED)
        self.assertEqual((before.found, before.pending, before.missing), (["a/old"], ["a/new"], []))
        after = seed_recall(seeds, {"a/old"}, "2026-12-28T03:40:00Z")
        self.assertEqual(after.missing, ["a/new"])

    def test_renamed_seed_counts_as_found(self):
        r = seed_recall([{"repo": "Old/Name"}], {"new/name"}, SYNCED, {"old/name": "new/name"})
        self.assertEqual(r.found, ["Old/Name"])

    def test_one_deleted_repo_passes_but_a_broken_hydration_does_not(self):
        seeds = [{"repo": f"o/r{i}"} for i in range(100)]
        names = {f"o/r{i}" for i in range(100)}
        self.assertTrue(seed_recall(seeds, names - {"o/r7"}, SYNCED).ok)
        self.assertFalse(seed_recall(seeds, {f"o/r{i}" for i in range(90)}, SYNCED).ok)


class SeedAliasTests(unittest.TestCase):
    def test_domains_and_summary_follow_a_renamed_seed(self):
        seeds_map = {"old/name": {"repo": "Old/Name", "domains": ["optics-amo"]}}
        with tempfile.TemporaryDirectory() as tmp:
            aliases, desc = Path(tmp) / "aliases.json", Path(tmp) / "desc_zh.json"
            desc.write_text(json.dumps({"old/name": "一个光学模拟工具"}), encoding="utf-8")
            got = record_seed_aliases(seeds_map, {"Old/Name": "New/Name", "x/not-a-seed": "y/z"}, aliases, desc)
            self.assertEqual(got, {"old/name": "new/name"})
            self.assertEqual(json.loads(desc.read_text(encoding="utf-8"))["new/name"], "一个光学模拟工具")
            # A later crawl that does not meet the old slug again keeps the rename
            self.assertEqual(record_seed_aliases(seeds_map, {}, aliases, desc), got)
        self.assertEqual(with_aliases(seeds_map, got)["new/name"]["domains"], ["optics-amo"])


class GuideTests(unittest.TestCase):
    def guide(self, **kw):
        g = {"id": "g", "domain": "optics-amo", "title_en": "T", "title_zh": "题", "goal_en": "G", "goal_zh": "目标"}
        g["steps"] = [{"tool": f"o/t{i}", "use_en": "Use", "use_zh": "用"} for i in range(4)]
        return {**g, **kw}

    def test_problems_are_named(self):
        known = {f"o/t{i}": (f"o/t{i}", "https://github.com/o/t") for i in range(4)}
        self.assertFalse([p for p in problems([self.guide()], known) if p.startswith("g:")])
        found = "\n".join(problems([self.guide(domain="alchemy", goal_zh=""), self.guide()], {**known, "o/t1": ("O/T1", "")}))
        for part in ("unknown domain 'alchemy'", "empty goal_zh", "duplicate id", "write 'o/t1' as 'O/T1'"):
            self.assertIn(part, found)
        self.assertIn("neither in the catalog nor a seed", "\n".join(problems([self.guide()], {})))


if __name__ == "__main__":
    unittest.main()
