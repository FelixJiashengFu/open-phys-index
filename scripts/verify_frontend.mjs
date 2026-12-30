import fs from 'node:fs';
import path from 'node:path';
import { performance } from 'node:perf_hooks';
import { pathToFileURL } from 'node:url';

const root = process.cwd();

async function importTsModule(relPath) {
  const absPath = path.join(root, relPath);
  try {
    return await import(pathToFileURL(absPath).href);
  } catch {
    // Fallback bundling relative TypeScript imports via esbuild
    const { build } = await import('esbuild');
    const res = await build({
      entryPoints: [absPath],
      bundle: true,
      write: false,
      format: 'esm',
      platform: 'neutral',
      mainFields: ['module', 'main'],
    });
    const code = res.outputFiles[0].text;
    const dataUrl = `data:text/javascript;base64,${Buffer.from(code, 'utf8').toString('base64')}`;
    return await import(dataUrl);
  }
}

const { fetchInitialCatalogData, hydrateCatalog } = await importTsModule('src/data/loadCatalog.ts');
const { DEFAULT_FILTERS, exportReposAsCsv, filterAndSortRepos } = await importTsModule('src/data/searchEngine.ts');
const { getBilingualDescription } = await importTsModule('src/data/bilingualDesc.ts');
const { fastHttpUrl, safeGitCloneUrl, safeHttpUrl, safeInstallCmd } = await importTsModule('src/data/safeUrl.ts');
const { computeInsightsAnalytics, resolveInsightsAnalytics } = await importTsModule('src/data/insightsAnalytics.ts');

const metaPath = path.join(root, 'public/data/meta.json');
const reposPath = path.join(root, 'public/data/repos.json');
const reposTopPath = path.join(root, 'public/data/repos_top.json');
const descZhPath = path.join(root, 'public/data/desc_zh.json');

if (!fs.existsSync(metaPath) || !fs.existsSync(reposPath) || !fs.existsSync(reposTopPath) || !fs.existsSync(descZhPath)) {
  console.error('FAIL: public/data/meta.json, repos.json, repos_top.json, or desc_zh.json is missing.');
  process.exit(1);
}

const meta = JSON.parse(fs.readFileSync(metaPath, 'utf8'));
const raw = JSON.parse(fs.readFileSync(reposPath, 'utf8'));
const rawTopText = fs.readFileSync(reposTopPath, 'utf8');
const descZhMap = JSON.parse(fs.readFileSync(descZhPath, 'utf8'));

const failures = [];
const latencies = [];

function fail(msg) {
  failures.push(msg);
  console.error(`FAIL: ${msg}`);
}

// 0a. Backward-compatibility check: 18-column v1 row without meta.platforms
{
  const v1Meta = { ...meta };
  delete v1Meta.platforms;
  const v1Row = Array.isArray(raw.rows[0]) ? (raw.rows.find((row) => Number(row[18] || 0) === 0) || raw.rows[0]).slice(0, 18) : ['org/demo', 'desc', 10, 1, 0, 0, 5, '2025-01-01', 0, 0, 1, [], 1, [], '', '', 0, 50];
  const v1Cat = hydrateCatalog(v1Meta, { v: 1, fields: [], rows: [v1Row] });
  const r0 = v1Cat.repos[0];
  if (!r0 || r0.platformId !== 'github' || r0.isNonGithub !== false || !r0.url.startsWith('https://github.com/')) {
    fail('v1 18-column backward compatibility hydration failed');
  }
}

// 0a2. topicsVocab unit & regression checks (indexed rows, legacy raw string rows, out-of-bounds guards)
{
  const vocab = ['Python', 'Quantum-Mechanics', 'CFD'];
  const baseRow = [
    'org/topics-test', 'Sample desc', 42, 5, 0, 0, 3, '2025-01-01',
    0, 0, 1, [], 1, [0, 1, 2], '', '', 0, 80, 0, '', '',
  ];
  const rawStringRow = [...baseRow];
  rawStringRow[13] = ['Python', 'Quantum-Mechanics', 'CFD'];
  const oobRow = [...baseRow];
  oobRow[0] = 'org/topics-oob';
  oobRow[13] = [-1, 0, 3, 999, 1.5, null, 'Fallback-Tag', 2];

  const indexedCat = hydrateCatalog(meta, { v: 2, fields: raw.fields, topicsVocab: vocab, rows: [baseRow, oobRow] }, {});
  const legacyCat = hydrateCatalog(meta, { v: 2, fields: raw.fields, rows: [rawStringRow] }, {});

  const idxRec = indexedCat.repos[0];
  const legRec = legacyCat.repos[0];
  if (JSON.stringify(idxRec.topics) !== JSON.stringify(legRec.topics) || idxRec.topicsLower !== legRec.topicsLower) {
    fail(`topicsVocab parity mismatch: indexed=${JSON.stringify(idxRec.topics)} vs legacy=${JSON.stringify(legRec.topics)}`);
  }
  const oobRec = indexedCat.repos[1];
  if (JSON.stringify(oobRec.topics) !== JSON.stringify(['Python', 'Fallback-Tag', 'CFD']) || oobRec.topicsLower !== 'python fallback-tag cfd') {
    fail(`topicsVocab out-of-bounds guard failed: got ${JSON.stringify(oobRec.topics)} (${oobRec.topicsLower})`);
  }
  if (!Array.isArray(raw.topicsVocab) || raw.topicsVocab.length === 0) {
    fail('Regression: public/data/repos.json is missing non-empty topicsVocab');
  } else {
    const sampleWithTopics = raw.rows.find((row) => Array.isArray(row[13]) && row[13].length > 0);
    if (!sampleWithTopics || typeof sampleWithTopics[13][0] !== 'number') {
      fail('Regression: public/data/repos.json column 13 reverted to raw topic strings');
    }
  }
  console.log('  [topicsVocab] Indexed decoding, legacy fallback, out-of-bounds guards, and regression check passed');
}

