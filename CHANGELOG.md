# Changelog

All notable releases and catalog milestones of **OpenPhysIndex** are documented here.

## [v1.0.0] — 2026-12-15

First release of OpenPhysIndex, the physics counterpart of [OpenChemIndex](https://github.com/FelixJiashengFu/open-chem-index).

### Catalog
- Physics taxonomy: 16 domains and 80 subfields, from particle, nuclear and accelerator physics to AI4Physics, instrumentation and education.
- 13 platforms and 29 discovery channels. New physics-specific connectors: ASCL, HepForge, the HEP Software Foundation catalog, Astropy affiliated packages, the Qiskit ecosystem, swMATH, arXiv code links, institutional GitLab instances (CERN, LIGO, MPCDF, DESY, IN2P3, PSI, KIT, ESRF, DKRZ, NEMO …), Spack, Debian Science/Astro blends and the Julia General registry.
- GitHub topic search is sharded by creation date to get past the 1,000-result cap of the search API.
- External crawlers feed their GitHub links back into the GitHub crawler, so a repository linked from ASCL, PyPI, Zenodo or HepForge keeps those provenance bits.
- Physics homonym guards (`electron`, `meson`, `quarkus`, `pulsar`, `quasar`, `telescope.nvim`, KDE `plasma`, crypto `quantum`, game `physics` …) and a trusted-host bonus for institutional physics forges.
- 403 curated GitHub seeds and 118 non-GitHub seeds (FLUKA, PHITS, LALSuite, Gaudi, Herwig, Einstein Toolkit, GENE …), all with curated Chinese summaries.
- Optional connectors: OpenAlex journals need `OPENALEX_API_KEY`; `ZENODO_TOKEN` raises the Zenodo page size.

### Web atlas
- Particle-zoo hero (quarks, leptons, gauge bosons, Higgs, hadrons, nuclei, constants), a Standard-Model favicon and physics domain icons.
- About 95 ZH↔EN physics synonym groups (引力波 ↔ gravitational waves, 张量网络 ↔ tensor network, 核聚变 ↔ fusion …) and a physics glossary for automatic bilingual descriptions.

### Tooling
- README and methodology documents are rendered from `docs/templates/*.tpl` with live catalog numbers; CI fails on drift.
- Physics benchmarks and trap lists in `verify_catalog.py`, `verify_methodology.py` and `verify_frontend.mjs`.
