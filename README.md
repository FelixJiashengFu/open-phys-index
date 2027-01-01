<!-- GENERATED FILE: edit docs/templates/README.md.tpl and run `python scripts/render_docs.py`. Numbers are recomputed from public/data on every weekly sync. -->

<div align="center">

<img src="docs/assets/logo.svg" width="96" alt="OpenPhysIndex logo">

<h1>OpenPhysIndex</h1>

<p><b>A weekly-updated, multi-platform atlas of open-source physics software: particle &amp; nuclear physics, astrophysics, gravitational waves, condensed matter, quantum computing, optics, plasma &amp; fusion, CFD, geophysics and AI4Physics</b><br>
101,354 verified tools · 12 platforms · 29 discovery channels · 16 domains · 80 subfields · bilingual ZH+EN search under 60 ms</p>

<p>
  <a href="https://felixjiashengfu.github.io/open-phys-index/"><img alt="Live Web Atlas" src="https://img.shields.io/badge/live%20atlas-101%2C354%20tools-7c3aed?style=flat-square"></a>
  <a href="#ecosystem-panorama-13-platforms"><img alt="platforms and channels" src="https://img.shields.io/badge/platforms-12%20%C2%B7%2029%20channels-0f766e?style=flat-square"></a>
  <a href="#16-physics-domains"><img alt="domains and subfields" src="https://img.shields.io/badge/domains-16%20%C2%B7%2080%20subfields-ea580c?style=flat-square"></a>
  <a href="docs/METHODOLOGY_AND_ARCHITECTURE.md"><img alt="20 methodology checks" src="https://img.shields.io/badge/methodology-20%20checks-15803d?style=flat-square"></a>
  <a href=".github/workflows/ci.yml"><img alt="CI python math frontend" src="https://img.shields.io/badge/CI-python%20%2B%20math%20%2B%20vite-2563eb?style=flat-square"></a>
  <a href="LICENSE"><img alt="License MIT" src="https://img.shields.io/badge/license-MIT-4f46e5?style=flat-square"></a>
</p>

<p><b>English</b> · <a href="README.zh-CN.md">简体中文</a></p>

<p align="center"><a href="https://github.com/FelixJiashengFu/open-phys-index#start-of-content" title="Open the repository and select Star at the top right"><img src=".github/star.svg" width="192" height="36" alt="Star on GitHub · open-phys-index"></a></p>

<p>
  <a href="https://felixjiashengfu.github.io/open-phys-index/"><strong>▶ Live Web Atlas</strong></a> ·
  <a href="#what-this-is">What This Is</a> ·
  <a href="#ecosystem-panorama-13-platforms">Ecosystem</a> ·
  <a href="#16-physics-domains">Domains</a> ·
  <a href="#mathematical--algorithmic-foundations">Methodology &amp; Math</a> ·
  <a href="#architecture--weekly-automation">Architecture</a> ·
  <a href="#quick-start--programmatic-usage">Quick Start</a> ·
  <a href="#verification-ci--license">Verification &amp; License</a>
</p>

<img src="docs/assets/hero-preview.svg" width="920" alt="Entry counts and shares for 16 physics fields, with a heatmap of the number of entries shared by each pair.">

<sub>Panel A shows shares of all 101,354 entries. An entry can belong to several fields. Both axes in B use the field numbers from A. Slashes mark self-comparisons.</sub>

</div>

---

## What This Is

Much of the core physics software is not on GitHub's `physics` topic, and some of it is not on GitHub at all:

- **Institutional forges.** Gravitational-wave pipelines (`LALSuite`, `GstLAL`) live on `git.ligo.org`, LHC frameworks (`Gaudi`, `Garfield++`, `HepMC3`) on `gitlab.cern.ch`, and cosmology codes (`GADGET-4`, `AREPO`) on MPCDF.
- **HepForge.** Event generators and BSM spectrum tools (`Herwig`, `WHIZARD`, `SARAH`, `EvtGen`).
- **ASCL and swMATH.** Thousands of astrophysics codes are registered in the Astrophysics Source Code Library, and mathematical-physics software is indexed by swMATH.
- **Lab websites.** Flagship executables such as `FLUKA`, `PHITS`, `GENE`, `CASA` and the `Einstein Toolkit` are distributed from their own sites.
- **Package registries.** PyPI, conda-forge, Spack, Debian Science and the Julia General registry each hold a large share.
- **Data and model hubs.** Archived paper code carries Zenodo DOIs, and physics foundation models and datasets live on Hugging Face.