// 0b. Hydrate Stage 1 shard (repos_top.json) and measure parse + hydration latency
const tStage1Start = performance.now();
const rawTop = JSON.parse(rawTopText);
const stage1Catalog = hydrateCatalog(meta, rawTop, descZhMap);
const stage1Ms = performance.now() - tStage1Start;
console.log(
  `Hydrated Stage 1 shard (repos_top.json): ${stage1Catalog.repos.length} rows in ${stage1Ms.toFixed(2)} ms (limit < 50ms)`
);
if (stage1Catalog.repos.length !== 200) {
  fail(`Expected 200 rows in repos_top.json, got ${stage1Catalog.repos.length}`);
}
if (stage1Ms >= 50) {
  fail(`Stage 1 parse + hydration latency >= 50ms: ${stage1Ms.toFixed(2)} ms`);
}

// 0c. Hydrate real v2 catalog with curated desc_zh.json
const tHydrate0 = performance.now();
const catalog = hydrateCatalog(meta, raw, descZhMap);
const hydrateMs = performance.now() - tHydrate0;

// 0d. Verify exact row parity between Stage 1 page 1 and full-catalog page 1 under DEFAULT_FILTERS
{
  const stage1DefaultHits = filterAndSortRepos(stage1Catalog, DEFAULT_FILTERS);
  const fullDefaultHits = filterAndSortRepos(catalog, DEFAULT_FILTERS);
  for (const pageSize of [30, 60, 100]) {
    const s1Slice = stage1DefaultHits.slice(0, pageSize);
    const fullSlice = fullDefaultHits.slice(0, pageSize);
    if (s1Slice.length !== pageSize || fullSlice.length !== pageSize) {
      fail(`Unexpected page 1 length for pageSize=${pageSize}: stage1=${s1Slice.length}, full=${fullSlice.length}`);
    } else {
      const mismatchIdx = s1Slice.findIndex(
        (r, idx) =>
          r.fullNameLower !== fullSlice[idx].fullNameLower ||
          r.stars !== fullSlice[idx].stars ||
          r.quality !== fullSlice[idx].quality ||
          r.platformId !== fullSlice[idx].platformId
      );
      if (mismatchIdx !== -1) {
        fail(
          `Stage 1 vs full-catalog page 1 mismatch at index ${mismatchIdx} (pageSize=${pageSize}): ` +
            `${s1Slice[mismatchIdx].fullName} != ${fullSlice[mismatchIdx].fullName}`
        );
      }
    }
  }
  console.log('  [stage1-parity] Stage 1 page 1 matches full-catalog page 1 exactly for pageSize 30/60/100');
}

// 0e. Regression test: Stage 1 loader must NOT fetch repos.json, and must fall back cleanly on 404
{
  const origFetch = globalThis.fetch;
  const requestedUrls = [];
  const makeJsonResp = (obj) => ({ ok: true, status: 200, json: async () => obj });
  try {
    globalThis.fetch = async (url) => {
      const s = String(url);
      requestedUrls.push(s);
      if (s.endsWith('meta.json')) return makeJsonResp(meta);
      if (s.endsWith('repos_top.json')) return makeJsonResp(rawTop);
      if (s.endsWith('weekly_changelog.json')) return { ok: false, status: 404, json: async () => null };
      if (s.endsWith('desc_zh.json')) return makeJsonResp(descZhMap);
      if (s.endsWith('repos.json')) {
        throw new Error('Stage 1 must not request full repos.json when repos_top.json is available');
      }
      return { ok: false, status: 404, json: async () => null };
    };
    const stage1Result = await fetchInitialCatalogData();
    if (!stage1Result.isPartial || stage1Result.catalog.repos.length !== 200) {
      fail(`Expected Stage 1 isPartial=true with 200 rows, got isPartial=${stage1Result.isPartial}, rows=${stage1Result.catalog.repos.length}`);
    }
    if (requestedUrls.some((u) => u.endsWith('repos.json'))) {
      fail('Stage 1 fetchInitialCatalogData requested repos.json despite repos_top.json being available');
    }
    if (requestedUrls.some((u) => u.endsWith('weekly_changelog.json') || u.endsWith('desc_zh.json'))) {
      fail(`Stage 1 fetchInitialCatalogData must not block on weekly_changelog.json or desc_zh.json (got ${requestedUrls.join(', ')})`);
    }

    const fallbackUrls = [];
    const miniFull = { v: raw.v, fields: raw.fields, topicsVocab: raw.topicsVocab, rows: raw.rows.slice(0, 50) };
    globalThis.fetch = async (url) => {
      const s = String(url);
      fallbackUrls.push(s);
      if (s.endsWith('meta.json')) return makeJsonResp({ ...meta, total_repos: miniFull.rows.length });
      if (s.endsWith('repos_top.json')) return { ok: false, status: 404, json: async () => null };
      if (s.endsWith('weekly_changelog.json')) return { ok: false, status: 404, json: async () => null };
      if (s.endsWith('desc_zh.json')) return makeJsonResp(descZhMap);
      if (s.endsWith('repos.json')) return makeJsonResp(miniFull);
      return { ok: false, status: 404, json: async () => null };
    };
    const fallbackResult = await fetchInitialCatalogData();
    if (fallbackResult.isPartial || fallbackResult.catalog.repos.length !== 50 || !fallbackUrls.some((u) => u.endsWith('repos.json'))) {
      fail('Stage 1 404 fallback to repos.json failed');
    }
    console.log('  [stage1-loader] Stage 1 avoids repos.json and falls back cleanly on 404');
  } finally {
    globalThis.fetch = origFetch;
  }
}

const populatedPlatforms = catalog.platforms.filter((p) => p.count > 0);
console.log(
  `Hydrated v${raw.v || 1} catalog: ${catalog.repos.length.toLocaleString()} entries (${populatedPlatforms.length}/${catalog.platforms.length} populated platforms, ${meta.domains.length} domains, ${catalog.subcategories.length} subcategories) in ${hydrateMs.toFixed(2)} ms`
);

function runQuery(label, patch) {
  const filters = { ...DEFAULT_FILTERS, ...patch };
  const t0 = performance.now();
  const hits = filterAndSortRepos(catalog, filters);
  const dt = performance.now() - t0;
  latencies.push({ label, dt, count: hits.length });
  console.log(`  [${label}] ${hits.length.toLocaleString()} hits in ${dt.toFixed(2)} ms`);
  if (dt >= 60) {
    fail(`Search latency >= 60ms for [${label}]: ${dt.toFixed(2)} ms`);
  }
  return { hits, dt };
}

