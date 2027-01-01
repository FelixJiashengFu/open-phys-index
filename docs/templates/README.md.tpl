<div align="center">

<img src="docs/assets/logo.svg" width="96" alt="OpenPhysIndex logo">

<h1>OpenPhysIndex</h1>

<p><b>A weekly-updated, multi-platform atlas of open-source physics software: particle &amp; nuclear physics, astrophysics, gravitational waves, condensed matter, quantum computing, optics, plasma &amp; fusion, CFD, geophysics and AI4Physics</b><br>
{{total}} verified tools · {{platforms_n}} platforms · {{sources_n}} discovery channels · {{domains_n}} domains · {{subs_n}} subfields · bilingual ZH+EN search under 60 ms</p>

<p>
  <a href="https://felixjiashengfu.github.io/open-phys-index/"><img alt="Live Web Atlas" src="https://img.shields.io/badge/live%20atlas-{{total_url}}%20tools-7c3aed?style=flat-square"></a>
  <a href="#ecosystem-panorama-13-platforms"><img alt="platforms and channels" src="https://img.shields.io/badge/platforms-{{platforms_n}}%20%C2%B7%20{{sources_n}}%20channels-0f766e?style=flat-square"></a>
  <a href="#16-physics-domains"><img alt="domains and subfields" src="https://img.shields.io/badge/domains-{{domains_n}}%20%C2%B7%20{{subs_n}}%20subfields-ea580c?style=flat-square"></a>
  <a href="docs/METHODOLOGY_AND_ARCHITECTURE.md"><img alt="20 methodology checks" src="https://img.shields.io/badge/methodology-20%20checks-15803d?style=flat-square"></a>
  <a href=".github/workflows/ci.yml"><img alt="CI python math frontend" src="https://img.shields.io/badge/CI-python%20%2B%20math%20%2B%20vite-2563eb?style=flat-square"></a>
  <a href="LICENSE"><img alt="License MIT" src="https://img.shields.io/badge/license-MIT-4f46e5?style=flat-square"></a>
</p>

<p><b>English</b> · <a href="README.zh-CN.md">简体中文</a></p>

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

<p align="center"><a href="https://github.com/FelixJiashengFu/open-phys-index#start-of-content" title="Open the repository and select Star at the top right"><img src=".github/star.svg" width="192" height="36" alt="Star on GitHub · open-phys-index"></a></p>

<img src="docs/assets/hero-preview.svg" width="920" alt="Entry counts and shares for {{domains_n}} physics fields, with a heatmap of the number of entries shared by each pair.">

<sub>Panel A shows shares of all {{total}} entries. An entry can belong to several fields. Both axes in B use the field numbers from A. Slashes mark self-comparisons.</sub>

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
    <td align="center" width="25%"><h3>{{total}}</h3><sub>Verified physics tools<br>{{gh}} GitHub · {{non_gh}} beyond GitHub</sub></td>
    <td align="center" width="25%"><h3>{{platforms_n}} × {{sources_n}}</h3><sub>Populated platforms<br>× discovery channels</sub></td>
    <td align="center" width="25%"><h3>{{niche}}</h3><sub>Active niche gems (&lt;60★)<br>from a G = {{gini}} long tail</sub></td>
    <td align="center" width="25%"><h3>&lt; 60 ms</h3><sub>Search latency gate (CI)<br>{{repos_mb}} MB columnar index ({{compression}}×)</sub></td>
  </tr>
</table>

