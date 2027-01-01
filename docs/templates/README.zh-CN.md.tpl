<div align="center">

<img src="docs/assets/logo.svg" width="96" alt="OpenPhysIndex logo">

<h1>OpenPhysIndex · 全球多平台开源物理软件图谱</h1>

<p><b>每周自动更新的开源物理软件全景图谱：粒子与核物理、天体物理、引力波、凝聚态、量子计算、光学、等离子体与聚变、计算流体、地球物理与 AI4Physics</b><br>
{{total}} 个已核验工具 · {{platforms_n}} 大平台 · {{sources_n}} 条发现通道 · {{domains_n}} 大物理学科 · {{subs_n}} 个子方向 · 中英双语检索（单次查询 &lt; 60 ms）</p>

<p>
  <a href="https://felixjiashengfu.github.io/open-phys-index/"><img alt="在线图谱 {{total}} 工具" src="https://img.shields.io/badge/%E5%9C%A8%E7%BA%BF%E5%9B%BE%E8%B0%B1-{{total_url}}%20%E5%B7%A5%E5%85%B7-7c3aed?style=flat-square"></a>
  <a href="#生态全景13-大代码与科研平台"><img alt="平台与通道" src="https://img.shields.io/badge/%E8%A6%86%E7%9B%96%E5%B9%B3%E5%8F%B0-{{platforms_n}}%20%C2%B7%20{{sources_n}}%20%E9%80%9A%E9%81%93-0f766e?style=flat-square"></a>
  <a href="#16-大物理学科"><img alt="学科与子方向" src="https://img.shields.io/badge/%E7%89%A9%E7%90%86%E5%AD%A6%E7%A7%91-{{domains_n}}%20%C2%B7%20{{subs_n}}%20%E5%AD%90%E6%96%B9%E5%90%91-ea580c?style=flat-square"></a>
  <a href="docs/METHODOLOGY_AND_ARCHITECTURE.zh-CN.md"><img alt="20 项数理核验" src="https://img.shields.io/badge/%E6%95%B0%E7%90%86%E6%A0%B8%E9%AA%8C-20%20%E9%A1%B9-15803d?style=flat-square"></a>
  <a href=".github/workflows/ci.yml"><img alt="CI 自动化验证" src="https://img.shields.io/badge/CI-Python%20%2B%20MathJax%20%2B%20Vite-2563eb?style=flat-square"></a>
  <a href="LICENSE"><img alt="MIT 开源协议" src="https://img.shields.io/badge/%E5%8D%8F%E8%AE%AE-MIT-4f46e5?style=flat-square"></a>
</p>

<p><a href="README.md">English</a> · <b>简体中文</b></p>

<p>
  <a href="https://felixjiashengfu.github.io/open-phys-index/"><strong>▶ 在线网页图谱</strong></a> ·
  <a href="#项目简介">项目简介</a> ·
  <a href="#生态全景13-大代码与科研平台">生态全景</a> ·
  <a href="#16-大物理学科">学科分类</a> ·
  <a href="#数理模型与核心算法">数理与方法论</a> ·
  <a href="#系统架构与每周自动同步">架构与流水线</a> ·
  <a href="#快速开始与编程调用">快速开始</a> ·
  <a href="#自动化校验ci-与开源协议">校验与协议</a>
</p>

<p align="center"><a href="https://github.com/FelixJiashengFu/open-phys-index#start-of-content" title="打开仓库后，点击右上角的 Star"><img src=".github/star-zh.svg" width="182" height="36" alt="在 GitHub 点星 · open-phys-index"></a></p>

<img src="docs/assets/hero-preview.zh.svg" width="920" alt="各学科的收录量和学科交集。条形图列出 {{domains_n}} 个学科的数量与占比，热图显示每对学科共有的条目数。">

<sub>图 A 的占比以全库 {{total}} 条记录为分母，同一条记录可归入多个学科。图 B 的行列沿用图 A 的学科编号，斜线表示同一学科。</sub>

</div>

---

## 项目简介

大量核心物理软件并不挂在 GitHub 的 `physics` 话题下，有些甚至根本不在 GitHub 上：

