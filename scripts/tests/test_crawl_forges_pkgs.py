import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import crawl_forges_pkgs as cfp  # noqa: E402


class CrawlForgesTests(unittest.TestCase):
    def test_gitlab_record_prefixes_host_and_skips_forks(self):
        proj = {"path_with_namespace": "lhcb/Moore", "description": "LHCb High Level Trigger application",
                "web_url": "https://gitlab.cern.ch/lhcb/Moore", "star_count": 12, "forks_count": 40,
                "topics": ["trigger"], "created_at": "2015-01-01T00:00:00Z", "last_activity_at": "2026-12-01T00:00:00Z",
                "http_url_to_repo": "https://gitlab.cern.ch/lhcb/Moore.git"}
        rec = cfp._gitlab_record(proj, "gitlab.cern.ch", label="CERN")
        self.assertEqual(rec["id"], "gitlab.cern.ch:lhcb/moore")
        self.assertEqual(rec["full_name"], "gitlab.cern.ch:lhcb/Moore")
        self.assertEqual(rec["platform"], "gitlab")
        self.assertIn("cern", rec["topics"])
        self.assertEqual(rec["install_cmd"], "git clone https://gitlab.cern.ch/lhcb/Moore.git")
        self.assertIsNone(cfp._gitlab_record({**proj, "forked_from_project": {"id": 1}}, "gitlab.cern.ch"))
        com = cfp._gitlab_record({**proj, "path_with_namespace": "QEF/q-e", "web_url": "https://gitlab.com/QEF/q-e"}, "gitlab.com")
        self.assertEqual(com["full_name"], "gitlab:QEF/q-e")

    def test_gitlab_com_filters_unstarred_and_traps(self):
        page = [
            {"path_with_namespace": "QEF/q-e", "description": "Quantum ESPRESSO electronic structure", "star_count": 300, "forks_count": 200},
            {"path_with_namespace": "me/empty", "description": "scratch", "star_count": 0, "forks_count": 0},
            {"path_with_namespace": "x/the-quantum-ad-list", "description": "Quantum Ad-List ad blocking", "star_count": 5, "forks_count": 1},
        ]
        with mock.patch.object(cfp, "GITLAB_COM_TOPICS", ["physics"]), \
             mock.patch.object(cfp, "http_get_json", return_value=page):
            recs = cfp.crawl_gitlab_com("weekly")
        self.assertEqual([r["full_name"] for r in recs], ["gitlab:QEF/q-e"])

    def test_sourceforge_directory_parsing(self):
        block = (
            '<li itemprop="itemListElement" class="project-oss  ">'
            '<a href="/projects/elk/" class="result-heading-title"><h3>Elk</h3></a>'
            '<p class="subtitle">All-electron full-potential LAPW code</p>'
            '<div class="description">Elk computes electronic structure of crystalline solids.</div>'
            '<span class="count">1,234 weekly downloads</span>'
            '</li>'
        )
        with mock.patch.object(cfp, "SOURCEFORGE_DIRS", {"physics": 1}), \
             mock.patch.object(cfp, "http_get_text", return_value=f"<ul>{block}</ul>"):
            recs = cfp.crawl_sourceforge("full")
        self.assertEqual(recs[0]["id"], "sf:elk")
        self.assertEqual(recs[0]["platform"], "sourceforge")
        self.assertEqual(recs[0]["full_name"], "sf:Elk")
        self.assertEqual(recs[0]["downloads"], 1234)
        self.assertIn("crystalline", recs[0]["description"])

    def test_institutional_gitlabs_concurrent_preserves_order_and_isolates_failures(self):
        fake_hosts = {
            "gitlab.alpha.example": ("Alpha", 4),
            "gitlab.broken.example": ("Broken", 4),
            "gitlab.beta.example": ("Beta", 4),
        }

        def fake_get_json(url, **kwargs):
            if "gitlab.broken.example" in url:
                raise RuntimeError("host timeout")
            if "gitlab.alpha.example" in url:
                return [{
                    "path_with_namespace": "grp/tool-a",
                    "description": "Monte Carlo detector simulation framework for collider physics",
                    "web_url": "https://gitlab.alpha.example/grp/tool-a",
                    "star_count": 10,
                    "forks_count": 3,
                }]
            return [{
                "path_with_namespace": "grp/tool-b",
                "description": "Gravitational wave strain timeseries analysis toolkit",
                "web_url": "https://gitlab.beta.example/grp/tool-b",
                "star_count": 7,
                "forks_count": 2,
            }]

        with mock.patch.object(cfp, "INSTITUTIONAL_GITLABS", fake_hosts), \
             mock.patch.object(cfp, "http_get_json", side_effect=fake_get_json):
            recs = cfp.crawl_institutional_gitlabs("weekly")
        self.assertEqual(
            [r["id"] for r in recs],
            ["gitlab.alpha.example:grp/tool-a", "gitlab.beta.example:grp/tool-b"],
        )


if __name__ == "__main__":
    unittest.main()