| What you want to do | Entry point | What it gives you |
|---|---|---|
| **Explore and filter all {{total}} tools** | [**Live Web Atlas**](https://felixjiashengfu.github.io/open-phys-index/) (`src/`) | Search with `lang:`, `license:`, `platform:`, `stars:>` and `-negation`; ZH↔EN synonyms such as 引力波 ↔ gravitational waves; {{domains_n}} domains; {{platforms_n}} platforms; Lorenz and reliability analytics; CSV/JSON export |
| **Start from a task** | [**Guides tab**](https://felixjiashengfu.github.io/open-phys-index/?tab=guides) · [`docs/GUIDES.md`](docs/GUIDES.md) | {{guides_n}} routes, such as fitting an exoplanet transit or decoding a surface code. Each lists a few tools in the order you use them |
| **Read the 8-chapter math & architecture notes** | [`docs/METHODOLOGY_AND_ARCHITECTURE.md`](docs/METHODOLOGY_AND_ARCHITECTURE.md) | Derivations from the {{sources_n}}-bit provenance mask and Gini $`G={{gini}}`$ to $`s^\star=2{,}153\star`$ saturation, with 20 checks |
| **Query the compact index from code** | [`public/data/repos.json`](public/data/repos.json) · [`meta.json`](public/data/meta.json) | {{fields_n}}-column dictionary/bitmask schema (`{{compression}}×` smaller than keyed JSON) plus {{desc_zh_n}} curated [`desc_zh.json`](public/data/desc_zh.json) summaries |
| **Suggest a missing physics tool or run a local sync** | [Submit issue](https://github.com/FelixJiashengFu/open-phys-index/issues/new?template=submit-repo.yml) · [`scripts/sync_refresh.py`](scripts/sync_refresh.py) | Submissions from any of the {{platforms_n}} forges or registries, plus a batched GraphQL refresh |

Three engineering guarantees:

1. **Physics homonyms are rejected.** Physics words collide with unrelated software: `electron` (desktop apps), `quarkus` (Java), `meson` (build system), `pulsar` (messaging), `quasar` (Vue), `telescope.nvim`, `particles.js`, KDE `plasma` and crypto `quantum` tokens. Even Pi-hole once got in as "a black hole for Internet advertisements". Every candidate passes [`score_physics_relevance`](scripts/taxonomy.py) with negative boundary guards. Trusted physics orgs and institutional forges take precedence. Unit tests and catalog gates check this.
2. **Each tool appears once.** When a PyPI, conda, Spack, Zenodo, ASCL or HepForge record shares a GitHub slug, DOI or specific homepage with another record, `merge_all_platforms.py` folds it into the canonical card. Provenance bits, normalized licenses, install commands and peer-review flags carry over. The result has **zero duplicate `full_name` keys** across all {{total}} entries.
3. **Counts add up and outputs are deterministic.** Platform, language and license partitions each sum to exactly $`{{total_tex}}`$. `scripts/gen_visuals.py` writes byte-identical SVG figures on every run.

---

## Ecosystem Panorama (13 Platforms)

<div align="center">
<img src="docs/assets/ecosystem-panorama.svg" width="920" alt="Platform counts on a logarithmic scale, with the ten most common language and license labels. {{non_gh_pct}}% of entries come from outside GitHub.">
</div>

<!-- oci:sort-rows col=4 -->

| # | Platform ID | Integrated sources & coverage | Tools | Share |
|---:|---|---|---:|---:|
| 0 | `github` | {{topics_n}} strict topics, {{readme_n}} README queries, {{orgs_n}} physics orgs, {{awesome_n}} awesome lists, JOSS, arXiv code links, crates.io, npm, {{seeds_gh_n}} curated seeds | **{{plat_github}}** | {{plat_github_pct}}% |
| 1 | `gitlab` | GitLab.com and institutional forges: `gitlab.cern.ch`, `git.ligo.org`, MPCDF, DESY, IN2P3, PSI, KIT, ESRF, DKRZ and NEMO, plus Bitbucket (`LALSuite`, `Gaudi`, `GADGET-4`, `Quantum ESPRESSO`) | **{{plat_gitlab}}** | {{plat_gitlab_pct}}% |
| 2 | `hepforge` | HepForge particle-physics hosting: event generators, loop libraries, BSM spectrum and dark-matter codes (`Herwig`, `WHIZARD`, `SARAH`, `EvtGen`, `GiBUU`) | **{{plat_hepforge}}** | {{plat_hepforge_pct}}% |
| 3 | `ascl` | Astrophysics Source Code Library, the curated registry of astronomy and astrophysics codes | **{{plat_ascl}}** | {{plat_ascl_pct}}% |
| 4 | `physics-dir` | Physics software directories: HEP Software Foundation, Astropy affiliated packages, the Qiskit ecosystem and the Research Software Directory | **{{plat_physics_dir}}** | {{plat_physics_dir_pct}}% |
| 5 | `swmath` | swMATH, the zbMATH Open software index for mathematical and computational physics | **{{plat_swmath}}** | {{plat_swmath_pct}}% |
| 6 | `conda-pypi` | PyPI, conda-forge, Spack, Debian Science/Astro blends and other registries via ecosyste.ms | **{{plat_conda_pypi}}** | {{plat_conda_pypi_pct}}% |
| 7 | `julia-matlab` | Julia General registry (`Oceananigans.jl`, `ITensors.jl`, `Trixi.jl`) and MATLAB File Exchange | **{{plat_julia_matlab}}** | {{plat_julia_matlab_pct}}% |
| 8 | `zenodo` | DOI-minted research software archives on Zenodo and Figshare | **{{plat_zenodo}}** | {{plat_zenodo_pct}}% |
| 9 | `huggingface` | Physics foundation models, simulation datasets (`The Well`, PDE benchmarks) and interactive Spaces | **{{plat_huggingface}}** | {{plat_huggingface_pct}}% |
| 10 | `journals` | Peer-reviewed software journals via OpenAlex (`Computer Physics Communications`, `SoftwareX`, `JOSS`, `SciPost Physics Codebases`). Optional: needs an `OPENALEX_API_KEY` | **{{plat_journals}}** | {{plat_journals_pct}}% |
| 11 | `sourceforge` | Classic open-source physics desktop and HPC tools (`Elk`, `XMDS2`, `Gerris`, `JaxoDraw`, `REDUCE`) | **{{plat_sourceforge}}** | {{plat_sourceforge_pct}}% |
| 12 | `academic-web` | Standalone lab and collaboration sites (`FLUKA`, `PHITS`, `SRIM`, `GENE`, `CASA`, `HEASoft`, `Einstein Toolkit`, `OOMMF`) | **{{plat_academic_web}}** | {{plat_academic_web_pct}}% |

<!-- /oci:sort-rows -->

---

## 16 Physics Domains

Every entry carries a {{domains_n}}-bit domain bitmask (`domMask`) and a list of indices into the {{subs_n}} subfields (`subIdxs`). Across the {{total}} entries there are **{{dom_assign}}** domain assignments in total, or **{{avg_doms}} domains per tool**. The Shannon entropy is $`H = {{entropy}}\text{ bits}`$, which is **{{entropy_pct}}%** of $`\log_2 {{domains_n}}`$:

<!-- oci:sort-rows col=5 -->

| # | Domain ID | English & Chinese scope | Subfields | Indexed tools | Representative flagships |
|---:|---|---|---:|---:|---|
| 1 | `hep-particle` | Particle & High-Energy Physics · 粒子物理与高能物理 | {{dom_hep_particle_subs}} | **{{dom_hep_particle}}** | `ROOT`, `Geant4`, `uproot`, `awkward`, `MadGraph5_aMC@NLO`, `ACTS`, `pyhf` |
| 2 | `nuclear-radiation` | Nuclear & Radiation Physics · 核物理与辐射输运 | {{dom_nuclear_radiation_subs}} | **{{dom_nuclear_radiation}}** | `OpenMC`, `FLUKA`, `PHITS`, `EGSnrc`, `TOPAS`, `GATE`, `TALYS` |
| 3 | `accelerator-beam` | Accelerator & Beam Physics · 加速器与束流物理 | {{dom_accelerator_beam_subs}} | **{{dom_accelerator_beam}}** | `Xsuite`, `MAD-X`, `Bmad`, `OCELOT`, `ImpactX`, `elegant`, `SRW` |
| 4 | `astro-cosmo` | Astrophysics & Cosmology · 天体物理与宇宙学 | {{dom_astro_cosmo_subs}} | **{{dom_astro_cosmo}}** | `astropy`, `yt`, `REBOUND`, `CLASS`, `CAMB`, `MESA`, `GADGET-4` |
| 5 | `gravitation-gw` | Gravitation, Relativity & Gravitational Waves · 引力、相对论与引力波 | {{dom_gravitation_gw_subs}} | **{{dom_gravitation_gw}}** | `LALSuite`, `PyCBC`, `bilby`, `GWpy`, `Einstein Toolkit`, `SpECTRE` |
| 6 | `condensed-matter` | Condensed Matter & Many-Body Physics · 凝聚态与量子多体 | {{dom_condensed_matter_subs}} | **{{dom_condensed_matter}}** | `ITensor`, `TeNPy`, `TRIQS`, `NetKet`, `Kwant`, `Quantum ESPRESSO`, `MuMax3` |
| 7 | `quantum-information` | Quantum Information & Computing · 量子信息与量子计算 | {{dom_quantum_information_subs}} | **{{dom_quantum_information}}** | `Qiskit`, `Cirq`, `PennyLane`, `QuTiP`, `Stim`, `CUDA-Q`, `scqubits` |
| 8 | `optics-amo` | Optics, Photonics & AMO Physics · 光学、光子学与原子分子物理 | {{dom_optics_amo_subs}} | **{{dom_optics_amo}}** | `Meep`, `Tidy3D`, `gdsfactory`, `ARC`, `ARTIQ`, `HCIPy`, `RADIS` |
| 9 | `plasma-fusion` | Plasma Physics & Fusion · 等离子体物理与聚变 | {{dom_plasma_fusion_subs}} | **{{dom_plasma_fusion}}** | `PlasmaPy`, `WarpX`, `Smilei`, `PIConGPU`, `SIMSOPT`, `DESC`, `GENE` |
| 10 | `fluids-cfd` | Fluid Dynamics, Turbulence & CFD · 流体力学、湍流与 CFD | {{dom_fluids_cfd_subs}} | **{{dom_fluids_cfd}}** | `OpenFOAM`, `SU2`, `Dedalus`, `Nek5000`, `PyFR`, `AMReX`, `Basilisk` |
| 11 | `continuum-multiphysics` | Continuum Mechanics, FEM & Multiphysics · 连续介质、有限元与多物理场 | {{dom_continuum_multiphysics_subs}} | **{{dom_continuum_multiphysics}}** | `FEniCSx`, `deal.II`, `MFEM`, `MOOSE`, `Firedrake`, `Gmsh`, `PETSc` |
| 12 | `geo-space` | Geophysics, Space & Atmospheric Physics · 地球、空间与大气物理 | {{dom_geo_space_subs}} | **{{dom_geo_space}}** | `ObsPy`, `SPECFEM3D`, `SimPEG`, `MetPy`, `SunPy`, `WRF`, `Oceananigans.jl` |
| 13 | `stat-nonlinear` | Statistical, Nonlinear & Mathematical Physics · 统计、非线性与数学物理 | {{dom_stat_nonlinear_subs}} | **{{dom_stat_nonlinear}}** | `DynamicalSystems.jl`, `HOOMD-blue`, `ESPResSo`, `Cadabra`, `xAct`, `smol` |
| 14 | `ai4physics` | AI4Physics & Scientific ML · 物理 AI 与科学机器学习 | {{dom_ai4physics_subs}} | **{{dom_ai4physics}}** | `DeepXDE`, `neuraloperator`, `PhysicsNeMo`, `PhiFlow`, `PySR`, `The Well` |
| 15 | `instrumentation-data` | Instrumentation, DAQ & Data Analysis · 实验仪器、数据采集与分析 | {{dom_instrumentation_data_subs}} | **{{dom_instrumentation_data}}** | `QCoDeS`, `Bluesky`, `EPICS`, `Mantid`, `pyFAI`, `lmfit`, `Pint` |
| 16 | `general-education` | General Physics, Education & Curated Lists · 通用物理、教学与资源导航 | {{dom_general_education_subs}} | **{{dom_general_education}}** | `VPython`, `PhET`, `ParaView`, `PyVista`, `Stellarium`, awesome lists |

<!-- /oci:sort-rows -->

---

## Mathematical & Algorithmic Foundations

> **Full methodology**: [**`docs/METHODOLOGY_AND_ARCHITECTURE.md`**](docs/METHODOLOGY_AND_ARCHITECTURE.md) ([简体中文版](docs/METHODOLOGY_AND_ARCHITECTURE.zh-CN.md)) derives every ranking equation, trap guard, deduplication rule and client retrieval bound. [`scripts/verify_methodology.py`](scripts/verify_methodology.py) backs it with **20 automated checks**.

<div align="center">
<img src="docs/assets/analytics-math-panels.svg" width="920" alt="GitHub star concentration (Gini {{gini}}), source counts, impact and recency scores. The top 1% of GitHub repositories account for {{top1_pct}}% of stars.">
</div>

### 1. Normalized quality score (`compute_quality_and_flags`)

Popularity signals differ across the {{platforms_n}} platforms. They are mapped onto one bounded score $`Q(r) \in [1.0, 100.0]`$ that combines:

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

Across all $`N = {{gh_tex}}`$ GitHub physics repositories, ordered by stars, the Gini coefficient shows extreme skew:

```math
G = \frac{\sum_{i=1}^{N}(2i - N - 1)\,s_{(i)}}{N\sum_{i=1}^{N} s_{(i)}} = {{gini}} \qquad (\text{top }1\% = {{top1_pct}}\%\text{ of stars},\;\; s < 60\text{ accounts for }{{lt60_pct}}\%).
```

Sorting by stars alone hides specialised lab codes. OpenPhysIndex surfaces **{{niche}} active niche gems** (`{{niche_pct}}%` of the catalog) with this rule:

```math
\mathrm{IsNicheGem}(r) \iff \neg\mathrm{archived} \;\land\; s < 60 \;\land\; (\Delta t \le 365 \lor \mathrm{has\_release}) \;\land\; S_{\mathrm{rel}} \ge 35.
```

### 3. Channel overlap (capture–recapture)

Every record packs a {{sources_n}}-bit source mask $`\sigma_i`$:

- **{{ch1}} entries (`{{ch1_pct}}%`)** are found by one channel alone ($`\operatorname{popcount}(\sigma_i)=1`$).
- **{{ch_multi}} entries (`{{ch_multi_pct}}%`)** are confirmed by 2 to {{ch_max}} independent channels: `{{ch2}}` by 2 channels, `{{ch3}}` by 3 and `{{ch4p}}` by 4 or more.

---

## Architecture & Weekly Automation

<div align="center">
<img src="docs/assets/architecture-pipeline.svg" width="920" alt="Weekly data flow from {{platforms_n}} platforms through deduplication, classification and validation to the catalog, metadata, Chinese descriptions and changelog.">
</div>

| Path | Role & contents |
|---|---|
| [`scripts/taxonomy.py`](scripts/taxonomy.py) | {{domains_n}} domains, {{subs_n}} subfields, 13 platforms, {{sources_n}} sources, trap guards, trusted physics forges and quality scoring |
| [`scripts/crawl_github_phys.py`](scripts/crawl_github_phys.py) | GitHub crawler: topics with date sharding, README queries, orgs, awesome lists, JOSS, arXiv code links, crates/npm, plus links found by the external crawlers |
| [`scripts/crawl_science_ai.py`](scripts/crawl_science_ai.py) · [`crawl_forges_pkgs.py`](scripts/crawl_forges_pkgs.py) · [`crawl_ecosystems_ext.py`](scripts/crawl_ecosystems_ext.py) | ASCL, HepForge, HSF, Astropy, Qiskit, RSD, swMATH, Zenodo, Hugging Face, OpenAlex; GitLab and institutional forges, SourceForge; PyPI, conda, Spack, Debian Science, Julia and MATLAB |
| [`scripts/merge_all_platforms.py`](scripts/merge_all_platforms.py) · [`normalizers.py`](scripts/normalizers.py) | Cross-platform slug/DOI/homepage deduplication, SPDX/language/URL normalization and the {{fields_n}}-column JSON builder |
| [`scripts/verify_catalog.py`](scripts/verify_catalog.py) · [`verify_methodology.py`](scripts/verify_methodology.py) | Schema, hygiene and benchmark gate, plus 20 mathematical, conservation and empirical checks |
| [`scripts/gen_visuals.py`](scripts/gen_visuals.py) · [`render_docs.py`](scripts/render_docs.py) · [`check_math.mjs`](scripts/check_math.mjs) | Deterministic EN/ZH SVG figures (`docs/assets/`), README rendering from templates, MathJax and link linter |
| [`scripts/seed_status.py`](scripts/seed_status.py) · [`render_guides.py`](scripts/render_guides.py) | Tracks seeds that wait for a sync or were renamed upstream; checks and renders the task routes |
| [`data/`](data/) · [`public/data/`](public/data/) | {{seeds_gh_n}} GitHub seeds, {{seeds_ngh_n}} non-GitHub seeds, {{guides_n}} task routes (`guides.json`), {{topics_n}} strict topics, `repos.json` (`{{repos_mb}} MB`), `meta.json`, `desc_zh.json` (`{{desc_zh_n}}` curated ZH) |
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
fields = raw["fields"]  # {{fields_n}} compact columns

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