// 1. Catalog & v2 hydration integrity
if (catalog.repos.length === 0) {
  fail('Catalog has 0 repositories');
}
if (!Array.isArray(meta.platforms) || meta.platforms.length < 10) {
  fail(`Expected >= 10 platforms in meta.platforms, found ${meta.platforms?.length ?? 0}`);
}
if (populatedPlatforms.length < 10) {
  fail(`Expected >= 10 populated platforms, found ${populatedPlatforms.length}`);
}
if (!Array.isArray(catalog.searchText) || catalog.searchText.length === 0 || catalog.searchLabels?.domains?.length !== meta.domains.length) {
  fail('Catalog is missing hydrated searchText or searchLabels');
}
if ('searchMetaLower' in catalog.repos[0]) {
  fail('Hydrated RepoRecord still allocates unused searchMetaLower');
}
const missingUrl = catalog.repos.filter((r) => !r.url || !r.url.startsWith('http')).length;
if (missingUrl > 0) {
  fail(`${missingUrl} entries are missing valid http(s) url after hydration`);
}

// 2. Exact-name flagship lookups across domains
for (const [q, slug] of [
  ['uproot', 'scikit-hep/uproot'],
  ['qutip', 'qutip/qutip'],
  ['meep', 'nanocomp/meep'],
  ['plasmapy', 'plasmapy/plasmapy'],
  ['deepxde', 'lululxvi/deepxde'],
  ['lammps', 'lammps/lammps'],
  ['openfast', 'openfast/openfast'],
  ['fipy', 'usnistgov/fipy'],
  ['tigre', 'cern/tigre'],
]) {
  const { hits } = runQuery(`q="${q}"`, { q });
  if (!hits.slice(0, 10).some((r) => r.fullNameLower === slug)) {
    fail(`Searching "${q}" did not return ${slug} in the top 10`);
  }
}

// 3. Multi-term query must return a flagship
const { hits: gwPyHits } = runQuery('q="gravitational waves python"', { q: 'gravitational waves python' });
if (!gwPyHits.some((r) => r.fullNameLower === 'gwpy/gwpy' || r.fullNameLower === 'gwastro/pycbc')) {
  fail('Searching "gravitational waves python" did not return gwpy or pycbc');
}

// 4. Bilingual Chinese search "引力波" must return GW repos
const { hits: gwZhHits } = runQuery('q="引力波"', { q: '引力波' });
if (gwZhHits.length === 0 || !gwZhHits.some((r) => r.fullNameLower === 'gwpy/gwpy' || r.fullNameLower === 'gwastro/pycbc')) {
  fail('Searching "引力波" did not include gwpy or pycbc');
}

// 5. Additional bilingual & abbreviation queries
for (const term of ['粒子物理', '等离子体', '量子计算', 'cfd', '宇宙学']) {
  const { hits } = runQuery(`q="${term}"`, { q: term });
  if (hits.length === 0) {
    fail(`Bilingual/domain search "${term}" returned 0 repos`);
  }
}

// 6. Multi-platform benchmarks: lab GitLabs, HepForge, ASCL, academic codes, Zenodo, Hugging Face
const nonGhChecks = [
  ['lalsuite', (r) => r.platformId === 'gitlab' && r.fullNameLower.includes('lalsuite')],
  ['athena', (r) => r.platformId === 'gitlab' && r.fullNameLower.includes('atlas/athena')],
  ['herwig', (r) => r.platformId === 'hepforge'],
  ['FLUKA', (r) => r.fullNameLower.includes('fluka')],
  ['ascl', (r) => r.platformId === 'ascl'],
  ['zenodo', (r) => r.platformId === 'zenodo'],
  ['huggingface', (r) => r.platformId === 'huggingface'],
];
for (const [q, pred] of nonGhChecks) {
  const { hits } = runQuery(`q="${q}"`, { q });
  if (!hits.some(pred)) {
    fail(`Searching "${q}" did not return the expected non-GitHub entry`);
  }
}

// 7. Quick Presets: Niche Gems & Beyond GitHub
const { hits: nicheHits } = runQuery('preset="niche"', { preset: 'niche' });
if (nicheHits.length === 0 || nicheHits.some((r) => r.stars >= 60 || r.isArchived)) {
  fail('Niche Gems preset returned no entries or leaked >=60★ / archived entries');
}

const { hits: beyondHits } = runQuery('preset="beyond-github"', { preset: 'beyond-github' });
if (beyondHits.length === 0) {
  fail('Beyond GitHub preset returned 0 entries');
}
const nonGhPlatformsInHits = new Set(beyondHits.map((r) => r.platformId));
if (beyondHits.some((r) => !r.isNonGithub || r.platformId === 'github')) {
  fail('Beyond GitHub preset leaked GitHub entries');
}
if (nonGhPlatformsInHits.size < 10) {
  fail(`Expected >= 10 non-GitHub platforms in beyond-github preset, got ${nonGhPlatformsInHits.size}`);
}
console.log(`  [beyond-github platforms] ${nonGhPlatformsInHits.size} non-GitHub platforms active`);

// 8. Platform facet filter
const { hits: platGitlabHits } = runQuery('platform="gitlab"', { platform: 'gitlab' });
if (platGitlabHits.length === 0 || platGitlabHits.some((r) => r.platformId !== 'gitlab')) {
  fail('Platform filter "gitlab" failed');
}

// 9. All 16 domains must have matches
if (meta.domains.length !== 16) {
  fail(`Expected 16 domains in meta.json, found ${meta.domains.length}`);
}
let minDomainHits = Infinity;
let minDomainId = '';
for (const dom of meta.domains) {
  const t0 = performance.now();
  const hits = filterAndSortRepos(catalog, { ...DEFAULT_FILTERS, domain: dom.id });
  const dt = performance.now() - t0;
  latencies.push({ label: `domain=${dom.id}`, dt, count: hits.length });
  if (hits.length === 0) {
    fail(`Domain "${dom.id}" (${dom.name_en}) has 0 active matches`);
  }
  if (dt >= 60) {
    fail(`Domain filter latency >= 60ms for ${dom.id}: ${dt.toFixed(2)} ms`);
  }
  if (hits.length < minDomainHits) {
    minDomainHits = hits.length;
    minDomainId = dom.id;
  }
}
console.log(
  `  [all 16 domains] populated (smallest active domain: ${minDomainId} = ${minDomainHits.toLocaleString()} entries)`
);

