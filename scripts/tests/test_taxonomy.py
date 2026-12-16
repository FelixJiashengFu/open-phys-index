import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from taxonomy import (  # noqa: E402
    ARXIV_SUBCATEGORY,
    DOMAIN_INDEX,
    DOMAINS,
    PLATFORMS,
    SOURCE_BIT,
    SOURCES,
    SUBCATEGORY_LIST,
    arxiv_topic,
    classify_repo,
    compute_quality_and_flags,
    days_since,
    normalize_platform,
    normalize_source,
    score_physics_relevance,
)


def accepted(repo, signals=("topic",), **kw):
    return score_physics_relevance(repo, set(signals), **kw)[0]


class TaxonomyContractTests(unittest.TestCase):
    def test_sixteen_domains_eighty_subfields(self):
        self.assertEqual(len(DOMAINS), 16)
        self.assertEqual(len(SUBCATEGORY_LIST), 80)
        ids = [s["id"] for s in SUBCATEGORY_LIST]
        self.assertEqual(len(ids), len(set(ids)), "subcategory ids must be unique")
        for d in DOMAINS:
            self.assertTrue(d["name_zh"] and d["name_en"] and d["icon"])

    def test_platforms_and_sources_contract(self):
        self.assertEqual(len(PLATFORMS), 13)
        self.assertEqual(PLATFORMS[0]["id"], "github")
        self.assertEqual(len(SOURCES), 29)
        self.assertEqual(SOURCES[:8], ["topic", "readme", "org", "awesome", "joss", "crates", "npm", "seed"])
        for i, s in enumerate(SOURCES):
            self.assertEqual(SOURCE_BIT[s], 1 << i)
        self.assertEqual(normalize_source("scikit-hep"), "hsf")
        self.assertEqual(normalize_source("zbmath"), "swmath")
        self.assertEqual(normalize_source("cern-gitlab"), "gitlab")
        self.assertEqual(normalize_platform("github"), "github")

    def test_arxiv_categories_map_to_known_subfields(self):
        subs = {s["id"] for s in SUBCATEGORY_LIST}
        for cat, sub in ARXIV_SUBCATEGORY.items():
            self.assertIn(sub, subs, f"{cat} -> {sub}")
        self.assertEqual(arxiv_topic("astro-ph.CO"), "arxiv-astro-ph-co")


class RelevanceTests(unittest.TestCase):
    def test_flagship_physics_repos_accepted(self):
        cases = [
            {"full_name": "scikit-hep/uproot5", "description": "ROOT I/O in pure Python and NumPy.",
             "topics": ["root", "hep", "particle-physics"], "stars": 260},
            {"full_name": "NanoComp/meep", "description": "free finite-difference time-domain (FDTD) software for electromagnetic simulations",
             "topics": ["fdtd", "photonics", "electromagnetism"], "stars": 1400},
            {"full_name": "lululxvi/deepxde", "description": "A library for scientific machine learning and physics-informed learning",
             "topics": ["pinn", "physics-informed-neural-networks"], "stars": 3000},
            {"full_name": "PlasmaPy/PlasmaPy", "description": "An open source Python package for plasma research and education",
             "topics": ["plasma-physics"], "stars": 600},
            {"full_name": "gwastro/pycbc", "description": "Core package to analyze gravitational-wave data",
             "topics": ["gravitational-waves"], "stars": 340},
        ]
        for repo in cases:
            self.assertTrue(accepted(repo), repo["full_name"])

    def test_zero_topic_repo_with_strong_description_accepted(self):
        repo = {"full_name": "someone/lattice-hmc", "description": "Hybrid Monte Carlo for lattice QCD gauge field generation on GPUs",
                "topics": [], "stars": 4}
        self.assertTrue(accepted(repo, ("readme",)))

    def test_homonym_traps_rejected(self):
        traps = [
            {"full_name": "electron/electron", "description": "Build cross-platform desktop apps with JavaScript, HTML, and CSS",
             "topics": ["electron"], "stars": 115000},
            {"full_name": "acme/quantumult-rules", "description": "Quantumult X proxy rules", "topics": ["quantumult"], "stars": 900},
            {"full_name": "acme/redshift-etl", "description": "Amazon Redshift ETL helpers", "topics": ["redshift", "aws"], "stars": 50},
            {"full_name": "KDE/plasma-workspace", "description": "KDE Plasma workspace", "topics": ["kde", "plasma"], "stars": 200},
            {"full_name": "acme/kyber-go", "description": "Post-quantum KEM Kyber in Go", "topics": ["post-quantum", "cryptography"], "stars": 70},
            {"full_name": "acme/unity-physics-game", "description": "Platformer game with physics made in Unity", "topics": ["physics", "unity"], "stars": 40},
            {"full_name": "acme/quantum-ad-list", "description": "The Quantum Ad-List: precision ad blocking", "topics": ["adblock"], "stars": 30},
        ]
        for repo in traps:
            self.assertFalse(accepted(repo), repo["full_name"])

    def test_trusted_lab_forge_counts_as_physics_evidence(self):
        rec = {"full_name": "gitlab.cern.ch:lhcb/Moore", "platform": "gitlab", "url": "https://gitlab.cern.ch/lhcb/Moore",
               "description": "Configuration and tests for the LHCb High Level Trigger application", "topics": []}
        self.assertTrue(accepted(rec, ("gitlab",)))

    def test_chemistry_gui_mentioning_gamess_is_not_a_game_trap(self):
        rec = {"full_name": "sf:Gabedit", "platform": "sourceforge",
               "description": "Gabedit is a GUI for FireFly (PC-Gamess) and Gaussian computational chemistry packages"}
        self.assertNotEqual(score_physics_relevance(rec, {"sourceforge"})[2], "trap:game_physics")