- **研究机构自建代码平台**：引力波管线（`LALSuite`、`GstLAL`）在 `git.ligo.org`，LHC 框架（`Gaudi`、`Garfield++`、`HepMC3`）在 `gitlab.cern.ch`，宇宙学代码（`GADGET-4`、`AREPO`）在 MPCDF。
- **HepForge**：事例产生器与超出标准模型的质谱计算工具（`Herwig`、`WHIZARD`、`SARAH`、`EvtGen`）。
- **ASCL 与 swMATH**：数千个天体物理代码登记在天体物理源代码库 (ASCL)，数学物理软件则收录于 swMATH。
- **课题组网站**：`FLUKA`、`PHITS`、`GENE`、`CASA`、`Einstein Toolkit` 等旗舰程序从各自官网发布。
- **软件包仓库**：PyPI、conda-forge、Spack、Debian Science 与 Julia General 注册表各占相当比例。
- **数据与模型平台**：论文配套代码以 Zenodo DOI 存档，物理基础模型与数据集发布在 Hugging Face。

那些低星标的专业 GitHub 仓库，按星标排序的清单也看不到。

**`OpenPhysIndex`** 把以上来源汇成一个去重、每周同步的图谱，提供中英双语简介、结构化检索运算符、约 150 组中英物理同义词与位掩码过滤，以及有公开文档的排序公式。

<table>
  <tr>
    <td align="center" width="25%"><h3>{{total}}</h3><sub>已核验物理工具<br>{{gh}} 个 GitHub · {{non_gh}} 个 GitHub 之外</sub></td>
    <td align="center" width="25%"><h3>{{platforms_n}} × {{sources_n}}</h3><sub>有收录的平台<br>× 发现通道</sub></td>
    <td align="center" width="25%"><h3>{{niche}}</h3><sub>活跃小众宝藏（&lt;60★）<br>来自 G = {{gini}} 的长尾</sub></td>
    <td align="center" width="25%"><h3>&lt; 60 ms</h3><sub>CI 检索延迟门槛<br>{{repos_mb}} MB 列式索引（{{compression}}×）</sub></td>
  </tr>
</table>

