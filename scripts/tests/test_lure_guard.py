"""Commercial-software lures and other off-topic traps stay out of the catalog."""

import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from merge_all_platforms import purge_off_topic  # noqa: E402
from taxonomy import commercial_lure_reason, score_physics_relevance  # noqa: E402

NOW = datetime(2026, 12, 17, tzinfo=timezone.utc)


def lure(**kw):
    repo = {"forks": 0, "stars": 100, "created_at": "2026-12-13T08:00:00Z", "topics": []}
    repo.update(kw)
    return commercial_lure_reason(repo, NOW)


class CommercialLureTests(unittest.TestCase):
    def test_topic_farm_from_repo_name(self):
        self.assertEqual(
            lure(
                full_name="someone/slb-petrel",
                description="Models reservoir properties in the Windows desktop suite Slb Petrel.",
                topics=["cfd", "portable", "slb-petrel", "slb-petrel-2026", "slb-petrel-demo", "slb-petrel-pc"],
            ),
            "topic_farm",
        )

    def test_license_activation_phrase_at_any_age(self):
        self.assertEqual(
            lure(
                full_name="someone/Ansys-Lumerical-FDTD-License-2026-R1",
                description="ANSYS Lumerical FDTD 2026 full license activation guide - unlock all features",
                forks=2,
                stars=13,
                created_at="2024-01-01",
            ),
            "phrase",
        )

    def test_free_professional_download(self):
        self.assertEqual(
            lure(
                full_name="someone/SOLIDWORKS-Design-Ultimate-2026-Free-Professional-3D-CAD",
                description="Get SOLIDWORKS Design Ultimate 2026 for free. Explore finite element analysis.",
            ),
            "phrase",
        )

    def test_physics_topics_stuffed_onto_a_music_product(self):
        self.assertEqual(
            lure(
                full_name="someone/performance-samples-fluid-shorts",
                description="A sample library of short string articulations for composers.",
                topics=["cfd", "computational-fluid-dynamics", "heat-transfer", "sampler", "virtual-instrument"],
            ),
            "stuffing",
        )

    def test_windows_product_without_tooling(self):
        self.assertEqual(
            lure(
                full_name="someone/ansys-sherlock-2024",
                description="Ansys Sherlock 2024 is the Windows application that predicts PCB life.",
            ),
            "windows_product",
        )

    def test_fresh_rules_need_the_bought_star_shape(self):
        product = {
            "full_name": "someone/ansys-sherlock-2024",
            "description": "Ansys Sherlock 2024 is the Windows application that predicts PCB life.",
        }
        self.assertIsNone(lure(**product, forks=3))
        self.assertIsNone(lure(**product, stars=5))
        self.assertIsNone(lure(**product, created_at="2025-01-01"))

    def test_real_tools_are_not_lures(self):
        keep = [
            # An automation wrapper around a commercial Windows solver is real tooling
            {
                "full_name": "someone/PLAXIS-MCP",
                "description": "MCP server that automates PLAXIS on Windows through its Python API.",
                "topics": ["plaxis", "geotechnics", "mcp"],
            },
            # Fracture mechanics talks about cracks
            {
                "full_name": "lab/3d-aspects-plasticity-induced-crack-closure",
                "description": "Crack propagation finite element model for fracture surface pressure",
                "topics": ["crack", "crack-propagation", "fatigue-crack"],
            },
            # A line-list repacker is not a cracked plugin repack
            {"full_name": "pcubillos/repack", "description": "Repack and compress line-transition data"},
            # Workflow executors are not script-hub exploits
            {"full_name": "AgnostiqHQ/covalent-slurm-plugin", "description": "Executor plugin interfacing Covalent with Slurm"},
            # A fresh, fork-less but genuine science repo
            {
                "full_name": "someone/QuaST",
                "description": "A Julia quadtree spectral-element solver for 2-D mantle convection.",
                "topics": ["geodynamics", "mantle-convection"],
            },
        ]
        for repo in keep:
            with self.subTest(repo=repo["full_name"]):
                self.assertIsNone(lure(**repo))

    def test_relevance_rejects_lures_even_with_physics_words(self):
        ok, _, reason = score_physics_relevance(
            {
                "full_name": "someone/ansys-fluent-2024-r2",
                "description": "For CFD engineers, Ansys Fluent 2024 R2 is the Windows solver for turbulence.",
                "topics": ["cfd", "turbulence", "ansys-fluent-2024-r2-demo", "ansys-fluent-2024-r2-pc"],
                "stars": 96,
                "forks": 0,
                "created_at": datetime.now(timezone.utc).isoformat(),
            },
            {"topic"},
        )
        self.assertFalse(ok)
        self.assertTrue(reason.startswith("lure:"))

    def test_seeds_bypass_the_guard(self):
        repo = {
            "full_name": "someone/tool-license-2026",
            "description": "license activation guide",
        }
        ok, _, reason = score_physics_relevance(repo, {"seed"}, seed_entry={"repo": "someone/tool-license-2026"})
        self.assertTrue(ok)
        self.assertEqual(reason, "seed")


