"""Physics homonyms: a repo goes when the other sense is its only physics evidence, and stays otherwise."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from taxonomy import HOMONYM_RULES, homonym_reason, off_topic_reason, score_physics_relevance  # noqa: E402


def repo(name, desc="", *topics):
    return {"full_name": name, "description": desc, "topics": list(topics), "stars": 50, "forks": 5}


# (reason, off-topic repo, physics repo that shares the word and the context)
CASES = [
    (
        "ad_blocking",
        repo("pi-hole/pi-hole", "A black hole for Internet advertisements", "ad-blocker", "blocker"),
        repo("x/merger", "Black hole merger alerts with a spam filter for false triggers", "black-hole"),
    ),
    (
        "desktop_eyecandy",
        repo("x/darkmatter-grub2-theme", "Dark Matter GRUB Theme", "grub2"),
        repo("x/bh", "Ray-traced black hole as a live wallpaper", "black-hole"),
    ),
    (
        "ui_animation",
        repo("pmndrs/react-spring", "A spring physics based React animation library", "spring-physics", "react"),
        repo("x/pend", "Pendulum physics animations in React for teaching", "physics"),
    ),
    (
        "sip_capture",
        repo("sipcapture/heplify", "Portable and Lightweight HEP Capture Agent for HOMER", "hep", "homer"),
        repo("scikit-hep/uproot", "ROOT I/O in pure Python and NumPy", "hep", "scikit-hep"),
    ),
    (
        "agile_epics",
        repo("x/jira-graph", "Graph visualizer for JIRA tickets' dependencies", "jira", "epics"),
        repo("lnls-sirius/archiver-viewer", "React based EPICS Archiver Viewer", "epics", "redux"),
    ),
    (
        "payments",
        repo("x/payment", "Payment是支付聚合第三方sdk，集成了微信支付、招商一网通支付", "alipay", "cmb"),
        repo("cmbant/CAMB", "Code for Anisotropies in the Microwave Background", "cmb", "cosmology"),
    ),
    (
        "cfd_trading",
        repo("x/ig-api", "IG Trading API for Node.js", "cfd", "fintech"),
        repo("x/gideon", "Finite-difference derivatives for CFD solvers, no trading of accuracy", "cfd"),
    ),
    (
        "js_build_tool",
        repo("neutrinojs/neutrino", "Create and build modern JavaScript projects", "webpack", "neutrino"),
        repo("x/osc", "Neutrino oscillation plots, bundled with webpack", "neutrino"),
    ),
    (
        "web_framework",
        repo("TokamakUI/Tokamak", "SwiftUI-compatible framework for building browser apps with WebAssembly", "tokamak"),
        repo("x/twin", "Tokamak plasma simulator compiled to WebAssembly", "tokamak"),
    ),
    (
        "neural_tensor_net",
        repo("x/ntn", "Neural Tensor Networks for knowledge base completion", "deep-learning"),
        repo("x/dmrg", "Tensor network contraction and DMRG", "tensor-network"),
    ),
    (
        "crypto_mining",
        repo("x/chain", "A blockchain platform that leverages quantum computing", "blockchain", "quantum-computing"),
        repo("x/shor", "Qiskit circuits that estimate Shor attacks on Bitcoin keys", "quantum-computing", "bitcoin"),
    ),
]


class HomonymTests(unittest.TestCase):
    def test_other_sense_goes_and_physics_stays(self):
        for reason, off_topic, physics in CASES:
            with self.subTest(reason=reason):
                self.assertEqual(homonym_reason(off_topic), reason)
                self.assertIsNone(homonym_reason(physics))

    def test_second_physics_word_keeps_the_repo(self):
        self.assertIsNone(
            homonym_reason(repo("x/bh", "Black hole blocklists and gravitational waves", "general-relativity"))
        )

    def test_scorer_and_seeds(self):
        pihole = CASES[0][1]
        self.assertEqual(off_topic_reason(pihole), "homonym:ad_blocking")
        self.assertFalse(score_physics_relevance(pihole, {"topic"})[0])
        self.assertTrue(score_physics_relevance(pihole, {"seed"}, seed_entry={"repo": "pi-hole/pi-hole"})[0])

    def test_hard_block_reaches_carried_over_records(self):
        self.assertEqual(off_topic_reason(repo("google-research/google-research", "Google Research")), "hard_blocked")

    def test_every_rule_is_well_formed(self):
        reasons = [r[0] for r in HOMONYM_RULES]
        self.assertEqual(len(reasons), len(set(reasons)))
        self.assertTrue(all(context and veto for _, _, context, veto in HOMONYM_RULES))


if __name__ == "__main__":
    unittest.main()