class ClassificationTests(unittest.TestCase):
    def test_classification_routes_to_expected_domains(self):
        cases = [
            ({"full_name": "scikit-hep/pyhf", "description": "pure-Python HistFactory statistical fits for HEP", "topics": ["hep", "statistics"]}, "hep-particle"),
            ({"full_name": "qutip/qutip", "description": "Quantum Toolbox in Python for open quantum systems", "topics": ["quantum", "lindblad"]}, "quantum-information"),
            ({"full_name": "x/tokamak-eq", "description": "Grad-Shafranov MHD equilibrium solver for tokamaks", "topics": ["fusion", "tokamak"]}, "plasma-fusion"),
            ({"full_name": "x/cmb-power", "description": "CMB power spectrum Boltzmann code for cosmology", "topics": ["cosmology", "cmb"]}, "astro-cosmo"),
        ]
        for repo, want in cases:
            primary, doms, subs, _ = classify_repo(repo, {"topic"})
            self.assertIn(want, doms, f"{repo['full_name']}: {primary} {doms} {subs}")
            for s in subs:
                self.assertIn(s, {x["id"] for x in SUBCATEGORY_LIST})

    def test_seed_entry_overrides_domains(self):
        seed = {"repo": "x/y", "domains": ["accelerator-beam"], "subcategories": ["beam-dynamics"], "note": ""}
        primary, doms, subs, _ = classify_repo({"full_name": "x/y", "description": "tool"}, {"seed"}, seed_entry=seed)
        self.assertEqual(primary, "accelerator-beam")
        self.assertIn("beam-dynamics", subs)

    def test_awesome_list_flag(self):
        _, doms, _, is_awesome = classify_repo(
            {"full_name": "x/awesome-physics", "description": "A curated list of awesome physics software", "topics": ["awesome-list", "physics"]},
            {"awesome"},
        )
        self.assertTrue(is_awesome)
        self.assertIn(DOMAINS[DOMAIN_INDEX["general-education"]]["id"], doms)


class QualityTests(unittest.TestCase):
    def test_quality_bounds_archive_penalty_and_release_bonus(self):
        base = {"full_name": "x/y", "platform": "github", "description": "Lattice QCD solver", "stars": 100,
                "license": "MIT", "release_tag": "v1.0.0", "is_archived": False}
        q0, f0 = compute_quality_and_flags(base, 60, 10, 200, {"topic"}, False)
        q_arch, f_arch = compute_quality_and_flags({**base, "is_archived": True}, 60, 10, 200, {"topic"}, False)
        q_norel, _ = compute_quality_and_flags({**base, "release_tag": ""}, 60, 10, 200, {"topic"}, False)
        self.assertTrue(1.0 <= q0 <= 100.0)
        self.assertAlmostEqual(q0 - q_arch, 18.0)
        self.assertAlmostEqual(q0 - q_norel, 8.0)
        self.assertTrue(f_arch & 1)
        self.assertFalse(f0 & 1)

    def test_days_since_accepts_date_only(self):
        self.assertGreater(days_since("2020-01-01"), 365)
        self.assertGreaterEqual(days_since(""), 0)


if __name__ == "__main__":
    unittest.main()
