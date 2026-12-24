# Contributing to OpenPhysIndex

Thank you for helping make **OpenPhysIndex** a complete, accurate and accessible atlas of open-source physics software across 13 platforms.

## Ways to Contribute

### 1. Recommend a physics tool (no code required)
- Use the [**Submit a Physics Tool**](https://github.com/FelixJiashengFu/open-phys-index/issues/new?template=submit-repo.yml) issue template.
- Any of the **13 platforms** is accepted: GitHub, GitLab and institutional forges (CERN, LIGO, MPCDF, DESY …), HepForge, ASCL, physics directories (HSF, Astropy, Qiskit, RSD), swMATH, PyPI/conda/Spack/Debian, Julia/MATLAB, Zenodo/Figshare, Hugging Face, peer-reviewed journals, SourceForge and standalone lab websites.

### 2. Submit curated seeds or bilingual descriptions via pull request
- **GitHub seeds**: edit [`data/seeds.json`](data/seeds.json) using valid domain and subfield IDs from [`scripts/taxonomy.py`](scripts/taxonomy.py), and set `"added"` to today's date (`YYYY-MM-DD`). CI then treats the seed as pending until the next weekly sync gives it a row.
- **Non-GitHub seeds**: edit [`data/non_github_seeds.json`](data/non_github_seeds.json) with a verified live canonical URL and metadata.
- **Curated Chinese summaries**: add lowercase `full_name` keys (`owner/repo` or `platform:tool`) to a shard in [`data/zh_shards/`](data/zh_shards/), then run `python3 scripts/merge_zh_shards.py --check-seeds` to rebuild [`public/data/desc_zh.json`](public/data/desc_zh.json).
- **Task routes**: edit [`data/guides.json`](data/guides.json), then run `python3 scripts/render_guides.py`. A route has 4 to 8 tools in the order they are used, each with one short line in English and Chinese.

### 3. Editing the README or the Methodology Monograph
- `README.md`, `README.zh-CN.md` and `docs/METHODOLOGY_AND_ARCHITECTURE*.md` are **generated**. Edit their sources in [`docs/templates/`](docs/templates/) instead.
- Write live catalog numbers as placeholders (`{{total}}`, `{{gini}}`, `{{plat_gitlab}}` …); `python3 scripts/render_docs.py --print-stats` lists every key. The weekly sync re-renders them, so the docs never drift from `public/data/`.
- Wrap a table in `<!-- oci:sort-rows col=N -->` … `<!-- /oci:sort-rows -->` to keep its rows ordered by column `N`.

### 4. Local Development & Verification Checklist

Before opening a pull request, run the full local verification suite:

```bash
# 1. Python taxonomy, scoring, and deduplication unit tests
python3 -m unittest discover -s scripts/tests -v

# 2. Catalog schema, platform, domain, and trap-guard verification
python3 scripts/verify_catalog.py

# 3. 20-check mathematical, conservation, and coverage verification
python3 scripts/verify_methodology.py

# 4. Deterministic SVG figure generation & XML validation
python3 scripts/gen_visuals.py

# 4b. README / methodology numbers are generated: edit docs/templates/*.tpl, then
python3 scripts/render_docs.py          # rewrite README*.md and docs/METHODOLOGY*.md
python3 scripts/render_docs.py --check  # what CI runs
python3 scripts/render_guides.py        # checks data/guides.json, rewrites docs/GUIDES*.md

# 5. MathJax & Markdown link integrity check
node scripts/check_math.mjs README.md README.zh-CN.md docs/METHODOLOGY_AND_ARCHITECTURE.md docs/METHODOLOGY_AND_ARCHITECTURE.zh-CN.md

# 6. TypeScript build & search latency gate (< 60 ms per query)
npm ci && npm run build
node scripts/verify_frontend.mjs
```

All PRs are automatically validated by [`.github/workflows/ci.yml`](.github/workflows/ci.yml).