class OffTopicTrapTests(unittest.TestCase):
    def test_smart_contract_languages(self):
        ok, _, reason = score_physics_relevance(
            {
                "full_name": "someone/tezos-art-oracles",
                "description": "Blockchain oracles for physical art installations measuring temperature",
                "language": "LigoLANG",
                "topics": ["physics"],
            },
            {"topic"},
        )
        self.assertFalse(ok)
        self.assertEqual(reason, "trap:blockchain")

    def test_editor_colour_themes(self):
        ok, _, reason = score_physics_relevance(
            {
                "full_name": "someone/quantum-reimagined",
                "description": "Nine distinctive Visual Studio Code color themes",
                "topics": ["color-theme", "quantum", "quantum-computing"],
            },
            {"topic"},
        )
        self.assertFalse(ok)
        self.assertEqual(reason, "trap:editor_theme")

    def test_multiplayer_horror_game(self):
        ok, _, reason = score_physics_relevance(
            {
                "full_name": "someone/yapyap-coop",
                "description": "Cooperative multiplayer adventure built for shared play.",
                "topics": ["co-op", "horror", "multiplayer", "physics"],
            },
            {"topic"},
        )
        self.assertFalse(ok)
        self.assertEqual(reason, "trap:game_physics")


class PurgeTests(unittest.TestCase):
    def test_purge_runs_on_loaded_records_and_keeps_seeds(self):
        bait = {
            "full_name": "someone/autodesk-cfd-2026",
            "desc": "For CFD engineers, Autodesk Cfd 2026 is the Windows app for flow simulation.",
            "topics": ["cfd", "autodesk-cfd-2026-demo", "autodesk-cfd-2026-pc"],
            "stars": 100,
            "forks": 0,
            "created_date": "2026-12-14",
        }
        real = {
            "full_name": "OpenFOAM/OpenFOAM-dev",
            "desc": "OpenFOAM development repository",
            "topics": ["cfd"],
            "stars": 1500,
            "forks": 900,
            "created_date": "2014-05-01",
        }
        records = {"someone/autodesk-cfd-2026": bait, "openfoam/openfoam-dev": real, "seeded/x-license-2026": {
            "full_name": "seeded/x-license-2026", "desc": "license activation guide", "topics": [],
        }}
        kept, dropped = purge_off_topic(records, {"seeded/x-license-2026"}, NOW)
        self.assertEqual(set(kept), {"openfoam/openfoam-dev", "seeded/x-license-2026"})
        self.assertEqual(dropped, {"someone/autodesk-cfd-2026": "lure:topic_farm"})

    def test_purge_drops_smart_contracts_by_language(self):
        records = {
            "someone/ligolib": {
                "full_name": "someone/ligolib",
                "desc": "Smart-contracts library for the Tezos ecosystem",
                "language": "LigoLANG",
                "topics": [],
            }
        }
        kept, dropped = purge_off_topic(records, set(), NOW)
        self.assertEqual(kept, {})
        self.assertEqual(dropped, {"someone/ligolib": "trap:blockchain"})


if __name__ == "__main__":
    unittest.main()