const maxLatency = Math.max(...latencies.map((l) => l.dt));
const avgLatency = latencies.reduce((acc, l) => acc + l.dt, 0) / latencies.length;

console.log(
  `Latency summary across ${latencies.length} real queries: avg=${avgLatency.toFixed(2)} ms, max=${maxLatency.toFixed(2)} ms (limit < 60ms)`
);

// 7. Bilingual description engine check (curated + synthesized long-tail)
for (const slug of ['root-project/root', 'qiskit/qiskit', 'gitlab:qef/q-e', 'academic:fluka']) {
  const rec = catalog.repos.find((r) => r.fullNameLower === slug);
  if (!rec) {
    fail(`Missing bilingual check repo: ${slug}`);
  } else {
    const bi = getBilingualDescription(rec, catalog, catalog.descZhMap);
    if (!/[\u4e00-\u9fff]/.test(bi.zh) || !bi.en) {
      fail(`Bilingual description invalid for ${slug}: zh=${bi.zh}`);
    }
  }
}
const uncurated = catalog.repos.find((r) => !descZhMap[r.fullNameLower] && r.desc.length > 10);
if (!uncurated) {
  fail('Could not find uncurated long-tail repo for bilingual synthesis test');
} else {
  const biLong = getBilingualDescription(uncurated, catalog, catalog.descZhMap);
  if (!/[\u4e00-\u9fff]/.test(biLong.zh)) {
    fail(`Synthesized Chinese description failed for ${uncurated.fullName}`);
  }
  console.log(`  [bilingual sample] ${uncurated.fullName} -> ${biLong.zh}`);
}

// 10. Structured search operators & bilingual synonym expansion
const { hits: opLangStarsHits } = runQuery('q="lang:python stars:>500"', { q: 'lang:python stars:>500' });
if (
  opLangStarsHits.length === 0 ||
  opLangStarsHits.some((r) => r.langLower !== 'python' || r.stars <= 500)
) {
  fail('Operator query lang:python stars:>500 returned invalid records');
}

const { hits: opLicHits } = runQuery('q="license:mit"', { q: 'license:mit' });
if (opLicHits.length === 0 || opLicHits.some((r) => !r.licenseLower.includes('mit'))) {
  fail('Operator query license:mit returned invalid records');
}

const { hits: opNegHits } = runQuery('q="geant4 -awesome -archived"', {
  q: 'geant4 -awesome -archived',
  hideArchived: false,
});
if (opNegHits.length === 0 || opNegHits.some((r) => r.isArchived || r.fullNameLower.includes('awesome'))) {
  fail('Negation operator -awesome -archived leaked excluded entries');
}

const { hits: opPlatHits } = runQuery('q="platform:gitlab lhcb"', { q: 'platform:gitlab lhcb' });
if (!opPlatHits.some((r) => r.platformId === 'gitlab')) {
  fail('Operator query platform:gitlab lhcb missed GitLab entries');
}

for (const zhQ of ['引力波', '湍流', '张量网络', '核聚变']) {
  const { hits: synHits } = runQuery(`zh-synonym="${zhQ}"`, { q: zhQ });
  if (synHits.length === 0) {
    fail(`Bilingual synonym query "${zhQ}" returned 0 hits`);
  }
}

// 10b. Short synonyms match whole terms, not fragments of unrelated words or language names
const boundaryChecks = [
  ['伊辛模型', /(^|[^a-z0-9])ising/, (r) => /denois/.test(r.descLower + r.fullNameLower)],
  ['核聚变', /(^|[^a-z0-9])(fusion|tokamak|stellarator)/, (r) => r.langLower === 'coldfusion'],
  ['collider', /(^|[^a-z0-9])collider/, (r) => r.langLower === 'supercollider'],
  ['jet', /(^|[^a-z0-9])jets?([^a-z0-9]|$)/, (r) => r.langLower === 'jetbrains mps'],
  ['引力波', /(^|[^a-z0-9])(ligo|gravitational)/, (r) => /oligo/.test(r.descLower + r.fullNameLower)],
];
function repoMatchesLabelOrCuratedZh(r, q) {
  const curatedZh = catalog.descZhMap[r.fullNameLower];
  if (curatedZh && curatedZh.toLowerCase().includes(q)) return true;
  const { domains, subs, platforms, registrySources, langs } = catalog.searchLabels;
  const effDomMask = r.domMask !== 0 ? r.domMask : 1 << r.primaryDomIdx;
  for (let di = 0; di < domains.length; di++) {
    if ((effDomMask & (1 << di)) !== 0 && domains[di].includes(q)) return true;
  }
  for (let k = 0; k < r.subIdxs.length; k++) {
    const s = subs[r.subIdxs[k]];
    if (s && s.includes(q)) return true;
  }
  if ((platforms[r.platformIdx] || '').includes(q)) return true;
  for (let i = 0; i < registrySources.length; i++) {
    if ((r.srcMask & registrySources[i].bit) !== 0 && registrySources[i].token.includes(q)) return true;
  }
  if ((langs[r.langIdx] || '').includes(q)) return true;
  return false;
}
for (const [bq, termRe, suspect] of boundaryChecks) {
  const { hits: bHits } = runQuery(`boundary="${bq}"`, { q: bq, hideArchived: false });
  const leaked = bHits.filter(
    (r) => suspect(r) && !termRe.test(`${r.descLower} ${r.fullNameLower} ${r.topicsLower}`) && !repoMatchesLabelOrCuratedZh(r, bq)
  );
  if (leaked.length > 0) {
    fail(`Query "${bq}" matched ${leaked.length} repos only through a word fragment, e.g. ${leaked[0].fullName}`);
  }
}

// 10c. Commercial-software lures and smart-contract repos stay out of the catalog
// Popular repos that share one word with physics must not come back
const homonyms = [
  'pi-hole/pi-hole', 'pmndrs/react-spring', 'sharkdp/hyperfine', 'neutrinojs/neutrino', 'tokamakui/tokamak',
  'helei112g/payment', 'irontec/sngrep', 'jagi/meteor-astronomy', 'hesreallyhim/awesome-claude-code',
].filter((n) => catalog.repoByNameLower.has(n));
if (homonyms.length > 0) fail(`Homonym repos are back in the catalog: ${homonyms.join(', ')}`);

