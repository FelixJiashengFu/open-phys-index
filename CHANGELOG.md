# Changelog

All notable releases and catalog milestones of **OpenPhysIndex** are documented here.

## [Unreleased]

### Guides
- New Guides tab with 35 task routes across all 16 domains, from "read LHC data and set a limit" to "decode a surface code". Each route lists 4 to 8 tools in the order you use them, with one line per step in Chinese and English. The routes live in `data/guides.json`, and `scripts/render_guides.py` renders them to `docs/GUIDES.md` and `docs/GUIDES.zh-CN.md`. CI fails when a tool does not resolve.
- Every tool has its own link: opening a tool puts `?repo=owner/name` in the address bar, and the drawer has a copy-link button. The drawer also lists the routes that use the tool.
- Routes and shared `?repo=` links follow a renamed project: `quantumgizmos/ldpc` and `meshpro/pygmsh` no longer read "in the catalog after the next sync".

### Catalog
- 261 new curated seeds with Chinese summaries (693 in all) for core tools that search could not find, among them GROMACS, OpenMM, PETSc, SymPy, SageMath, SExtractor, MODFLOW 6, OpenModelica, ABACUS, WAVEWATCH III, CICE, ISSM, Py-ART, OpenDrift, OpenGeoSys, OPM, ALPS, LArSoft, Allpix², cctbx and abTEM. They get their rows at the next weekly sync.
- 178 more physics organizations are crawled, 544 in all.
- Organization upkeep guard (`taxonomy.housekeeping_reason`): websites, logos, CI actions, package recipes, nightly builds and little-used container images of the crawled organizations are not tools and leave the catalog at the next sync (about 550 of 99,204 entries). Teaching sites, seeds, and recipes or images with 10 or more stars stay.
- Homonym guard (`taxonomy.homonym_reason`): 21 rules remove repos whose only physics evidence is a word in another sense, such as Pi-hole ("a black hole for Internet advertisements"), HEP packet capture for VoIP, Jira epics, CFD trading bots, the Neutrino build tool and the Tokamak web framework. Each rule has a veto list, so real EPICS, CFD and tokamak tools stay. Together with an extended block list it removed 384 records.
- New off-topic guard (`taxonomy.off_topic_reason`): repos that advertise cracked or "free professional" copies of commercial software (keygen and license phrases, name-derived topic farms, vendor topics on fresh bought-star repos), smart-contract code (LigoLANG, Solidity, Vyper) and editor themes are rejected. The merge now applies it on every run, so weekly syncs no longer carry such repos forward.
- `scripts/prune_off_topic.py` applies the same guard to the published catalog in place. It removed 58 records: 45 software-piracy lures, 11 smart-contract repos and 2 editor themes. 37 of the lures were in this week's "new repos" list.
- Game-physics trap also catches `co-op` and `horror` game repos.
- 29 new curated seeds for well-known tools the crawl had missed, each with a Chinese summary (432 GitHub seeds in all): LAMMPS, OpenFAST, FiPy, TIGRE, DFTK.jl, Ferrite.jl, Albany, Kynema-SGF (formerly AMR-Wind) and Kynema-FMB, ESMValTool and ESMValCore, MPAS, the UFS Weather Model, climt, xESMF, Underworld3, CMS Combine and CombineHarvester, openPMD-api and openPMD-beamphysics, cfspopcon, HyperSpy, py4DSTEM, LiberTEM, pycroscopy, DIALS, scikit-beam, xraylib and PDFfit2.
- `scripts/add_seed_rows.py` adds seeds that the published catalog lacks without a full re-crawl: it reads each repo from the GitHub search API and scores, classifies and ranks it exactly as the weekly refresh does. `scripts/catalog_edit.py` holds the aggregate recompute that it shares with `prune_off_topic.py`.

### Tooling
- A pull request that adds a seed no longer fails CI. Seeds carry an `added` date and count as pending until a sync gives them a row (`scripts/seed_status.py`).
- A seed whose project was renamed keeps its domains and Chinese summary, and one deleted upstream repo no longer blocks the weekly sync. Recall of settled seeds must stay at 98% or more.
- The gzip size in the methodology document is rounded to whole MB, because zlib builds disagree on the decimal and made `render_docs.py --check` fail on some machines.

### Web atlas
- Short or ambiguous synonyms match at word boundaries: 伊辛模型 no longer returns denoising projects, 引力波 no longer returns oligomer or Tezos `ligolib` repos, and `pic` no longer matches "spectroscopic". Language labels match whole words, so 核聚变 and `collider` no longer match ColdFusion or SuperCollider.
- `-negation` is checked per record after the term match, which brings `geant4 -awesome -archived` back under the 60 ms budget.
- About 55 new ZH↔EN synonym groups (about 150 in all): 分子动力学, 量子场论, 弦论, 脉冲星, 中子星, 超新星, 引力透镜, 暗能量, 谱方法, 光滑粒子流体动力学, 软物质, 活性物质, 动力学平均场, 量子蒙特卡洛, 量子光学, 超材料, 超表面, 等离激元, 石墨烯, 量子点, 离子阱, 量子退火, 量子密钥分发, 生物物理, 医学物理, 核磁共振, 自由电子激光, 磁层, 电离层, 地震, 数值天气预报, 希格斯, 缪子, 符号计算 and more.
- `verify_frontend.mjs` checks that these word-fragment matches and off-topic repos stay out, and that searching `lammps`, `openfast`, `fipy` and `tigre` finds each tool.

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
