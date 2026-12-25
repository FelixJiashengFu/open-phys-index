import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import crawl_science_ai as csa  # noqa: E402


class CrawlScienceTests(unittest.TestCase):
    def test_ascl_records_dates_github_links_and_peer_review(self):
        payload = {
            "1": {"ascl_id": "1105.012", "title": "emcee: The MCMC Hammer",
                  "abstract": "emcee is an extensible, pure-Python implementation of an affine invariant MCMC ensemble sampler.",
                  "site_list": ["https://emcee.readthedocs.io", "https://github.com/dfm/emcee"],
                  "described_in": ["https://ui.adsabs.harvard.edu/abs/2013PASP..125..306F"]},
            "2": {"ascl_id": "9903.001", "title": "XSPEC: An X-ray spectral fitting package", "abstract": "", "site_list": []},
            "3": {"ascl_id": "", "title": "no id"},
        }
        with mock.patch.object(csa, "http_get_json", return_value=payload):
            recs = csa.crawl_ascl("full")
        self.assertEqual(len(recs), 2)
        emcee = next(r for r in recs if r["full_name"] == "ascl:emcee")
        self.assertEqual(emcee["platform"], "ascl")
        self.assertEqual(emcee["github_url"], "https://github.com/dfm/emcee")
        self.assertEqual(emcee["homepage"], "https://emcee.readthedocs.io")
        self.assertTrue(emcee["is_peer_reviewed"])
        self.assertTrue(emcee["created_at"].startswith("2011-05"))
        xspec = next(r for r in recs if r["full_name"] == "ascl:XSPEC")
        self.assertTrue(xspec["created_at"].startswith("1999-03"))

    def test_hepforge_listing_parsed(self):
        html = ("<dl><dt><a href='https://herwig.hepforge.org'><strong>Herwig</strong></a></dt>"
                "<dd>Multi-purpose particle physics event generator.</dd>"
                "<dt><a href='https://rivet.hepforge.org/'><strong>Rivet</strong></a></dt>"
                "<dd>Robust Independent Validation of Experiment and Theory.</dd></dl>")
        with mock.patch.object(csa, "http_get_text", return_value=html):
            recs = csa.crawl_hepforge("full")
        names = {r["full_name"] for r in recs}
        self.assertEqual(names, {"hepforge:Herwig", "hepforge:Rivet"})
        self.assertTrue(all(r["platform"] == "hepforge" and r["url"].rstrip("/").endswith(".hepforge.org") for r in recs))

    def test_openalex_skips_cleanly_without_api_key(self):
        with mock.patch.dict("os.environ", {"OPENALEX_API_KEY": ""}):
            with self.assertRaises(RuntimeError):
                csa.crawl_openalex("weekly")

    def test_huggingface_drops_quantized_chat_reuploads(self):
        items = [
            {"id": "nvidia/physicsnemo-fno", "downloads": 900, "likes": 12, "tags": ["physics", "pde", "neural-operator"]},
            {"id": "mradermacher/Physics-Llama-GGUF", "downloads": 5000, "likes": 4, "tags": ["gguf", "physics", "conversational"]},
        ]

        def fake_json(url, **kw):
            return items if "/models?" in url and "search=physics" in url else []

        with mock.patch.object(csa, "http_get_json", side_effect=fake_json):
            recs = csa.crawl_huggingface("weekly")
        ids = {r["id"] for r in recs}
        self.assertIn("hf:model:nvidia/physicsnemo-fno", ids)
        self.assertFalse(any("gguf" in i.lower() for i in ids))

    def test_physics_term_filter(self):
        self.assertTrue(csa.is_physicsy("Gyrokinetic turbulence code for tokamak plasmas"))
        self.assertFalse(csa.is_physicsy("Accounting spreadsheet helper"))

    def test_crawl_qiskit_rejects_untrusted_download_url(self):
        listing = [
            {"name": "evil_http.toml", "download_url": "http://raw.githubusercontent.com/Qiskit/ecosystem/main/a.toml"},
            {"name": "evil_host.toml", "download_url": "https://evil.example.org/a.toml"},
            {"name": "evil_file.toml", "download_url": "file:///etc/passwd"},
            {"name": "good.toml", "download_url": "https://raw.githubusercontent.com/Qiskit/ecosystem/main/good.toml"},
        ]
        good_toml = 'name = "qiskit-good"\nurl = "https://github.com/Qiskit/qiskit-good"\ndescription = "Quantum circuit simulator"\n'
        fetched: list[str] = []

        def fake_get_text(url, **kwargs):
            fetched.append(url)
            return good_toml

        with mock.patch.object(csa, "http_get_json", return_value=listing), mock.patch.object(
            csa, "http_get_text", side_effect=fake_get_text
        ), mock.patch("socket.getaddrinfo", return_value=[(2, 1, 6, "", ("185.199.108.133", 443))]):
            recs = csa.crawl_qiskit("weekly")

        self.assertEqual(fetched, ["https://raw.githubusercontent.com/Qiskit/ecosystem/main/good.toml"])
        self.assertEqual(len(recs), 1)
        self.assertEqual(recs[0]["id"], "qiskit:qiskit-good")


if __name__ == "__main__":
    unittest.main()
