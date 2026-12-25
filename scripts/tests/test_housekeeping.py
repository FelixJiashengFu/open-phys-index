"""Upkeep repos of whole-crawled physics organizations stay out, their tools and teaching sites stay in."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from merge_all_platforms import purge_off_topic  # noqa: E402
from taxonomy import housekeeping_reason  # noqa: E402

ORGS = {"acme", "idaholab", "unidata"}


def reason(full_name, description="", stars=0, topics=()):
    return housekeeping_reason(
        {"full_name": full_name, "description": description, "stars": stars, "topics": list(topics)}, ORGS
    )


class HousekeepingTests(unittest.TestCase):
    def test_upkeep_repos_are_named(self):
        for args, expected in [
            (("someone/.github", "Community health files"), "org_profile"),
            (("acme/acme.github.io", "The ACME website"), "website"),
            (("acme/acme.org", "Source of the project web site", 90), "website"),
            (("acme/acme-logo", ""), "community"),
            (("acme/workflows", "Reusable GitHub workflows"), "ci"),
            (("acme/acme-feedstock", "A conda-smithy repository for acme."), "packaging"),
            (("acme/acme-nightly-build", "ACME nightly build"), "packaging"),
            (("acme/docker-acme", "Docker images for ACME", 3), "container"),
        ]:
            with self.subTest(repo=args[0]):
                self.assertEqual(reason(*args), expected)

    def test_tools_with_upkeep_like_names_stay(self):
        for args in [
            ("idaholab/LOGOS", "Discrete optimization models for capital budgeting", 17),
            ("acme/aiida-wannier90-workflows", "Automated workflows to compute Wannier functions", 24),
            ("acme/acme.net", "Astronomical image recognition"),
            ("acme/glovebox-simulator-docker", "A containerised ROS simulation of a robot in a glovebox"),
        ]:
            with self.subTest(repo=args[0]):
                self.assertIsNone(reason(*args))

    def test_teaching_sites_and_used_images_stay(self):
        self.assertIsNone(reason("acme/acme-webpage", "Learn CMake", topics=["carpentry-lesson"]))
        self.assertIsNone(reason("acme/acme.github.io", "Interactive quantum circuit simulator"))
        self.assertIsNone(reason("unidata/thredds-docker", "Dockerized THREDDS", 40))

    def test_only_whole_crawled_organizations_are_judged(self):
        self.assertIsNone(reason("someone/someone.github.io", "My website with physics notes"))
        self.assertIsNone(reason("someone/docker-openfoam", "Docker images of OpenFOAM"))

    def test_merge_purge_applies_the_rule_and_keeps_seeds(self):
        site = {"full_name": "acme/website", "desc": "ACME website", "topics": [], "stars": 1}
        tool = {"full_name": "acme/solver", "desc": "Plasma solver", "topics": [], "stars": 1}
        records = {"acme/website": site, "acme/homepage": {**site, "full_name": "acme/homepage"}, "acme/solver": tool}
        kept, dropped = purge_off_topic(records, {"acme/homepage"}, None, ORGS)
        self.assertEqual(set(kept), {"acme/homepage", "acme/solver"})
        self.assertEqual(dropped, {"acme/website": "housekeeping:website"})


if __name__ == "__main__":
    unittest.main()