Specialised low-star GitHub repositories stay invisible to lists sorted by stars.

**`OpenPhysIndex`** puts all of them into one deduplicated atlas, synced every week. It adds bilingual (ZH + EN) descriptions, structured operators, about 150 ZH↔EN physics synonym groups with bitmask filtering, and a documented ranking formula.

<table>
  <tr>
    <td align="center" width="25%"><h3>101,354</h3><sub>Verified physics tools<br>88,431 GitHub · 12,923 beyond GitHub</sub></td>
    <td align="center" width="25%"><h3>12 × 29</h3><sub>Populated platforms<br>× discovery channels</sub></td>
    <td align="center" width="25%"><h3>50,384</h3><sub>Active niche gems (&lt;60★)<br>from a G = 0.9317 long tail</sub></td>
    <td align="center" width="25%"><h3>&lt; 60 ms</h3><sub>Search latency gate (CI)<br>24.64 MB columnar index (1.91×)</sub></td>
  </tr>
</table>

| What you want to do | Entry point | What it gives you |
|---|---|---|
| **Explore and filter all 101,354 tools** | [**Live Web Atlas**](https://felixjiashengfu.github.io/open-phys-index/) (`src/`) | Search with `lang:`, `license:`, `platform:`, `stars:>` and `-negation`; ZH↔EN synonyms such as 引力波 ↔ gravitational waves; 16 domains; 12 platforms; Lorenz and reliability analytics; CSV/JSON export |
| **Start from a task** | [**Guides tab**](https://felixjiashengfu.github.io/open-phys-index/?tab=guides) · [`docs/GUIDES.md`](docs/GUIDES.md) | 35 routes, such as fitting an exoplanet transit or decoding a surface code. Each lists a few tools in the order you use them |
| **Read the 8-chapter math & architecture notes** | [`docs/METHODOLOGY_AND_ARCHITECTURE.md`](docs/METHODOLOGY_AND_ARCHITECTURE.md) | Derivations from the 29-bit provenance mask and Gini $`G=0.9317`$ to $`s^\star=2{,}153\star`$ saturation, with 20 checks |
| **Query the compact index from code** | [`public/data/repos.json`](public/data/repos.json) · [`meta.json`](public/data/meta.json) | 21-column dictionary/bitmask schema (`1.91×` smaller than keyed JSON) plus 821 curated [`desc_zh.json`](public/data/desc_zh.json) summaries |
| **Suggest a missing physics tool or run a local sync** | [Submit issue](https://github.com/FelixJiashengFu/open-phys-index/issues/new?template=submit-repo.yml) · [`scripts/sync_refresh.py`](scripts/sync_refresh.py) | Submissions from any of the 12 forges or registries, plus a batched GraphQL refresh |

Three engineering guarantees:

1. **Physics homonyms are rejected.** Physics words collide with unrelated software: `electron` (desktop apps), `quarkus` (Java), `meson` (build system), `pulsar` (messaging), `quasar` (Vue), `telescope.nvim`, `particles.js`, KDE `plasma` and crypto `quantum` tokens. Even Pi-hole once got in as "a black hole for Internet advertisements". Every candidate passes [`score_physics_relevance`](scripts/taxonomy.py) with negative boundary guards. Trusted physics orgs and institutional forges take precedence. Unit tests and catalog gates check this.
2. **Each tool appears once.** When a PyPI, conda, Spack, Zenodo, ASCL or HepForge record shares a GitHub slug, DOI or specific homepage with another record, `merge_all_platforms.py` folds it into the canonical card. Provenance bits, normalized licenses, install commands and peer-review flags carry over. The result has **zero duplicate `full_name` keys** across all 101,354 entries.
3. **Counts add up and outputs are deterministic.** Platform, language and license partitions each sum to exactly $`101{,}354`$. `scripts/gen_visuals.py` writes byte-identical SVG figures on every run.

---

## Ecosystem Panorama (13 Platforms)

<div align="center">
<img src="docs/assets/ecosystem-panorama.svg" width="920" alt="Platform counts on a logarithmic scale, with the ten most common language and license labels. 12.8% of entries come from outside GitHub.">
</div>

<!-- oci:sort-rows col=4 -->

| # | Platform ID | Integrated sources & coverage | Tools | Share |
|---:|---|---|---:|---:|
| 0 | `github` | 270 strict topics, 104 README queries, 544 physics orgs, 20 awesome lists, JOSS, arXiv code links, crates.io, npm, 693 curated seeds | **88,431** | 87.2% |
| 1 | `swmath` | swMATH, the zbMATH Open software index for mathematical and computational physics | **4,489** | 4.4% |
| 2 | `conda-pypi` | PyPI, conda-forge, Spack, Debian Science/Astro blends and other registries via ecosyste.ms | **2,447** | 2.4% |
| 3 | `gitlab` | GitLab.com and institutional forges: `gitlab.cern.ch`, `git.ligo.org`, MPCDF, DESY, IN2P3, PSI, KIT, ESRF, DKRZ and NEMO, plus Bitbucket (`LALSuite`, `Gaudi`, `GADGET-4`, `Quantum ESPRESSO`) | **1,555** | 1.5% |
| 4 | `ascl` | Astrophysics Source Code Library, the curated registry of astronomy and astrophysics codes | **1,257** | 1.2% |
| 5 | `zenodo` | DOI-minted research software archives on Zenodo and Figshare | **1,103** | 1.1% |
| 6 | `sourceforge` | Classic open-source physics desktop and HPC tools (`Elk`, `XMDS2`, `Gerris`, `JaxoDraw`, `REDUCE`) | **842** | 0.8% |
| 7 | `huggingface` | Physics foundation models, simulation datasets (`The Well`, PDE benchmarks) and interactive Spaces | **469** | 0.5% |
| 8 | `physics-dir` | Physics software directories: HEP Software Foundation, Astropy affiliated packages, the Qiskit ecosystem and the Research Software Directory | **244** | 0.2% |
| 9 | `hepforge` | HepForge particle-physics hosting: event generators, loop libraries, BSM spectrum and dark-matter codes (`Herwig`, `WHIZARD`, `SARAH`, `EvtGen`, `GiBUU`) | **240** | 0.2% |
| 10 | `julia-matlab` | Julia General registry (`Oceananigans.jl`, `ITensors.jl`, `Trixi.jl`) and MATLAB File Exchange | **219** | 0.2% |
| 11 | `academic-web` | Standalone lab and collaboration sites (`FLUKA`, `PHITS`, `SRIM`, `GENE`, `CASA`, `HEASoft`, `Einstein Toolkit`, `OOMMF`) | **58** | 0.1% |
| 12 | `journals` | Peer-reviewed software journals via OpenAlex (`Computer Physics Communications`, `SoftwareX`, `JOSS`, `SciPost Physics Codebases`). Optional: needs an `OPENALEX_API_KEY` | **0** | 0.0% |

<!-- /oci:sort-rows -->

---

## 16 Physics Domains

Every entry carries a 16-bit domain bitmask (`domMask`) and a list of indices into the 80 subfields (`subIdxs`). Across the 101,354 entries there are **124,823** domain assignments in total, or **1.232 domains per tool**. The Shannon entropy is $`H = 3.693\text{ bits}`$, which is **92.3%** of $`\log_2 16`$:

<!-- oci:sort-rows col=5 -->

| # | Domain ID | English & Chinese scope | Subfields | Indexed tools | Representative flagships |
|---:|---|---|---:|---:|---|
| 1 | `astro-cosmo` | Astrophysics & Cosmology · 天体物理与宇宙学 | 5 | **19,296** | `astropy`, `yt`, `REBOUND`, `CLASS`, `CAMB`, `MESA`, `GADGET-4` |
| 2 | `general-education` | General Physics, Education & Curated Lists · 通用物理、教学与资源导航 | 5 | **17,166** | `VPython`, `PhET`, `ParaView`, `PyVista`, `Stellarium`, awesome lists |
| 3 | `quantum-information` | Quantum Information & Computing · 量子信息与量子计算 | 5 | **12,524** | `Qiskit`, `Cirq`, `PennyLane`, `QuTiP`, `Stim`, `CUDA-Q`, `scqubits` |
| 4 | `stat-nonlinear` | Statistical, Nonlinear & Mathematical Physics · 统计、非线性与数学物理 | 4 | **10,703** | `DynamicalSystems.jl`, `HOOMD-blue`, `ESPResSo`, `Cadabra`, `xAct`, `smol` |
| 5 | `fluids-cfd` | Fluid Dynamics, Turbulence & CFD · 流体力学、湍流与 CFD | 5 | **10,305** | `OpenFOAM`, `SU2`, `Dedalus`, `Nek5000`, `PyFR`, `AMReX`, `Basilisk` |
| 6 | `continuum-multiphysics` | Continuum Mechanics, FEM & Multiphysics · 连续介质、有限元与多物理场 | 5 | **9,140** | `FEniCSx`, `deal.II`, `MFEM`, `MOOSE`, `Firedrake`, `Gmsh`, `PETSc` |
| 7 | `geo-space` | Geophysics, Space & Atmospheric Physics · 地球、空间与大气物理 | 5 | **8,440** | `ObsPy`, `SPECFEM3D`, `SimPEG`, `MetPy`, `SunPy`, `WRF`, `Oceananigans.jl` |
| 8 | `hep-particle` | Particle & High-Energy Physics · 粒子物理与高能物理 | 7 | **6,990** | `ROOT`, `Geant4`, `uproot`, `awkward`, `MadGraph5_aMC@NLO`, `ACTS`, `pyhf` |
| 9 | `optics-amo` | Optics, Photonics & AMO Physics · 光学、光子学与原子分子物理 | 6 | **6,739** | `Meep`, `Tidy3D`, `gdsfactory`, `ARC`, `ARTIQ`, `HCIPy`, `RADIS` |
| 10 | `ai4physics` | AI4Physics & Scientific ML · 物理 AI 与科学机器学习 | 6 | **5,248** | `DeepXDE`, `neuraloperator`, `PhysicsNeMo`, `PhiFlow`, `PySR`, `The Well` |
| 11 | `condensed-matter` | Condensed Matter & Many-Body Physics · 凝聚态与量子多体 | 5 | **5,159** | `ITensor`, `TeNPy`, `TRIQS`, `NetKet`, `Kwant`, `Quantum ESPRESSO`, `MuMax3` |
| 12 | `gravitation-gw` | Gravitation, Relativity & Gravitational Waves · 引力、相对论与引力波 | 4 | **4,156** | `LALSuite`, `PyCBC`, `bilby`, `GWpy`, `Einstein Toolkit`, `SpECTRE` |
| 13 | `instrumentation-data` | Instrumentation, DAQ & Data Analysis · 实验仪器、数据采集与分析 | 6 | **3,467** | `QCoDeS`, `Bluesky`, `EPICS`, `Mantid`, `pyFAI`, `lmfit`, `Pint` |
| 14 | `nuclear-radiation` | Nuclear & Radiation Physics · 核物理与辐射输运 | 4 | **2,538** | `OpenMC`, `FLUKA`, `PHITS`, `EGSnrc`, `TOPAS`, `GATE`, `TALYS` |
| 15 | `plasma-fusion` | Plasma Physics & Fusion · 等离子体物理与聚变 | 4 | **2,244** | `PlasmaPy`, `WarpX`, `Smilei`, `PIConGPU`, `SIMSOPT`, `DESC`, `GENE` |
| 16 | `accelerator-beam` | Accelerator & Beam Physics · 加速器与束流物理 | 4 | **708** | `Xsuite`, `MAD-X`, `Bmad`, `OCELOT`, `ImpactX`, `elegant`, `SRW` |

<!-- /oci:sort-rows -->

---

## Mathematical & Algorithmic Foundations

> **Full methodology**: [**`docs/METHODOLOGY_AND_ARCHITECTURE.md`**](docs/METHODOLOGY_AND_ARCHITECTURE.md) ([简体中文版](docs/METHODOLOGY_AND_ARCHITECTURE.zh-CN.md)) derives every ranking equation, trap guard, deduplication rule and client retrieval bound. [`scripts/verify_methodology.py`](scripts/verify_methodology.py) backs it with **20 automated checks**.

<div align="center">
<img src="docs/assets/analytics-math-panels.svg" width="920" alt="GitHub star concentration (Gini 0.9317), source counts, impact and recency scores. The top 1% of GitHub repositories account for 62.0% of stars.">
</div>

### 1. Normalized quality score (`compute_quality_and_flags`)

Popularity signals differ across the 12 platforms. They are mapped onto one bounded score $`Q(r) \in [1.0, 100.0]`$ that combines:

- platform-calibrated impact $`I_p`$
- exponentially decaying maintenance recency $`R(\Delta t)`$
- engineering hygiene $`H_{\mathrm{hyg}} \in [0, 20]`$
- provenance $`P_{\mathrm{prov}} \in [0, 13]`$
- a fixed `-18` penalty for archived repositories

```math
Q(r) = \operatorname{clip}_{[1,100]}\!\Bigl(I_p(s, d) + 22\,e^{-\Delta t/365} + H_{\mathrm{hyg}}(r) + \min\!\bigl(13, \tfrac{1}{10}S_{\mathrm{rel}}\bigr) - 18\,\mathbf{1}_{\mathrm{arch}}\Bigr).
```

GitHub impact saturates at $`s^{\star} = 10^{45/13.5} - 1 \approx 2{,}153.43`$ stars, with $`I_{\mathrm{GH}}(s) = \min(45,\, 13.5\log_{10}(s+1))`$. Recency halves every $`t_{1/2} = 365\ln 2 \approx 253.00`$ days.

### 2. Star concentration (Gini $`G`$) and niche-gem detection

Across all $`N = 88{,}431`$ GitHub physics repositories, ordered by stars, the Gini coefficient shows extreme skew:

```math
G = \frac{\sum_{i=1}^{N}(2i - N - 1)\,s_{(i)}}{N\sum_{i=1}^{N} s_{(i)}} = 0.9317 \qquad (\text{top }1\% = 62.0\%\text{ of stars},\;\; s < 60\text{ accounts for }95.6\%).
```

Sorting by stars alone hides specialised lab codes. OpenPhysIndex surfaces **50,384 active niche gems** (`49.7%` of the catalog) with this rule:

```math
\mathrm{IsNicheGem}(r) \iff \neg\mathrm{archived} \;\land\; s < 60 \;\land\; (\Delta t \le 365 \lor \mathrm{has\_release}) \;\land\; S_{\mathrm{rel}} \ge 35.
```

### 3. Channel overlap (capture–recapture)

Every record packs a 29-bit source mask $`\sigma_i`$:

- **89,622 entries (`88.4%`)** are found by one channel alone ($`\operatorname{popcount}(\sigma_i)=1`$).
- **11,732 entries (`11.6%`)** are confirmed by 2 to 10 independent channels: `9,078` by 2 channels, `1,763` by 3 and `891` by 4 or more.

---

## Architecture & Weekly Automation

<div align="center">
<img src="docs/assets/architecture-pipeline.svg" width="920" alt="Weekly data flow from 12 platforms through deduplication, classification and validation to the catalog, metadata, Chinese descriptions and changelog.">
</div>

| Path | Role & contents |
|---|---|
| [`scripts/taxonomy.py`](scripts/taxonomy.py) | 16 domains, 80 subfields, 13 platforms, 29 sources, trap guards, trusted physics forges and quality scoring |
| [`scripts/crawl_github_phys.py`](scripts/crawl_github_phys.py) | GitHub crawler: topics with date sharding, README queries, orgs, awesome lists, JOSS, arXiv code links, crates/npm, plus links found by the external crawlers |
| [`scripts/crawl_science_ai.py`](scripts/crawl_science_ai.py) · [`crawl_forges_pkgs.py`](scripts/crawl_forges_pkgs.py) · [`crawl_ecosystems_ext.py`](scripts/crawl_ecosystems_ext.py) | ASCL, HepForge, HSF, Astropy, Qiskit, RSD, swMATH, Zenodo, Hugging Face, OpenAlex; GitLab and institutional forges, SourceForge; PyPI, conda, Spack, Debian Science, Julia and MATLAB |
| [`scripts/merge_all_platforms.py`](scripts/merge_all_platforms.py) · [`normalizers.py`](scripts/normalizers.py) | Cross-platform slug/DOI/homepage deduplication, SPDX/language/URL normalization and the 21-column JSON builder |
| [`scripts/verify_catalog.py`](scripts/verify_catalog.py) · [`verify_methodology.py`](scripts/verify_methodology.py) | Schema, hygiene and benchmark gate, plus 20 mathematical, conservation and empirical checks |
| [`scripts/gen_visuals.py`](scripts/gen_visuals.py) · [`render_docs.py`](scripts/render_docs.py) · [`check_math.mjs`](scripts/check_math.mjs) | Deterministic EN/ZH SVG figures (`docs/assets/`), README rendering from templates, MathJax and link linter |
| [`scripts/seed_status.py`](scripts/seed_status.py) · [`render_guides.py`](scripts/render_guides.py) | Tracks seeds that wait for a sync or were renamed upstream; checks and renders the task routes |
| [`data/`](data/) · [`public/data/`](public/data/) | 693 GitHub seeds, 118 non-GitHub seeds, 35 task routes (`guides.json`), 270 strict topics, `repos.json` (`24.64 MB`), `meta.json`, `desc_zh.json` (`821` curated ZH) |
| [`src/`](src/) | React 19 + TypeScript + Tailwind v4 web atlas (particle-zoo hero, insights view, Lorenz and license analytics, structured and ZH↔EN synonym search); WebGL2 glass controls from [Liquid Glass UI](https://github.com/bilalgursen/liquid-glass) (MIT, see [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)) |
| [`.github/workflows/`](.github/workflows/) | [`ci.yml`](.github/workflows/ci.yml) (Python, MathJax, SVG and Vite checks) and [`weekly-sync.yml`](.github/workflows/weekly-sync.yml) (Monday `03:00 UTC` sync and Pages deploy) |

---

## Quick Start & Programmatic Usage

### Run the web atlas locally

```bash
git clone https://github.com/FelixJiashengFu/open-phys-index.git
cd open-phys-index
npm ci
npm run dev      # local Vite dev server
npm run build    # production bundle -> dist/
```

### Full multi-platform crawl (needs `gh auth login` or `GITHUB_TOKEN`)

```bash
python3 -u scripts/crawl_science_ai.py --mode full        # ASCL, HepForge, swMATH, Zenodo, HF ...
python3 -u scripts/crawl_forges_pkgs.py --mode full       # GitLab, institutional forges, SourceForge
python3 -u scripts/crawl_ecosystems_ext.py --mode full    # PyPI, conda, Spack, Debian, Julia, MATLAB
python3 -u scripts/crawl_github_phys.py --mode full       # GitHub channels + external links
python3 -u scripts/merge_all_platforms.py --mode full --reclassify
python3 scripts/verify_catalog.py && python3 scripts/verify_methodology.py
python3 scripts/gen_visuals.py && python3 scripts/render_docs.py
```

Optional environment variables: `OPENALEX_API_KEY` turns on the journals connector; `ZENODO_TOKEN` raises the Zenodo page size; `CRAWLER_USER_AGENT` overrides the generic crawler user agent.

### Query `public/data/repos.json` in Python

```python
import json

meta = json.load(open("public/data/meta.json", encoding="utf-8"))
raw = json.load(open("public/data/repos.json", encoding="utf-8"))
fields = raw["fields"]  # 21 compact columns

gw_bit = 1 << next(i for i, d in enumerate(meta["domains"]) if d["id"] == "gravitation-gw")
gw_tools = sorted(
    (dict(zip(fields, row)) for row in raw["rows"] if row[10] & gw_bit),
    key=lambda r: -r["quality"],
)
print(f"{len(gw_tools)} gravitation / GW tools; top-1: {gw_tools[0]['fullName']} (Q={gw_tools[0]['quality']})")
```

---

## Verification, CI & License

```bash
# 1. Python taxonomy, trap-guard, connector, deduplication and seed tests
python3 -m unittest discover -s scripts/tests -v

# 2. Catalog integrity and cross-platform benchmark gate
python3 scripts/verify_catalog.py

# 3. 20 mathematical, conservation, Gini and seed-recall checks
python3 scripts/verify_methodology.py

# 3b. Every number in this README is rendered from docs/templates/*.tpl + public/data
python3 scripts/render_docs.py --check

# 3c. Task routes: every tool resolves, docs/GUIDES*.md are current
python3 scripts/render_guides.py --check

# 4. Deterministic SVG generation and MathJax/link validation
python3 scripts/gen_visuals.py
(cd scripts && npm ci) && node scripts/check_math.mjs README.md README.zh-CN.md docs/METHODOLOGY_AND_ARCHITECTURE.md docs/METHODOLOGY_AND_ARCHITECTURE.zh-CN.md

# 5. TypeScript build and client latency benchmark (< 60 ms per query)
npm run build && node scripts/verify_frontend.mjs
```

* **License**: [MIT License](LICENSE). Catalog entries link to upstream projects, which keep their own licenses.
* **Author**: **Fe** ([@FelixJiashengFu](https://github.com/FelixJiashengFu)) · sister project [OpenChemIndex](https://github.com/FelixJiashengFu/open-chem-index).