// Task routes: most tools must open in the drawer, the rest are seeds waiting for a sync
const guides = JSON.parse(fs.readFileSync(new URL('../data/guides.json', import.meta.url), 'utf8'));
const guideTools = guides.flatMap((g) => g.steps.map((st) => st.tool.toLowerCase()));
const guideHits = guideTools.filter((n) => catalog.repoByNameLower.has(n)).length;
console.log(`  [guides] ${guides.length} routes, ${guideHits}/${guideTools.length} steps resolve in the catalog`);
// A tool whose project was renamed must open under its new name, not read as waiting for a sync
const seedAliases = JSON.parse(fs.readFileSync(new URL('../data/state/seed_aliases.json', import.meta.url), 'utf8'));
const lostAliases = Object.entries(seedAliases).filter(([o, n]) => catalog.repoByNameLower.has(n) && !catalog.repoByNameLower.has(o));
if (lostAliases.length > 0) fail(`Renamed seeds do not resolve: ${lostAliases.map(([o]) => o).join(', ')}`);
if (guideHits / guideTools.length < 0.75) fail(`Only ${guideHits} of ${guideTools.length} guide steps resolve in the catalog`);

const offTopicLangs = catalog.repos.filter((r) => r.langLower === 'ligolang' || r.langLower === 'solidity');
if (offTopicLangs.length > 0) {
  fail(`${offTopicLangs.length} smart-contract repos (LigoLANG/Solidity) are in the catalog, e.g. ${offTopicLangs[0].fullName}`);
}
const lureTopic = /^(?:crack-20\d\d|cracked|keygen|activator|serial-keys?|license-keys?)$/;
const lures = catalog.repos.filter((r) => (r.topics || []).some((t) => lureTopic.test(t)));
if (lures.length > 0) {
  fail(`${lures.length} repos carry crack/keygen topics, e.g. ${lures[0].fullName}`);
}

// 10d. Metadata-first prefiltering: zero metadata candidates must perform zero searchText chunk scans,
//      and narrowed filtered+negated queries must match the unfiltered scan filtered by metadata.
{
  let chunkTextReads = 0;
  const guardedCatalog = {
    ...catalog,
    searchText: catalog.searchText.map((c) => ({
      ids: c.ids,
      starts: c.starts,
      wide: c.wide,
      get text() {
        chunkTextReads++;
        return c.text;
      },
    })),
  };
  const emptyCombo = filterAndSortRepos(guardedCatalog, {
    ...DEFAULT_FILTERS,
    preset: 'niche',
    stars: '500+',
    q: 'quantum circuit simulation -awesome',
  });
  if (emptyCombo.length !== 0 || chunkTextReads !== 0) {
    fail(`Zero-candidate metadata query performed ${chunkTextReads} chunk text scan(s) (expected 0)`);
  }
  const lang5 = meta.languages[5]?.name || 'JavaScript';
  const filteredIds = filterAndSortRepos(catalog, {
    ...DEFAULT_FILTERS,
    lang: lang5,
    q: 'quantum simulation -awesome',
  }).map((r) => r.id);
  const unfilteredIds = filterAndSortRepos(catalog, {
    ...DEFAULT_FILTERS,
    q: 'quantum simulation -awesome',
  })
    .filter((r) => r.langLower === lang5.toLowerCase())
    .map((r) => r.id);
  if (
    filteredIds.length !== unfilteredIds.length ||
    filteredIds.some((id, idx) => id !== unfilteredIds[idx])
  ) {
    fail(`Metadata-first filtered search diverged from unfiltered scan (${filteredIds.length} vs ${unfilteredIds.length})`);
  } else {
    console.log(`  [metadata-first prefilter] 0 scans on empty metadata; exact match (${filteredIds.length} hits for lang=${lang5})`);
  }
}

// 11. safeHttpUrl hardening edge cases
const safeOk = safeHttpUrl('https://root.cern/doc/') === 'https://root.cern/doc/';
const safeLocal = safeHttpUrl('http://localhost:3000/app') === 'http://localhost:3000/app';
const safeBadJs = safeHttpUrl('javascript:alert(1)') === '';
const safeBadProtoRel = safeHttpUrl('//evil.example.com') === '';
const safeBadAuth = safeHttpUrl('https://user:pass@example.com') === '';
const safeBadNoDot = safeHttpUrl('https://invalidhost/path') === '';
const safeBadSpace = safeHttpUrl('http://bad url.com') === '';
const safeBadTag = safeHttpUrl('<script>alert(1)</script>') === '';
const safeSiciDoi = safeHttpUrl('https://doi.org/10.1002/(sici)1096-987x(199803)19:4<377::aid-jcc1>3.0.co;2-p').startsWith('https://doi.org/10.1002/');
if (!safeOk || !safeLocal || !safeBadJs || !safeBadProtoRel || !safeBadAuth || !safeBadNoDot || !safeBadSpace || !safeBadTag || !safeSiciDoi) {
  fail('safeHttpUrl security/sanitization edge check failed');
}

