# 方法论、数理基础与系统架构

[English](METHODOLOGY_AND_ARCHITECTURE.md) · **简体中文** · [← 返回 README](../README.zh-CN.md)

OpenPhysIndex 是一个确定性的物理软件发现、去重与检索系统，覆盖 **13 个托管平台**、**{{sources_n}} 条发现通道**、**{{domains_n}} 大物理学科**与 **{{subs_n}} 个子方向**。排序不依赖 GitHub 原始星标数，也不依赖单一话题检索。[`public/data/repos.json`](../public/data/repos.json) 中的每条记录都通过了 [`scripts/`](../scripts/) 与 [`src/`](../src/) 实现的统计、位掩码与去重不变量。

下文所有公式、阈值与实测数据都由 [`scripts/verify_methodology.py`](../scripts/verify_methodology.py) 的 **20 项自动核验**检查；[`scripts/check_math.mjs`](../scripts/check_math.mjs) 用 MathJax 解析每一个数学表达式。

---

## 目录

1. [发现拓扑与 {{sources_n}} 通道捕获-再捕获](#1-发现拓扑与-{{sources_n}}-通道捕获-再捕获)
2. [抗同名词的相关度评分（`score_physics_relevance`）](#2-抗同名词的相关度评分score_physics_relevance)
3. [多标签位掩码分类、香农熵与学科交叉（`classify_repo`）](#3-多标签位掩码分类香农熵与学科交叉classify_repo)
4. [归一化质量评分、对数饱和与指数衰减（`compute_quality_and_flags`）](#4-归一化质量评分对数饱和与指数衰减compute_quality_and_flags)
5. [星标长尾集中度（洛伦兹曲线、基尼系数）与小众宝藏](#5-星标长尾集中度洛伦兹曲线基尼系数与小众宝藏)
6. [规范身份与跨平台去重（`merge_all_platforms`）](#6-规范身份与跨平台去重merge_all_platforms)
7. [列式位掩码编码与前端检索（`loadCatalog.ts`、`searchEngine.ts`）](#7-列式位掩码编码与前端检索loadcatalogtssearchenginets)
8. [容错的每周自动化与「理论 ↔ 代码 ↔ 核验」对照表](#8-容错的每周自动化与理论--代码--核验对照表)

---

## 1. 发现拓扑与 {{sources_n}} 通道捕获-再捕获

物理软件分散在多类托管平台上：

- 通用代码平台：`github`、`gitlab`、`sourceforge`
- CERN、LIGO、MPCDF、DESY、IN2P3、PSI、KIT、ESRF、DKRZ 等研究机构自建代码平台（归入 `gitlab`）
- 粒子物理托管平台 `hepforge`
- 人工维护的登记库：`ascl`、`swmath`，以及 HSF / Astropy / Qiskit / RSD 目录（`physics-dir`）
- 编程语言软件包仓库：`conda-pypi`、`julia-matlab`
- 存档与 AI 平台：`zenodo`、`huggingface`
- 同行评审软件期刊：`journals`
- 课题组与合作组独立网站：`academic-web`

每条已核验记录 $`r_i \in \mathcal{C}`$ 都带有 {{sources_n}} 位来源掩码 $`\sigma_i \in [1, 2^{ {{sources_n}} }-1]`$，各位记录哪些发现通道 $`s \in \mathcal{S}`$（`len(SOURCES) == {{sources_n}}`）找到了它：

```math
\sigma_i = \sum_{k=0}^{|\mathcal{S}|-1} \mathbf{1}_{\{s_k \text{ recalled } r_i\}}\,2^k,
\qquad
c_i = \operatorname{popcount}(\sigma_i) \ge 1.
```

当前目录共有 **{{total}}** 个已核验工具：GitHub 上 **{{gh}}** 个，GitHub 之外 **{{non_gh}}** 个。捕获-再捕获重数 $`c_i`$ 衡量各通道的互补程度：

- **{{ch1}} 个工具（`{{ch1_pct}}%`）** 只被单一通道发现（$`c_i = 1`$），少了这个通道就会漏掉。例如只登记在 ASCL 的天体物理代码、HepForge 上的事例产生器、`git.ligo.org` 上的分析管线。
- **{{ch_multi}} 个工具（`{{ch_multi_pct}}%`）** 被两个或更多通道确认：$`c_i=2`$ 的 {{ch2}} 个，$`c_i=3`$ 的 {{ch3}} 个，$`c_i \ge 4`$ 的 {{ch4p}} 个。

外部爬虫找到的 GitHub 链接还会回流给 GitHub 爬虫（`channel_external_links`）。因此被 ASCL、PyPI、Zenodo 或 HepForge 链接的 GitHub 仓库，会在其规范卡片上保留这些来源位。

---

## 2. 抗同名词的相关度评分（`score_physics_relevance`）

物理词汇经常与无关软件撞名：

- `electron` 桌面应用与 `meson` 构建系统
- `quarkus`（Java）与 `pulsar` 消息队列
- `quasar`（Vue）与 `telescope.nvim`
- Valve 的 `Proton`、`Muon` 优化器、`particles.js` 与 KDE `plasma`
- 后`量子`密码学与 `isotope` 布局库
- 游戏里的`物理`引擎

[`score_physics_relevance`](../scripts/taxonomy.py) 累加几类证据：

- 种子直通（`120` 分）与 fork 扣分（`-50` 分）
- 负边界谓词（`TRAP_RE` 加上网页、加密货币、游戏与量子商品等上下文守卫）。推翻守卫需要至少两个不同的强物理术语，或一个严格物理话题。
- 托管在可信物理平台（`TRUSTED_PHYS_HOSTS`：`gitlab.cern.ch`、`git.ligo.org`、MPCDF、DESY……）上的仓库加 `25` 分
- 来源与元数据证据

```math
S_{\mathrm{rel}}(r) = \sum_{s \in \sigma(r)} w_s + w_{\mathrm{org}}\mathbf{1}_{\mathrm{org}} + w_{\mathrm{host}}\mathbf{1}_{\mathrm{trusted\ host}} + w_{\mathrm{topic}}\bigl(\lvert T \cap T_{\mathrm{strict}}\rvert\bigr) + w_{\mathrm{phys}}\bigl(\lvert U_{\mathrm{phys}}\rvert\bigr) + w_{\mathrm{meta}}(r).
```

第二道守卫 `homonym_reason` 处理“唯一的物理证据其实是另一个意思”的仓库：`hep` 是 VoIP 抓包协议，`epics` 是 Jira 里的史诗任务，`cfd` 是差价合约，`cmb` 是招商银行，`neutrino` 是 JavaScript 构建工具。`HOMONYM_RULES` 的每条规则都写明有歧义的词、能证明另一含义的措辞，以及否决该规则的措辞。只有当一条记录的全部物理词都落在规则之内时才会移除，因此基于 React 的 EPICS 归档查看器会保留。合并流程每次运行都会对沿用的旧记录执行这道守卫。

`FORBIDDEN_TRAPS` 中的每个仓库都必须不在目录里，包括 `electron/electron`、`mesonbuild/meson`、`apache/pulsar`、`quarkusio/quarkus`、`nvim-telescope/telescope.nvim`、`KDE/plasma-desktop`、`open-quantum-safe/liboqs` 与 `EleutherAI/pythia`。单元测试（[`test_taxonomy.py`](../scripts/tests/test_taxonomy.py)）与目录门禁（[`verify_catalog.py`](../scripts/verify_catalog.py)，以及 [`verify_methodology.py`](../scripts/verify_methodology.py) 第 14 项）负责保证这一点。

---

## 3. 多标签位掩码分类、香农熵与学科交叉（`classify_repo`）

物理工具经常跨越学科边界。例如 `BLAST-WarpX/warpx` 同属 `plasma-fusion` 与 `accelerator-beam`，`lululxvi/deepxde` 同属 `ai4physics` 与 `continuum-multiphysics`。OpenPhysIndex 用 {{domains_n}} 位掩码 $`m_i^{\mathrm{dom}}`$ 加主学科索引 $`d_i^{\star}`$ 表示学科归属，二者满足成员不变量：

```math
m_i^{\mathrm{dom}} = \sum_{d \in D_i} 2^d \neq 0,
\qquad
\bigl(m_i^{\mathrm{dom}} \mathbin{\&} 2^{d_i^\star}\bigr) \neq 0.
```

全部 **{{total}}** 条记录与 **{{subs_n}} 个子方向**中，学科归属总数为 $`\sum_{d} N_d = {{dom_assign_tex}}`$，即平均每个工具 **{{avg_doms}}** 个学科。记学科占比 $`p_d = N_d / \sum_{k} N_k`$，香农熵为：

```math
H(D) = -\sum_{d} p_d \log_2 p_d = {{entropy}}\text{ bits}
\qquad
\left(\frac{H(D)}{\log_2 {{domains_n}}} = {{entropy_pct}}\%\text{ of maximum uniformity}\right).
```

归一化熵达到 $`{{entropy_pct}}\%`$，说明各学科覆盖均衡：从粒子、核与加速器物理，到天体物理、引力、凝聚态、量子信息、光学、等离子体、流体、连续介质、地球物理、统计物理、物理 AI、实验仪器，再到教学资源。

---

## 4. 归一化质量评分、对数饱和与指数衰减（`compute_quality_and_flags`）

HepForge 事例产生器、ASCL 条目、Zenodo DOI、Hugging Face 模型与 GitHub 旗舰库积累的热度信号差别很大。[`compute_quality_and_flags`](../scripts/taxonomy.py) 把它们统一映射到有界评分 $`Q(r) \in [1.0, 100.0]`$：

```math
Q(r) = \operatorname{clip}_{[1,100]}\!\Bigl(I_p(s, d) + R(\Delta t) + H_{\mathrm{hyg}}(r) + P_{\mathrm{prov}}(r) - 18\,\mathbf{1}_{\mathrm{archived}}\Bigr).
```

### 4.1 按平台压缩的影响力 $`I_p(s, d) \in [0, 45]`$

对有 $`s \ge 0`$ 颗星的 GitHub 仓库，影响力按对数增长，在 $`45.0`$ 分处饱和：

```math
I_{\mathrm{GH}}(s) = \min\!\bigl(45.0,\; 13.5\log_{10}(s + 1)\bigr),
\qquad
s^{\star} = 10^{45/13.5} - 1 \approx 2{,}153.43\text{ stars}.
```

超过饱和点 $`s^{\star} \approx 2{,}153`$ 星后，更多星标不再增加影响力分，这样超高人气仓库不会淹没 $`200\text{–}2{,}000`$ 星的学科关键代码。其他平台把星标或点赞与对数下载量（$`\log_{10}(d+1)`$）结合，并设有人工登记库保底分：种子 `26–28` 分，ASCL、HepForge、物理软件目录与课题组网站 `16–20` 分。

### 4.2 指数活跃度衰减 $`R(\Delta t) \in [0, 22]`$

维护活跃分随 $`\Delta t \ge 0`$（距最近一次提交或发布的天数）平滑衰减：

```math
R(\Delta t) = 22.0 \exp\!\left(-\frac{\Delta t}{365}\right),
\qquad
t_{1/2} = 365\ln 2 \approx 253.00\text{ days},
\qquad
R(365) = \frac{22}{e} \approx 8.093.
```

### 4.3 工程规范度、来源分与归档扣分

- **规范度 $`H_{\mathrm{hyg}} \in [0, 20]`$**：有正式发布标签（`release_tag`）得 `8` 分，有明确 SPDX 许可证得 `6` 分，描述不少于 15 个字符得 `6` 分。
- **来源分 $`P_{\mathrm{prov}} \in [0, 13]`$**：$`\min(13.0, S_{\mathrm{rel}} / 10.0)`$。
- **归档扣分**：`is_archived` 为真时扣 `18.0` 分，第 4 项核验检查该值是否精确。

全部 {{total}} 条记录的质量分范围为 $`[{{q_min}}, {{q_max}}]`$，中位数 **{{q_median}}**，均值 **{{q_mean}}**。

---

## 5. 星标长尾集中度（洛伦兹曲线、基尼系数）与小众宝藏

把 GitHub 仓库按星标从小到大排列为 $`s_{(1)} \le s_{(2)} \le \dots \le s_{(N)}`$（$`N = {{gh_tex}}`$），基尼系数为：

```math
G = \frac{\sum_{i=1}^{N} (2i - N - 1)\,s_{(i)}}{N \sum_{i=1}^{N} s_{(i)}} = {{gini}}.
```

分布极度偏斜（$`G = {{gini}}`$）：**前 1% 的仓库拥有 {{top1_pct}}% 的星标**，而 **{{lt60_pct}}% 的 GitHub 物理仓库不足 60 星**。因此 OpenPhysIndex 设有**小众宝藏**识别（`flags & 4`）：

```math
\begin{aligned}
\mathrm{IsNicheGem}(r) \iff\; & \neg \mathrm{archived} \;\land\; s < 60 \;\land\; \bigl(\Delta t \le 365 \lor \mathrm{has\_release}\bigr) \\
& \land\; \bigl(S_{\mathrm{rel}} \ge 35 \lor \mathrm{curated\ signal}\bigr).
\end{aligned}
```

人工信号指种子、JOSS 论文、物理组织成员身份或 arXiv 代码链接。对 GitHub 之外的记录，活跃窗口放宽到 $`\Delta t \le 540`$ 天；ASCL、HepForge、swMATH、物理软件目录与 Zenodo 等人工登记库视为活跃；下载量须低于 $`d < 50{,}000`$。当前目录中共有 **{{niche}} 个工具（`{{niche_pct}}%`）** 属于活跃小众宝藏。

---

## 6. 规范身份与跨平台去重（`merge_all_platforms`）

[`merge_all_platforms.py`](../scripts/merge_all_platforms.py) 合并各爬虫结果与种子时不会产生重复卡片，它使用两层身份：

1. **GitHub 仓库名**：[`extract_github_slug`](../scripts/normalizers.py) 把任意 GitHub URL（`https://www.github.com/Qiskit/qiskit.git`、`/releases/...`）映射为小写 `owner/repo` 键，并忽略非仓库路径（`topics`、`orgs`、`marketplace`）。PyPI、conda、Spack、Zenodo、ASCL 或 HepForge 记录指向已有仓库时，会并入该 GitHub 记录，其来源位（`src_mask`）、安装命令（`prefer_install_cmd`）、主页与同行评审位（`flags & 8`）一并保留。
2. **DOI、URL 与主页**：其他记录还按以下键去重：
   - 规范化 DOI（[`extract_doi`](../scripts/normalizers.py)）
   - 规范 URL（`https://host/path`）
   - 课题组或项目的专属主页
   - `(platform, id)` 二元组

   [`normalizers.py`](../scripts/normalizers.py) 还会规范 SPDX 许可证（不区分大小写）、语言别名与 URL。因此全部 $`{{total_tex}}`$ 条记录中 **`full_name` 重复数为零**（第 15 项核验）。

---

## 7. 列式位掩码编码与前端检索（`loadCatalog.ts`、`searchEngine.ts`）

浏览器无需后端服务器即可即时筛选全部 {{total}} 条记录。`public/data/repos.json` 把每条记录压成 **{{fields_n}} 元组**：语言（`langIdx`）与许可证（`licIdx`）用字典编码，`flags`、`domMask`、`srcMask` 是整数位掩码。在当前目录上实测：

- 列式 `repos.json` 为 **`{{repos_mb}} MB`**，键值对象 JSON 则为 **`{{keyed_mb}} MB`**，压缩比 **{{compression}}×**（体积减少 **{{savings_pct}}%**，gzip 传输约 `{{repos_gz_mb}} MB`）。
- 前端加载（[`hydrateCatalog`](../src/data/loadCatalog.ts)）依次完成：
  - 一次性转小写
  - 把每条记录自身的文本（名称、简介、话题、人工中文简介）按约 1,024 条一组打包。含中日韩或其他宽字符的记录单独成组，其余文本在 V8 中保持单字节存储
  - 清洗 URL（`safeHttpUrl`）
  - 缓存掩码展开结果
  - 合并 `public/data/desc_zh.json`（`{{desc_zh_n}}` 条人工中文简介）
- 查询（[`filterAndSortRepos`](../src/data/searchEngine.ts)）解析 `lang:`、`license:`、`platform:`、`domain:`、`stars:>`、`-排除词`、`"精确短语"` 等结构化运算符，展开约 150 组中英物理同义词（引力波 ↔ gravitational waves、张量网络 ↔ tensor network、核聚变 ↔ fusion/tokamak……），再执行按位 `AND` 过滤（`domMask & domBit`、`srcMask & srcBit`）。每个检索词每次查询只编译一次：命中学科、子方向、平台、登记源与语言标签的部分转成位掩码；命中记录文本的部分对每个分组做一次原生 `indexOf` 扫描，而不是对每条记录各调用一次 `includes`。若某个同义词包含另一个更短的同义词，其命中必为子集，直接跳过。短词或歧义词（`ising`、`pinn`、`ligo`、`pic`、`sph`、`fem`、`hep`、`nmr`、`qmc`、`daq`）只在词边界处匹配，因此“伊辛模型”不会命中 denoising，“引力波”不会命中 oligomer；语言标签按整词匹配，“核聚变”不会命中 ColdFusion。`-排除词` 最后对每条候选记录自身的文本检查。[`verify_frontend.mjs`](../scripts/verify_frontend.mjs) 为每条基准查询与学科过滤计时，任何单次查询达到 60 ms 即判构建失败。

---

## 8. 容错的每周自动化与「理论 ↔ 代码 ↔ 核验」对照表

每周一 `03:00 UTC`，[`.github/workflows/weekly-sync.yml`](../.github/workflows/weekly-sync.yml) 依次执行：

1. 备份 `public/data/{meta,repos}.json`。
2. 运行外部爬虫：
   - [`crawl_science_ai.py`](../scripts/crawl_science_ai.py)：ASCL、HepForge、各目录、swMATH、Zenodo、Hugging Face、OpenAlex
   - [`crawl_forges_pkgs.py`](../scripts/crawl_forges_pkgs.py)：GitLab、研究机构代码平台、SourceForge
   - [`crawl_ecosystems_ext.py`](../scripts/crawl_ecosystems_ext.py)：PyPI、conda、Spack、Debian、Julia、MATLAB

   每个连接器独立失败；遇到外部故障时保留上一份已核验快照。
3. 运行 [`crawl_github_phys.py`](../scripts/crawl_github_phys.py)，其中包含外部链接通道。
4. 用 `merge_all_platforms.py` 合并（完整模式加 `--reclassify`）。如果目录规模将跌破上一版的 85%，熔断器会中止同步。
5. 强制通过 `verify_catalog.py` 与 `verify_methodology.py`。
6. 重新生成确定性 SVG 与 README 数字，重建 Vite 应用并部署到 GitHub Pages。

| 概念 / 不变量 | 表达式 / 定义 | 实现 | 自动核验 |
|---|---|---|---|
| 来源位掩码 | $`\sigma_i = \sum_{k} \mathbf{1}_k 2^k`$，$`\operatorname{popcount}(\sigma_i)\ge 1`$ | [`taxonomy.py`](../scripts/taxonomy.py) | [`verify_methodology.py`](../scripts/verify_methodology.py) #10、#18 |
| 同名词守卫 | 负向正则 + 网页/加密货币/游戏/量子商品守卫 + 可信平台 | [`taxonomy.py`](../scripts/taxonomy.py) | [`test_taxonomy.py`](../scripts/tests/test_taxonomy.py)、#14 |
| 多标签位掩码 | $`m_i^{\mathrm{dom}} \neq 0`$，$`(m_i^{\mathrm{dom}} \mathbin{\&} 2^{d_i^\star}) \neq 0`$ | [`taxonomy.py`](../scripts/taxonomy.py) | [`verify_methodology.py`](../scripts/verify_methodology.py) #9、#17 |
| 影响力饱和 | $`I_{\mathrm{GH}} = \min(45, 13.5\log_{10}(s+1))`$（$`s^\star = 2{,}153`$） | [`taxonomy.py`](../scripts/taxonomy.py) | [`verify_methodology.py`](../scripts/verify_methodology.py) #1、#3 |
| 活跃度半衰期 | $`R(\Delta t) = 22 e^{-\Delta t/365}`$（$`t_{1/2} = 253\text{ d}`$） | [`taxonomy.py`](../scripts/taxonomy.py) | [`verify_methodology.py`](../scripts/verify_methodology.py) #2、#4 |
| 星标洛伦兹曲线与基尼系数 | $`G = \frac{\sum (2i-N-1)s_{(i)}}{N\sum s_{(i)}} = {{gini}}`$ | [`InsightsView.tsx`](../src/components/InsightsView.tsx) | [`verify_methodology.py`](../scripts/verify_methodology.py) #11、#12 |
| 划分守恒 | 平台 = 语言 = 许可证 = $`{{total_tex}}`$ | [`merge_all_platforms.py`](../scripts/merge_all_platforms.py) | [`verify_methodology.py`](../scripts/verify_methodology.py) #5–#7、#15 |
| 规范去重 | `extract_github_slug` + DOI + 规范 URL/主页 | [`normalizers.py`](../scripts/normalizers.py)、[`merge_all_platforms.py`](../scripts/merge_all_platforms.py) | [`test_merge_dedup.py`](../scripts/tests/test_merge_dedup.py)、#13 |
| 列式检索 | {{fields_n}} 列元组（`{{compression}}×`），运算符 + 位掩码过滤（单次 < 60 ms） | [`loadCatalog.ts`](../src/data/loadCatalog.ts)、[`searchEngine.ts`](../src/data/searchEngine.ts) | [`verify_frontend.mjs`](../scripts/verify_frontend.mjs)、#19 |