| 你想做什么 | 入口 | 能得到什么 |
|---|---|---|
| **交互式浏览并筛选全部 {{total}} 个工具** | [**在线网页图谱**](https://felixjiashengfu.github.io/open-phys-index/)（`src/`） | 支持 `lang:`、`license:`、`platform:`、`stars:>`、`-排除词`；中英同义词（如 引力波 ↔ gravitational waves）；{{domains_n}} 大学科、{{platforms_n}} 个平台；洛伦兹曲线与可靠性分析；CSV/JSON 导出 |
| **从研究任务出发** | [**任务路线**](https://felixjiashengfu.github.io/open-phys-index/?tab=guides) · [`docs/GUIDES.zh-CN.md`](docs/GUIDES.zh-CN.md) | {{guides_n}} 条路线，例如拟合系外行星凌星、给表面码译码；每条按使用顺序列出几个工具 |
| **阅读 8 章数理与架构说明** | [`docs/METHODOLOGY_AND_ARCHITECTURE.zh-CN.md`](docs/METHODOLOGY_AND_ARCHITECTURE.zh-CN.md) | 从 {{sources_n}} 位来源掩码、基尼系数 $`G={{gini}}`$ 到 $`s^\star=2{,}153\star`$ 饱和点的推导，附 20 项核验 |
| **在代码中查询紧凑索引** | [`public/data/repos.json`](public/data/repos.json) · [`meta.json`](public/data/meta.json) | {{fields_n}} 列字典/位掩码结构（比键值 JSON 小 `{{compression}}×`），外加 {{desc_zh_n}} 条人工撰写的 [`desc_zh.json`](public/data/desc_zh.json) 中文简介 |
| **推荐遗漏的物理工具或本地同步** | [提交 Issue](https://github.com/FelixJiashengFu/open-phys-index/issues/new?template=submit-repo.yml) · [`scripts/sync_refresh.py`](scripts/sync_refresh.py) | 接受来自 {{platforms_n}} 个代码平台或注册表的推荐，并支持批量 GraphQL 刷新 |

三项工程保证：

1. **拒绝物理同名词误收**：物理词汇常与无关软件撞名，如 `electron`（桌面应用框架）、`quarkus`（Java）、`meson`（构建系统）、`pulsar`（消息队列）、`quasar`（Vue）、`telescope.nvim`、`particles.js`、KDE `plasma` 以及加密货币里的 `quantum`。就连 Pi-hole 也曾凭一句“互联网广告的黑洞”混进黑洞物理。每个候选都要经过 [`score_physics_relevance`](scripts/taxonomy.py) 的负边界守卫；可信物理组织与研究机构代码平台优先。单元测试与目录门禁会检查这一点。
2. **每个工具只出现一次**：当 PyPI、conda、Spack、Zenodo、ASCL 或 HepForge 记录与其他记录共享 GitHub 仓库名、DOI 或专属主页时，`merge_all_platforms.py` 把它并入同一张卡片，来源位、规范化许可证、安装命令与同行评审标记一并保留。全部 {{total}} 条记录中 **`full_name` 重复数为零**。
3. **数量守恒、输出确定**：平台、语言、许可证三种划分各自精确加总为 $`{{total_tex}}`$；`scripts/gen_visuals.py` 每次运行都生成逐字节相同的 SVG 图。

---

## 生态全景（13 大代码与科研平台）

<div align="center">
<img src="docs/assets/ecosystem-panorama.zh.svg" width="920" alt="各平台收录量（对数刻度），以及最常见的十种语言和许可证标注。{{non_gh_pct}}% 的条目来自 GitHub 之外。">
</div>

<!-- oci:sort-rows col=4 -->

| # | 平台 ID | 集成来源与覆盖范围 | 工具数 | 占比 |
|---:|---|---|---:|---:|
| 0 | `github` | {{topics_n}} 个严格话题、{{readme_n}} 条 README 查询、{{orgs_n}} 个物理组织、{{awesome_n}} 个 awesome 清单、JOSS、arXiv 代码链接、crates.io、npm、{{seeds_gh_n}} 个人工种子 | **{{plat_github}}** | {{plat_github_pct}}% |
| 1 | `gitlab` | GitLab.com 与研究机构代码平台：`gitlab.cern.ch`、`git.ligo.org`、MPCDF、DESY、IN2P3、PSI、KIT、ESRF、DKRZ、NEMO，以及 Bitbucket（`LALSuite`、`Gaudi`、`GADGET-4`、`Quantum ESPRESSO`） | **{{plat_gitlab}}** | {{plat_gitlab_pct}}% |
| 2 | `hepforge` | HepForge 粒子物理托管平台：事例产生器、圈积分库、新物理质谱与暗物质代码（`Herwig`、`WHIZARD`、`SARAH`、`EvtGen`、`GiBUU`） | **{{plat_hepforge}}** | {{plat_hepforge_pct}}% |
| 3 | `ascl` | 天体物理源代码库 (ASCL)：天文与天体物理代码的权威登记库 | **{{plat_ascl}}** | {{plat_ascl_pct}}% |
| 4 | `physics-dir` | 物理软件目录：HEP 软件基金会 (HSF)、Astropy 附属包、Qiskit 生态与 Research Software Directory | **{{plat_physics_dir}}** | {{plat_physics_dir_pct}}% |
| 5 | `swmath` | swMATH（zbMATH Open 软件索引）：数学物理与计算物理软件 | **{{plat_swmath}}** | {{plat_swmath_pct}}% |
| 6 | `conda-pypi` | 经 ecosyste.ms 汇总的 PyPI、conda-forge、Spack、Debian Science/Astro 等软件包仓库 | **{{plat_conda_pypi}}** | {{plat_conda_pypi_pct}}% |
| 7 | `julia-matlab` | Julia General 注册表（`Oceananigans.jl`、`ITensors.jl`、`Trixi.jl`）与 MATLAB File Exchange | **{{plat_julia_matlab}}** | {{plat_julia_matlab_pct}}% |
| 8 | `zenodo` | Zenodo 与 Figshare 上带 DOI 的科研软件存档 | **{{plat_zenodo}}** | {{plat_zenodo_pct}}% |
| 9 | `huggingface` | 物理基础模型、模拟数据集（`The Well`、PDE 基准）与交互 Spaces | **{{plat_huggingface}}** | {{plat_huggingface_pct}}% |
| 10 | `journals` | 经 OpenAlex 收录的同行评审软件期刊（`Computer Physics Communications`、`SoftwareX`、`JOSS`、`SciPost Physics Codebases`）。可选：需设置 `OPENALEX_API_KEY` | **{{plat_journals}}** | {{plat_journals_pct}}% |
| 11 | `sourceforge` | 经典开源物理桌面与高性能计算工具（`Elk`、`XMDS2`、`Gerris`、`JaxoDraw`、`REDUCE`） | **{{plat_sourceforge}}** | {{plat_sourceforge_pct}}% |
| 12 | `academic-web` | 课题组与合作组独立网站（`FLUKA`、`PHITS`、`SRIM`、`GENE`、`CASA`、`HEASoft`、`Einstein Toolkit`、`OOMMF`） | **{{plat_academic_web}}** | {{plat_academic_web_pct}}% |

<!-- /oci:sort-rows -->

---

## 16 大物理学科

每条记录带有 {{domains_n}} 位学科位掩码（`domMask`）以及指向 {{subs_n}} 个子方向的索引列表（`subIdxs`）。全库 {{total}} 条记录共有 **{{dom_assign}}** 次学科归属，平均每个工具 **{{avg_doms}}** 个学科；香农熵 $`H = {{entropy}}\text{ bits}`$，达到 $`\log_2 {{domains_n}}`$ 的 **{{entropy_pct}}%**：

<!-- oci:sort-rows col=5 -->

| # | 学科 ID | 中英文范围 | 子方向 | 收录工具 | 代表性旗舰项目 |
|---:|---|---|---:|---:|---|
| 1 | `hep-particle` | 粒子物理与高能物理 · Particle & High-Energy Physics | {{dom_hep_particle_subs}} | **{{dom_hep_particle}}** | `ROOT`、`Geant4`、`uproot`、`awkward`、`MadGraph5_aMC@NLO`、`ACTS`、`pyhf` |
| 2 | `nuclear-radiation` | 核物理与辐射输运 · Nuclear & Radiation Physics | {{dom_nuclear_radiation_subs}} | **{{dom_nuclear_radiation}}** | `OpenMC`、`FLUKA`、`PHITS`、`EGSnrc`、`TOPAS`、`GATE`、`TALYS` |
| 3 | `accelerator-beam` | 加速器与束流物理 · Accelerator & Beam Physics | {{dom_accelerator_beam_subs}} | **{{dom_accelerator_beam}}** | `Xsuite`、`MAD-X`、`Bmad`、`OCELOT`、`ImpactX`、`elegant`、`SRW` |
| 4 | `astro-cosmo` | 天体物理与宇宙学 · Astrophysics & Cosmology | {{dom_astro_cosmo_subs}} | **{{dom_astro_cosmo}}** | `astropy`、`yt`、`REBOUND`、`CLASS`、`CAMB`、`MESA`、`GADGET-4` |
| 5 | `gravitation-gw` | 引力、相对论与引力波 · Gravitation, Relativity & GW | {{dom_gravitation_gw_subs}} | **{{dom_gravitation_gw}}** | `LALSuite`、`PyCBC`、`bilby`、`GWpy`、`Einstein Toolkit`、`SpECTRE` |
| 6 | `condensed-matter` | 凝聚态与量子多体 · Condensed Matter & Many-Body | {{dom_condensed_matter_subs}} | **{{dom_condensed_matter}}** | `ITensor`、`TeNPy`、`TRIQS`、`NetKet`、`Kwant`、`Quantum ESPRESSO`、`MuMax3` |
| 7 | `quantum-information` | 量子信息与量子计算 · Quantum Information & Computing | {{dom_quantum_information_subs}} | **{{dom_quantum_information}}** | `Qiskit`、`Cirq`、`PennyLane`、`QuTiP`、`Stim`、`CUDA-Q`、`scqubits` |
| 8 | `optics-amo` | 光学、光子学与原子分子物理 · Optics, Photonics & AMO | {{dom_optics_amo_subs}} | **{{dom_optics_amo}}** | `Meep`、`Tidy3D`、`gdsfactory`、`ARC`、`ARTIQ`、`HCIPy`、`RADIS` |
| 9 | `plasma-fusion` | 等离子体物理与聚变 · Plasma Physics & Fusion | {{dom_plasma_fusion_subs}} | **{{dom_plasma_fusion}}** | `PlasmaPy`、`WarpX`、`Smilei`、`PIConGPU`、`SIMSOPT`、`DESC`、`GENE` |
| 10 | `fluids-cfd` | 流体力学、湍流与 CFD · Fluid Dynamics & CFD | {{dom_fluids_cfd_subs}} | **{{dom_fluids_cfd}}** | `OpenFOAM`、`SU2`、`Dedalus`、`Nek5000`、`PyFR`、`AMReX`、`Basilisk` |
| 11 | `continuum-multiphysics` | 连续介质、有限元与多物理场 · Continuum, FEM & Multiphysics | {{dom_continuum_multiphysics_subs}} | **{{dom_continuum_multiphysics}}** | `FEniCSx`、`deal.II`、`MFEM`、`MOOSE`、`Firedrake`、`Gmsh`、`PETSc` |
| 12 | `geo-space` | 地球、空间与大气物理 · Geophysics, Space & Atmosphere | {{dom_geo_space_subs}} | **{{dom_geo_space}}** | `ObsPy`、`SPECFEM3D`、`SimPEG`、`MetPy`、`SunPy`、`WRF`、`Oceananigans.jl` |
| 13 | `stat-nonlinear` | 统计、非线性与数学物理 · Statistical, Nonlinear & Math Physics | {{dom_stat_nonlinear_subs}} | **{{dom_stat_nonlinear}}** | `DynamicalSystems.jl`、`HOOMD-blue`、`ESPResSo`、`Cadabra`、`xAct`、`smol` |
| 14 | `ai4physics` | 物理 AI 与科学机器学习 · AI4Physics & Scientific ML | {{dom_ai4physics_subs}} | **{{dom_ai4physics}}** | `DeepXDE`、`neuraloperator`、`PhysicsNeMo`、`PhiFlow`、`PySR`、`The Well` |
| 15 | `instrumentation-data` | 实验仪器、数据采集与分析 · Instrumentation, DAQ & Data | {{dom_instrumentation_data_subs}} | **{{dom_instrumentation_data}}** | `QCoDeS`、`Bluesky`、`EPICS`、`Mantid`、`pyFAI`、`lmfit`、`Pint` |
| 16 | `general-education` | 通用物理、教学与资源导航 · General Physics & Education | {{dom_general_education_subs}} | **{{dom_general_education}}** | `VPython`、`PhET`、`ParaView`、`PyVista`、`Stellarium`、awesome 清单 |

<!-- /oci:sort-rows -->

---

## 数理模型与核心算法

> **完整方法论**：[**`docs/METHODOLOGY_AND_ARCHITECTURE.zh-CN.md`**](docs/METHODOLOGY_AND_ARCHITECTURE.zh-CN.md)（[English](docs/METHODOLOGY_AND_ARCHITECTURE.md)）推导了全部排序公式、同名陷阱守卫、去重规则与前端检索复杂度上界，并由 [`scripts/verify_methodology.py`](scripts/verify_methodology.py) 的 **20 项自动核验**支撑。

<div align="center">
<img src="docs/assets/analytics-math-panels.zh.svg" width="920" alt="GitHub 星标集中度（基尼系数 {{gini}}）、来源数量、影响力与活跃度得分。前 1% 的 GitHub 仓库占全部星标的 {{top1_pct}}%。">
</div>

### 1. 归一化综合质量评分（`compute_quality_and_flags`）

{{platforms_n}} 个平台的热度信号各不相同，统一映射到有界评分 $`Q(r) \in [1.0, 100.0]`$，由以下几项组成：

- 按平台校准的影响力 $`I_p`$
- 随时间指数衰减的维护活跃度 $`R(\Delta t)`$
- 工程规范度 $`H_{\mathrm{hyg}} \in [0, 20]`$
- 来源可信度 $`P_{\mathrm{prov}} \in [0, 13]`$
- 已归档仓库固定扣 `18` 分

```math
Q(r) = \operatorname{clip}_{[1,100]}\!\Bigl(I_p(s, d) + 22\,e^{-\Delta t/365} + H_{\mathrm{hyg}}(r) + \min\!\bigl(13, \tfrac{1}{10}S_{\mathrm{rel}}\bigr) - 18\,\mathbf{1}_{\mathrm{arch}}\Bigr).
```

GitHub 影响力在 $`s^{\star} = 10^{45/13.5} - 1 \approx 2{,}153.43`$ 星处饱和，$`I_{\mathrm{GH}}(s) = \min(45,\, 13.5\log_{10}(s+1))`$；活跃度每 $`t_{1/2} = 365\ln 2 \approx 253.00`$ 天减半。

### 2. 星标集中度（基尼系数 $`G`$）与小众宝藏识别

把全部 $`N = {{gh_tex}}`$ 个 GitHub 物理仓库按星标排序，基尼系数显示出极强的偏斜：

```math
G = \frac{\sum_{i=1}^{N}(2i - N - 1)\,s_{(i)}}{N\sum_{i=1}^{N} s_{(i)}} = {{gini}} \qquad (\text{top }1\% = {{top1_pct}}\%\text{ of stars},\;\; s < 60\text{ accounts for }{{lt60_pct}}\%).
```

只按星标排序会埋没专业课题组代码。OpenPhysIndex 用下面的规则找出 **{{niche}} 个活跃小众宝藏**（占全库 `{{niche_pct}}%`）：

```math
\mathrm{IsNicheGem}(r) \iff \neg\mathrm{archived} \;\land\; s < 60 \;\land\; (\Delta t \le 365 \lor \mathrm{has\_release}) \;\land\; S_{\mathrm{rel}} \ge 35.
```

### 3. 通道重叠（捕获-再捕获）

每条记录带有 {{sources_n}} 位来源掩码 $`\sigma_i`$：

- **{{ch1}} 条（`{{ch1_pct}}%`）** 只被一个通道发现（$`\operatorname{popcount}(\sigma_i)=1`$）。
- **{{ch_multi}} 条（`{{ch_multi_pct}}%`）** 被 2 至 {{ch_max}} 个独立通道交叉确认：2 个通道 `{{ch2}}` 条、3 个通道 `{{ch3}}` 条、4 个及以上 `{{ch4p}}` 条。

---

## 系统架构与每周自动同步

<div align="center">
<img src="docs/assets/architecture-pipeline.zh.svg" width="920" alt="每周数据流：{{platforms_n}} 个平台的数据经去重、分类与校验，生成目录、元数据、中文简介与更新日志。">
</div>

| 路径 | 作用与内容 |
|---|---|
| [`scripts/taxonomy.py`](scripts/taxonomy.py) | {{domains_n}} 大学科、{{subs_n}} 个子方向、13 个平台、{{sources_n}} 条来源、同名陷阱守卫、可信物理代码平台与质量评分 |
| [`scripts/crawl_github_phys.py`](scripts/crawl_github_phys.py) | GitHub 爬虫：按创建日期分片的话题检索、README 查询、组织、awesome 清单、JOSS、arXiv 代码链接、crates/npm，以及外部爬虫发现的链接 |
| [`scripts/crawl_science_ai.py`](scripts/crawl_science_ai.py) · [`crawl_forges_pkgs.py`](scripts/crawl_forges_pkgs.py) · [`crawl_ecosystems_ext.py`](scripts/crawl_ecosystems_ext.py) | ASCL、HepForge、HSF、Astropy、Qiskit、RSD、swMATH、Zenodo、Hugging Face、OpenAlex；GitLab 与研究机构代码平台、SourceForge；PyPI、conda、Spack、Debian Science、Julia 与 MATLAB |
| [`scripts/merge_all_platforms.py`](scripts/merge_all_platforms.py) · [`normalizers.py`](scripts/normalizers.py) | 跨平台仓库名/DOI/主页去重，SPDX/语言/URL 规范化，生成 {{fields_n}} 列 JSON |
| [`scripts/verify_catalog.py`](scripts/verify_catalog.py) · [`verify_methodology.py`](scripts/verify_methodology.py) | 结构、规范度与基准门禁，以及 20 项数学、守恒与实证核验 |
| [`scripts/gen_visuals.py`](scripts/gen_visuals.py) · [`render_docs.py`](scripts/render_docs.py) · [`check_math.mjs`](scripts/check_math.mjs) | 确定性中英文 SVG 图（`docs/assets/`）、从模板渲染 README、MathJax 与链接检查 |
| [`scripts/seed_status.py`](scripts/seed_status.py) · [`render_guides.py`](scripts/render_guides.py) | 跟踪等待同步或已在上游改名的种子；校验并渲染任务路线 |
| [`data/`](data/) · [`public/data/`](public/data/) | {{seeds_gh_n}} 个 GitHub 种子、{{seeds_ngh_n}} 个非 GitHub 种子、{{guides_n}} 条任务路线（`guides.json`）、{{topics_n}} 个严格话题、`repos.json`（`{{repos_mb}} MB`）、`meta.json`、`desc_zh.json`（`{{desc_zh_n}}` 条人工中文简介） |
| [`src/`](src/) | React 19 + TypeScript + Tailwind v4 网页图谱（粒子动物园首屏、洞察视图、洛伦兹曲线与许可证分析、结构化与中英同义词检索）；WebGL2 玻璃控件来自 [Liquid Glass UI](https://github.com/bilalgursen/liquid-glass)（MIT，见 [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)） |
| [`.github/workflows/`](.github/workflows/) | [`ci.yml`](.github/workflows/ci.yml)（Python、MathJax、SVG 与 Vite 校验）和 [`weekly-sync.yml`](.github/workflows/weekly-sync.yml)（每周一 `03:00 UTC` 同步并部署 Pages） |

---

## 快速开始与编程调用

### 本地运行网页图谱

```bash
git clone https://github.com/FelixJiashengFu/open-phys-index.git
cd open-phys-index
npm ci
npm run dev      # 本地 Vite 开发服务器
npm run build    # 生产构建 -> dist/
```

### 完整多平台爬取（需 `gh auth login` 或 `GITHUB_TOKEN`）

```bash
python3 -u scripts/crawl_science_ai.py --mode full        # ASCL、HepForge、swMATH、Zenodo、HF ...
python3 -u scripts/crawl_forges_pkgs.py --mode full       # GitLab、研究机构代码平台、SourceForge
python3 -u scripts/crawl_ecosystems_ext.py --mode full    # PyPI、conda、Spack、Debian、Julia、MATLAB
python3 -u scripts/crawl_github_phys.py --mode full       # GitHub 各通道 + 外部链接
python3 -u scripts/merge_all_platforms.py --mode full --reclassify
python3 scripts/verify_catalog.py && python3 scripts/verify_methodology.py
python3 scripts/gen_visuals.py && python3 scripts/render_docs.py
```

可选环境变量：`OPENALEX_API_KEY` 启用期刊连接器；`ZENODO_TOKEN` 提高 Zenodo 每页条数；`CRAWLER_USER_AGENT` 覆盖默认的通用爬虫 UA。

### 用 Python 直接读取 `public/data/repos.json`

```python
import json

meta = json.load(open("public/data/meta.json", encoding="utf-8"))
raw = json.load(open("public/data/repos.json", encoding="utf-8"))
fields = raw["fields"]  # {{fields_n}} 个紧凑列

gw_bit = 1 << next(i for i, d in enumerate(meta["domains"]) if d["id"] == "gravitation-gw")
gw_tools = sorted(
    (dict(zip(fields, row)) for row in raw["rows"] if row[10] & gw_bit),
    key=lambda r: -r["quality"],
)
print(f"引力/引力波工具 {len(gw_tools)} 个；第一名：{gw_tools[0]['fullName']}（Q={gw_tools[0]['quality']}）")
```

---

## 自动化校验、CI 与开源协议

```bash
# 1. Python 分类、陷阱守卫、连接器、去重与种子单元测试
python3 -m unittest discover -s scripts/tests -v

# 2. 目录完整性与跨平台基准门禁
python3 scripts/verify_catalog.py

# 3. 20 项数学、守恒、基尼系数与种子召回核验
python3 scripts/verify_methodology.py

# 3b. 本 README 中的所有数字都由 docs/templates/*.tpl + public/data 渲染
python3 scripts/render_docs.py --check

# 3c. 任务路线：每个工具都能对应到目录，docs/GUIDES*.md 为最新
python3 scripts/render_guides.py --check

# 4. 确定性 SVG 生成与 MathJax/链接检查
python3 scripts/gen_visuals.py
(cd scripts && npm ci) && node scripts/check_math.mjs README.md README.zh-CN.md docs/METHODOLOGY_AND_ARCHITECTURE.md docs/METHODOLOGY_AND_ARCHITECTURE.zh-CN.md

# 5. TypeScript 构建与前端检索延迟基准（单次查询 < 60 ms）
npm run build && node scripts/verify_frontend.mjs
```

* **开源协议**：[MIT License](LICENSE)。目录条目链接到各上游项目，上游项目保留各自的许可证。
* **作者**：**Fe**（[@FelixJiashengFu](https://github.com/FelixJiashengFu)）· 姊妹项目 [OpenChemIndex](https://github.com/FelixJiashengFu/open-chem-index)。