// 12. safeInstallCmd, safeGitCloneUrl, hydrateCatalog, and RepoDrawer command injection checks
{
  const poisonedCmds = [
    'pip install demo-pkg\necho INERT_MARKER_NEWLINE',
    'pip install demo-pkg\recho INERT_MARKER_CR',
    'pip install demo-pkg; echo INERT_MARKER_SEMI',
    'pip install demo-pkg && echo INERT_MARKER_AND',
    'pip install demo-pkg | cat',
    'pip install `whoami`',
    'pip install $(id)',
    'pip install demo-pkg > /tmp/out',
    'pip install demo-pkg < /etc/passwd',
    'pip install demo-pkg\\necho evil',
    'git clone https://gitlab.example.org/org/repo.git;echo_INERT_MARKER_SEMI',
    'julia -e \'using Pkg; Pkg.add("Molly"); run(`id`)\'',
    'bash -c "echo evil"',
    'pip install --index-url https://example.invalid/simple inert-pkg',
    'pip install inert-pkg --extra-index-url https://example.invalid/simple',
    'install.packages("inert", message("INERT_MARKER"))',
    'BiocManager::install("inert", update = FALSE)',
    'Pkg.add("inert"), println("INERT_MARKER")',
    'gem install inert -s https://example.invalid',
    'curl -O https://example.invalid/payload.sh',
    'hf download org/repo --local-dir /tmp/evil',
    'npm install --registry=https://example.invalid inert',
  ];
  for (const bad of poisonedCmds) {
    if (safeInstallCmd(bad) !== '') {
      fail(`safeInstallCmd accepted poisoned input: ${JSON.stringify(bad)}`);
    }
  }
  const safeCmds = [
    'pip install pysam',
    'pip install pysam --index-url https://pypi.org/simple',
    'conda install -c bioconda samtools',
    'gem install bio -s https://gem.coop',
    'hf download org/dataset --repo-type dataset',
    'nextflow run nf-core/rnaseq -profile docker -r 3.14.0',
    'shed-tools install --name fastqc --owner devteam',
    'install.packages("quanteda")',
    'BiocManager::install("DESeq2")',
    'Pkg.add("Molly")',
    'git clone https://gitlab.cern.ch/lhcb/Moore.git',
    'julia -e \'using Pkg; Pkg.add("Molly")\'',
    'DOI: 10.1021/acs.jcim.3c00100',
  ];
  for (const good of safeCmds) {
    if (safeInstallCmd(good) !== good) {
      fail(`safeInstallCmd rejected legitimate input: ${JSON.stringify(good)}`);
    }
  }

  const badCloneUrls = [
    'https://gitlab.example.org/biolab/seq-tool;echo_INERT_MARKER_URL',
    'https://gitlab.example.org/biolab/seq-tool&id',
    'https://gitlab.example.org/biolab/seq-tool|sh',
    'https://gitlab.example.org/biolab/$(id)',
    'https://gitlab.example.org/biolab/`id`',
    'https://gitlab.example.org/biolab/repo "extra"',
    'http://gitlab.example.org/biolab/seq-tool',
  ];
  for (const badUrl of badCloneUrls) {
    if (safeGitCloneUrl(badUrl) !== '') {
      fail(`safeGitCloneUrl accepted unsafe URL: ${JSON.stringify(badUrl)}`);
    }
  }
  if (safeGitCloneUrl('https://gitlab.cern.ch/lhcb/Moore/') !== 'https://gitlab.cern.ch/lhcb/Moore.git') {
    fail('safeGitCloneUrl failed on legitimate HTTPS GitLab URL');
  }

  // hydrateCatalog must clear poisoned row[20]
  const sampleRow = [...(raw.rows.find((row) => Number(row[18] || 0) !== 0) || raw.rows[0])];
  sampleRow[20] = 'pip install demo-pkg\necho INERT_MARKER_HYDRATE';
  const hydratedBad = hydrateCatalog(meta, { v: 2, fields: raw.fields, rows: [sampleRow] }, {});
  if (hydratedBad.repos[0]?.installCmd !== '') {
    fail(`hydrateCatalog leaked unsafe installCmd: ${JSON.stringify(hydratedBad.repos[0]?.installCmd)}`);
  }

  // RepoDrawer must omit unsafe installCmd and unsafe GitLab clone URLs
  const { build } = await import('esbuild');
  const tmpDrawerFile = path.join(root, `node_modules/.verify-repo-drawer-${process.pid}.mjs`);
  await build({
    entryPoints: [path.join(root, 'src/components/RepoDrawer.tsx')],
    bundle: true,
    outfile: tmpDrawerFile,
    format: 'esm',
    platform: 'node',
    jsx: 'automatic',
    alias: { '@': path.join(root, 'src') },
    external: ['react', 'react-dom', 'react/jsx-runtime', 'lucide-react'],
  });
  let RepoDrawer;
  try {
    ({ RepoDrawer } = await import(pathToFileURL(tmpDrawerFile).href));
  } finally {
    fs.rmSync(tmpDrawerFile, { force: true });
  }
  const React = await import('react');
  const ReactDOMServer = await import('react-dom/server');

  const baseRepo = catalog.repos.find((r) => r.isNonGithub) || catalog.repos[0];
  const poisonedCmdRepo = {
    ...baseRepo,
    isNonGithub: true,
    platformId: 'conda-pypi',
    installCmd: 'pip install demo-pkg\necho INERT_MARKER_DRAWER_CMD',
  };
  const htmlBadCmd = ReactDOMServer.renderToStaticMarkup(
    React.createElement(RepoDrawer, {
      repo: poisonedCmdRepo,
      catalog,
      lang: 'en',
      onClose: () => {},
      onInspect: () => {},
      onSelectDomain: () => {},
    })
  );
  if (htmlBadCmd.includes('INERT_MARKER_DRAWER_CMD')) {
    fail('RepoDrawer rendered unsafe installCmd');
  }

  const poisonedGitlabRepo = {
    ...baseRepo,
    isNonGithub: true,
    platformId: 'gitlab',
    installCmd: '',
    url: 'https://gitlab.example.org/biolab/seq-tool;echo_INERT_MARKER_URL',
  };
  const htmlBadGitlab = ReactDOMServer.renderToStaticMarkup(
    React.createElement(RepoDrawer, {
      repo: poisonedGitlabRepo,
      catalog,
      lang: 'en',
      onClose: () => {},
      onInspect: () => {},
      onSelectDomain: () => {},
    })
  );
  if (htmlBadGitlab.includes('git clone')) {
    fail('RepoDrawer rendered unsafe GitLab fallback git clone URL');
  }

  const safeGitlabRepo = {
    ...baseRepo,
    isNonGithub: true,
    platformId: 'gitlab',
    installCmd: '',
    url: 'https://gitlab.cern.ch/lhcb/Moore',
  };
  const htmlSafeGitlab = ReactDOMServer.renderToStaticMarkup(
    React.createElement(RepoDrawer, {
      repo: safeGitlabRepo,
      catalog,
      lang: 'en',
      onClose: () => {},
      onInspect: () => {},
      onSelectDomain: () => {},
    })
  );
  if (!htmlSafeGitlab.includes('git clone https://gitlab.cern.ch/lhcb/Moore.git')) {
    fail('RepoDrawer omitted legitimate GitLab fallback git clone command');
  }
}

