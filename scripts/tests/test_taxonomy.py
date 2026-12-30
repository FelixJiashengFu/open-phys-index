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


class _ForbiddenSubcategoryPatterns:
    def items(self):
        raise AssertionError("classify_repo must use the inverted index, not SUBCATEGORY_PATTERNS")

    def __iter__(self):
        raise AssertionError("classify_repo must use the inverted index, not SUBCATEGORY_PATTERNS")

    def __getitem__(self, key):
        raise AssertionError("classify_repo must use the inverted index, not SUBCATEGORY_PATTERNS")


class InvertedIndexParityAndRegressionTests(unittest.TestCase):
    @staticmethod
    def _reference_score_subcategories(taxonomy_mod, topic_set, name_text, desc, query_hints, readme):
        sub_scores = {}
        for sub_id, pat_list in taxonomy_mod.SUBCATEGORY_PATTERNS.items():
            pts = 0.0
            for kw, pat in pat_list:
                if kw in topic_set:
                    pts += 5
                    continue
                if kw in taxonomy_mod.TOPIC_ONLY_KEYWORDS:
                    if pat.search(name_text):
                        pts += 2
                    continue
                if pat.search(name_text):
                    pts += 4
                elif pat.search(desc) or pat.search(query_hints):
                    pts += 3
                elif pat.search(readme):
                    pts += 1.5
            if pts > 0:
                if sub_id in taxonomy_mod.GENERIC_SUBCATEGORIES:
                    pts *= 0.4
                sub_scores[sub_id] = pts
        return sub_scores

    def test_inverted_index_parity_with_reference_loop_on_catalog_and_edge_cases(self):
        import json
        import re
        import taxonomy as taxonomy_mod

        repos_path = Path(__file__).resolve().parents[2] / "public" / "data" / "repos.json"
        with repos_path.open("r", encoding="utf-8") as f:
            payload = json.load(f)
        fields = payload["fields"]
        idx = {name: i for i, name in enumerate(fields)}
        topics_vocab = payload.get("topicsVocab")
        rows = payload["rows"][:500]
        self.assertGreaterEqual(len(rows), 500)

        cases = [
            (
                {
                    "full_name": row[idx["fullName"]],
                    "description": row[idx["desc"]],
                    "topics": (
                        [topics_vocab[t] for t in (row[idx["topics"]] or []) if isinstance(t, int) and 0 <= t < len(topics_vocab)]
                        if isinstance(topics_vocab, list)
                        else (row[idx["topics"]] or [])
                    ),
                    "url": row[idx["url"]],
                    "readme_snippet": "",
                },
                set(),
            )
            for row in rows
        ]
        # Edge cases: mixed-case spectralDNS, non-ASCII moiré/schrödinger, trailing punctuation q#/su(3)/athena++, TOPIC_ONLY_KEYWORDS, #sat, Chinese text
        cases.extend([
            (
                {"full_name": "org/spectralDNS-q#", "description": "spectralDNS simulation with moiré lattice, su(3), q#, athena++, and #sat 数学建模",
                 "topics": ["lattice-qcd", "class"], "readme_snippet": "nonlinear schrödinger equation and rayleigh-bénard convection"},
                {"topic:physics"},
            ),
            (
                {"full_name": "org/class-fits", "description": "class fits plasma turbulence with freefem++ and bout++2",
                 "topics": ["fits"], "readme_snippet": "garfield++ detector simulation"},
                {"readme:condensed-matter"},
            ),
        ])

        for repo, signals in cases:
            full_name = (repo.get("full_name") or "").lower()
            desc = (repo.get("description") or "").lower()
            topic_set = {t.lower() for t in (repo.get("topics") or [])}
            readme = (repo.get("readme_snippet") or "").lower()
            query_hints = " ".join(s for s in signals if ":" in s).lower()
            name_text = re.sub(r"[/_.:]", " ", full_name)

            got = taxonomy_mod._score_subcategories(topic_set, name_text, desc, query_hints, readme)
            want = self._reference_score_subcategories(taxonomy_mod, topic_set, name_text, desc, query_hints, readme)
            self.assertEqual(got, want, f"Subcategory score mismatch for {repo['full_name']}")

    def test_classify_repo_uses_inverted_index_not_linear_patterns_loop(self):
        from unittest import mock
        import taxonomy as taxonomy_mod

        self.assertTrue(taxonomy_mod._SUBCATEGORY_TOKEN_INDEX)
        self.assertTrue(taxonomy_mod._TOPIC_TO_ENTRIES)
        self.assertEqual(set(taxonomy_mod.SUBCATEGORY_PATTERNS.keys()), set(taxonomy_mod.SUBCATEGORY_RULES.keys()))

        with mock.patch.object(taxonomy_mod, "SUBCATEGORY_PATTERNS", _ForbiddenSubcategoryPatterns()):
            primary, doms, subs, _ = classify_repo(
                {
                    "full_name": "org/lattice-qcd-sim",
                    "description": "High-performance lattice QCD and su(3) gauge theory solver",
                    "topics": ["lattice-qcd"],
                    "readme_snippet": "Supports GPU acceleration",
                },
                {"topic:hep"},
            )
        self.assertEqual(primary, "hep-particle")
        self.assertIn("hep-particle", doms)
        self.assertTrue(subs)


if __name__ == "__main__":
    unittest.main()