// 13. Precomputed meta.insights parity and latency guardrails
if (!meta.insights || typeof meta.insights !== 'object') {
  fail('meta.insights is missing from public/data/meta.json');
} else {
  // Warm V8 JIT before measuring so timings reflect algorithm speed rather than bytecode tier-up
  const warmupSlice = catalog.repos.slice(0, Math.min(2000, catalog.repos.length));
  computeInsightsAnalytics(warmupSlice);
  resolveInsightsAnalytics(meta, catalog.repos);

  const tPre0 = performance.now();
  const precomputed = resolveInsightsAnalytics(meta, catalog.repos);
  const preMs = performance.now() - tPre0;

  const metaWithoutInsights = { ...meta };
  delete metaWithoutInsights.insights;

  let fallback = null;
  let coldMs = Infinity;
  let lastColdRepos = null;
  for (let run = 0; run < 3; run++) {
    const coldRepos = catalog.repos.slice();
    const tCold0 = performance.now();
    const res = resolveInsightsAnalytics(metaWithoutInsights, coldRepos);
    const dt = performance.now() - tCold0;
    if (dt < coldMs) coldMs = dt;
    fallback = res;
    lastColdRepos = coldRepos;
  }

  const tWarm0 = performance.now();
  const warm = resolveInsightsAnalytics(metaWithoutInsights, lastColdRepos);
  const warmMs = performance.now() - tWarm0;

  const direct = computeInsightsAnalytics(lastColdRepos);

  console.log(
    `  [insights analytics] precomputed=${preMs.toFixed(4)} ms (<1ms), coldFallback=${coldMs.toFixed(2)} ms (<15ms), warmFallback=${warmMs.toFixed(4)} ms (<1ms)`
  );

  if (preMs >= 1) {
    fail(`Precomputed meta.insights resolution took ${preMs.toFixed(4)} ms (limit < 1 ms)`);
  }
  if (coldMs >= 15) {
    fail(`Cold fallback computeInsightsAnalytics took ${coldMs.toFixed(2)} ms (limit < 15 ms)`);
  }
  if (warmMs >= 1 || warm !== fallback || direct !== fallback) {
    fail(`WeakMap-cached fallback resolution failed (warmMs=${warmMs.toFixed(4)} ms)`);
  }

  const scalarKeys = [
    'gini',
    'top1Share',
    'nichePct',
    'maxBin',
    'meanQ',
    'medianQ',
    'licensedPct',
    'identifiedLangPct',
    'validHomepagePct',
    'multiChannelPct',
    'beyondGithubPct',
    'active365Pct',
  ];
  for (const key of scalarKeys) {
    const a = precomputed[key];
    const b = fallback[key];
    if (typeof a !== 'number' || typeof b !== 'number' || Math.abs(a - b) > 1e-9) {
      fail(`meta.insights.${key} mismatch: precomputed=${a}, fallback=${b}`);
    }
  }
  if (
    !Array.isArray(precomputed.bins) ||
    precomputed.bins.length !== fallback.bins.length ||
    precomputed.bins.some((v, idx) => v !== fallback.bins[idx])
  ) {
    fail(`meta.insights.bins mismatch: precomputed=${JSON.stringify(precomputed.bins)}, fallback=${JSON.stringify(fallback.bins)}`);
  }
  if (
    !Array.isArray(precomputed.lorenzPts) ||
    precomputed.lorenzPts.length !== fallback.lorenzPts.length ||
    precomputed.lorenzPts.some(
      (pt, idx) =>
        Math.abs(pt[0] - fallback.lorenzPts[idx][0]) > 1e-9 ||
        Math.abs(pt[1] - fallback.lorenzPts[idx][1]) > 1e-9
    )
  ) {
    fail('meta.insights.lorenzPts diverged from fallback computation');
  }
}

// 11b. fastHttpUrl & hydration fallback / boundary sanitization regression checks
{
  const fastOk = fastHttpUrl('https://root.cern/doc/') === 'https://root.cern/doc/';
  const fastSchemeless = fastHttpUrl('example.org/docs') === 'https://example.org/docs';
  const fastBadJs = fastHttpUrl('javascript:alert(1)') === '';
  const fastBadSpace = fastHttpUrl('http://bad url.com') === '';
  if (!fastOk || !fastSchemeless || !fastBadJs || !fastBadSpace) {
    fail('fastHttpUrl prefix/fallback check failed');
  }

  const regRows = [
    ['org/bad-js', 'desc', 10, 1, 0, 0, 5, '2025-01-01', 0, 0, 1, [], 1, [], 'https://example.org/home', '', 0, 50, 0, 'javascript:alert(1)', ''],
    ['org/bad-space', 'desc', 10, 1, 0, 0, 5, '2025-01-01', 0, 0, 1, [], 1, [], '', '', 0, 50, 0, 'http://bad url.com', ''],
    ['gitlab:org/bad-non-gh', 'desc', 10, 1, 0, 0, 5, '2025-01-01', 32, 0, 1, [], 1, [], 'https://example.org/project', '', 0, 50, 1, 'javascript:alert(1)', ''],
    ['org/cred-url', 'desc', 10, 1, 0, 0, 5, '2025-01-01', 0, 0, 1, [], 1, [], 'https://user:pass@example.com/home', '', 0, 50, 0, 'https://user:pass@example.com/repo', ''],
  ];
  const regCat = hydrateCatalog(meta, { v: 2, fields: [], rows: regRows });
  const [rBadJs, rBadSpace, rBadNonGh, rCred] = regCat.repos;
  if (rBadJs.url !== 'https://github.com/org/bad-js') {
    fail(`Malformed GitHub rawUrl (javascript:) did not fall back to GitHub URL: got ${rBadJs.url}`);
  }
  if (rBadSpace.url !== 'https://github.com/org/bad-space') {
    fail(`Malformed GitHub rawUrl (whitespace) did not fall back to GitHub URL: got ${rBadSpace.url}`);
  }
  if (rBadNonGh.url !== 'https://example.org/project') {
    fail(`Malformed non-GitHub rawUrl did not fall back to homepage: got ${rBadNonGh.url}`);
  }
  if (safeHttpUrl(rCred.url) !== '' || safeHttpUrl(rCred.homepage) !== '') {
    fail('Unsafe credential URLs were not stripped by safeHttpUrl at output boundary');
  }
  const csvLines = exportReposAsCsv(regCat, [rCred]).split('\r\n');
  if (!csvLines[1] || !csvLines[1].startsWith('"org/cred-url","github","",')) {
    fail(`exportReposAsCsv did not strip unsafe credential URL: ${csvLines[1]}`);
  }
}

// 14. BCP 47 lang attributes and localized RepoDrawer labels
try {
  const { verifyLangAttributes } = await import('./verify_lang_attrs.mjs');
  await verifyLangAttributes();
} catch (err) {
  fail(err instanceof Error ? err.message : String(err));
}

// 15. Lazy pre-sorted Int32Array cache parity, zero-sort regression, preview isolation & warm latency
{
  const nonQualityModes = ['stars', 'pushed', 'rising', 'created', 'name'];
  const refCompare = (a, b, mode) => {
    if (mode === 'stars') return b.stars - a.stars || b.quality - a.quality;
    if (mode === 'pushed') return a.pushedDays - b.pushedDays || b.stars - a.stars;
    if (mode === 'rising') return b.starsDelta - a.starsDelta || a.pushedDays - b.pushedDays || b.stars - a.stars;
    if (mode === 'created') return b.createdDateNum - a.createdDateNum || b.stars - a.stars;
    if (mode === 'name') return a.fullNameLower < b.fullNameLower ? -1 : a.fullNameLower > b.fullNameLower ? 1 : 0;
    return 0;
  };

  // Preview catalog must never pollute full catalog sort cache
  const previewByName = filterAndSortRepos(stage1Catalog, { ...DEFAULT_FILTERS, sort: 'name' });
  if (previewByName.length === 0 || previewByName.some((r) => r.id >= stage1Catalog.repos.length)) {
    fail('Preview catalog non-quality sort returned invalid records');
  }

  // Narrow queries (M <= 1024) must not build full-catalog Int32Array index
  {
    const freshCatalog = { ...catalog };
    const origTypedSort = Int32Array.prototype.sort;
    let typedSortCalls = 0;
    Int32Array.prototype.sort = function (...args) {
      typedSortCalls++;
      return origTypedSort.apply(this, args);
    };
    try {
      const narrowHits = filterAndSortRepos(freshCatalog, { ...DEFAULT_FILTERS, q: 'geant4', sort: 'name' });
      if (narrowHits.length === 0 || narrowHits.length > 1024) {
        fail(`Expected narrow query for sort-cache threshold test (got ${narrowHits.length})`);
      }
      if (typedSortCalls !== 0) {
        fail(`Narrow query (M=${narrowHits.length}) unexpectedly triggered Int32Array.prototype.sort (${typedSortCalls}x)`);
      }
    } finally {
      Int32Array.prototype.sort = origTypedSort;
    }
  }

  const baseDefault = filterAndSortRepos(catalog, DEFAULT_FILTERS);
  const baseAll = filterAndSortRepos(catalog, { ...DEFAULT_FILTERS, hideArchived: false });
  const baseDomain = filterAndSortRepos(catalog, { ...DEFAULT_FILTERS, domain: meta.domains[0].id });

  const sortSummary = [];
  for (const mode of nonQualityModes) {
    const warmDefault = filterAndSortRepos(catalog, { ...DEFAULT_FILTERS, sort: mode });

    const expectedDefault = baseDefault.slice().sort((a, b) => refCompare(a, b, mode));
    if (
      warmDefault.length !== expectedDefault.length ||
      warmDefault.some((r, idx) => r.id !== expectedDefault[idx].id)
    ) {
      fail(`Sort parity mismatch for DEFAULT_FILTERS sort="${mode}"`);
    }

    const warmAll = filterAndSortRepos(catalog, { ...DEFAULT_FILTERS, hideArchived: false, sort: mode });
    const expectedAll = baseAll.slice().sort((a, b) => refCompare(a, b, mode));
    if (warmAll.length !== expectedAll.length || warmAll.some((r, idx) => r.id !== expectedAll[idx].id)) {
      fail(`Sort parity mismatch for hideArchived=false sort="${mode}"`);
    }

    const warmDomain = filterAndSortRepos(catalog, { ...DEFAULT_FILTERS, domain: meta.domains[0].id, sort: mode });
    const expectedDomain = baseDomain.slice().sort((a, b) => refCompare(a, b, mode));
    if (
      warmDomain.length !== expectedDomain.length ||
      warmDomain.some((r, idx) => r.id !== expectedDomain[idx].id)
    ) {
      fail(`Sort parity mismatch for domain=${meta.domains[0].id} sort="${mode}"`);
    }

    const origArrSort = Array.prototype.sort;
    const origTypedSort = Int32Array.prototype.sort;
    let arrSortCalls = 0;
    let typedSortCalls = 0;
    Array.prototype.sort = function (...args) {
      arrSortCalls++;
      return origArrSort.apply(this, args);
    };
    Int32Array.prototype.sort = function (...args) {
      typedSortCalls++;
      return origTypedSort.apply(this, args);
    };
    const samples = [];
    try {
      for (let iter = 0; iter < 5; iter++) {
        const t0 = performance.now();
        filterAndSortRepos(catalog, { ...DEFAULT_FILTERS, sort: mode });
        samples.push(performance.now() - t0);
      }
    } finally {
      Array.prototype.sort = origArrSort;
      Int32Array.prototype.sort = origTypedSort;
    }

    if (arrSortCalls !== 0 || typedSortCalls !== 0) {
      fail(
        `Warm broad sort="${mode}" invoked sort (Array=${arrSortCalls}, Int32Array=${typedSortCalls}); expected 0`
      );
    }

    samples.sort((a, b) => a - b);
    const medianMs = samples[Math.floor(samples.length / 2)];
    sortSummary.push(`${mode}=${medianMs.toFixed(2)}ms`);
    if (medianMs >= 60) {
      fail(`Warm sort="${mode}" median latency >= 60ms: ${medianMs.toFixed(2)} ms`);
    }
  }
  console.log(`  [sort-cache] parity & 0-sort verified; warm medians: ${sortSummary.join(', ')}`);
}

// 16. Lazy-loaded secondary views regression check
try {
  const { verifyLazyViews } = await import('./verify_lazy_views.mjs');
  verifyLazyViews();
} catch (err) {
  fail(err instanceof Error ? err.message : String(err));
}

if (failures.length > 0) {
  console.error(`\nFAILED: ${failures.length} frontend v2 verification check(s) failed.`);
  process.exit(1);
}

console.log(
  'PASS: multi-platform hydration, flagship lookups, lab GitLabs, HepForge, ASCL, FLUKA, Zenodo, Hugging Face, Beyond GitHub, bilingual search, 16 domains, and latency (<60ms) verified.'
);
