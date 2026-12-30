import type { FilterState, RepoRecord, SortKey } from '../types/catalog';
import type { LoadedCatalog, SearchTextChunk } from './loadCatalog';
import { safeHttpUrl } from './safeUrl';

const SYSTEMS_LANGS = new Set(['rust', 'julia', 'c++', 'c', 'zig', 'fortran']);

const SYNONYM_GROUPS: string[][] = [
  ['hep', 'high energy physics', 'high-energy physics', '高能物理'],
  ['particle physics', '粒子物理'],
  ['collider', '对撞机', 'lhc'],
  ['event generator', '事例产生器', 'monte carlo generator'],
  ['jet', '喷注', 'fastjet'],
  ['detector simulation', '探测器模拟', 'geant4'],
  ['neutrino', '中微子'],
  ['dark matter', '暗物质'],
  ['lattice qcd', '格点qcd', '格点量子色动力学'],
  ['qcd', '量子色动力学'],
  ['feynman diagram', '费曼图'],
  ['nuclear physics', '核物理'],
  ['radiation transport', '辐射输运', 'particle transport'],
  ['dosimetry', '剂量学'],
  ['reactor', '反应堆', 'neutronics', '中子学'],
  ['accelerator', '加速器', 'beam dynamics', '束流动力学'],
  ['synchrotron', '同步辐射'],
  ['astronomy', '天文', '天文学'],
  ['astrophysics', '天体物理'],
  ['cosmology', '宇宙学'],
  ['cmb', 'cosmic microwave background', '宇宙微波背景'],
  ['galaxy', 'galaxies', '星系'],
  ['exoplanet', '系外行星'],
  ['n-body', 'n体', '多体引力'],
  ['radio astronomy', '射电天文'],
  ['gravitational waves', 'gravitational wave', '引力波', 'ligo'],
  ['general relativity', '广义相对论'],
  ['numerical relativity', '数值相对论'],
  ['black hole', '黑洞'],
  ['condensed matter', '凝聚态'],
  ['dft', 'density functional theory', '密度泛函', '第一性原理'],
  ['band structure', '能带', '能带结构'],
  ['superconductivity', '超导'],
  ['topological', '拓扑', 'topological insulator', '拓扑绝缘体'],
  ['tensor network', '张量网络', 'dmrg'],
  ['many-body', '多体', '强关联'],
  ['phonon', '声子'],
  ['spin', '自旋', 'magnetism', '磁性'],
  ['micromagnetics', '微磁学'],
  ['quantum computing', '量子计算'],
  ['quantum circuit', '量子线路'],
  ['qubit', '量子比特'],
  ['quantum error correction', '量子纠错'],
  ['quantum control', '量子控制'],
  ['open quantum system', '开放量子系统', 'lindblad'],
  ['optics', '光学'],
  ['photonics', '光子学'],
  ['laser', '激光'],
  ['fdtd', '时域有限差分'],
  ['ray tracing', '光线追迹'],
  ['cold atoms', '冷原子'],
  ['plasma', '等离子体'],
  ['fusion', '核聚变', 'tokamak', '托卡马克'],
  ['stellarator', '仿星器'],
  ['particle-in-cell', 'pic', '粒子模拟'],
  ['mhd', 'magnetohydrodynamics', '磁流体'],
  ['cfd', 'computational fluid dynamics', '计算流体力学'],
  ['fluid dynamics', '流体力学'],
  ['turbulence', '湍流'],
  ['lattice boltzmann', '格子玻尔兹曼'],
  ['finite element', 'fem', '有限元'],
  ['multiphysics', '多物理场'],
  ['solid mechanics', '固体力学'],
  ['acoustics', '声学'],
  ['heat transfer', '传热'],
  ['geophysics', '地球物理'],
  ['seismology', '地震学'],
  ['climate', '气候'],
  ['ocean model', '海洋模式'],
  ['space physics', '空间物理'],
  ['heliophysics', 'solar physics', '太阳物理'],
  ['statistical mechanics', '统计力学', '统计物理'],
  ['ising', '伊辛模型'],
  ['monte carlo', '蒙特卡洛'],
  ['chaos', '混沌', 'nonlinear dynamics', '非线性动力学'],
  ['complex systems', '复杂系统'],
  ['pinn', 'physics-informed', '物理信息神经网络'],
  ['neural operator', '神经算子', 'fno'],
  ['scientific machine learning', 'sciml', '科学机器学习'],
  ['differentiable physics', '可微物理'],
  ['data acquisition', 'daq', '数据采集'],
  ['experiment control', '实验控制'],
  ['neutron scattering', '中子散射'],
  ['x-ray', 'x射线'],
  ['spectroscopy', '光谱'],
  ['physics education', '物理教育', 'physics simulation', '物理仿真'],
  ['electromagnetism', '电磁学', 'maxwell'],
  ['quantum mechanics', '量子力学'],
  ['classical mechanics', '经典力学'],
  ['thermodynamics', '热力学'],
  ['root', 'cern root'],
  ['hdf5', 'nexus'],
  ['molecular dynamics', '分子动力学'],
  ['quantum field theory', '量子场论'],
  ['string theory', '弦论', '弦理论'],
  ['relativity', '相对论'],
  ['gravity', 'gravitation', '引力'],
  ['cosmic ray', 'cosmic rays', '宇宙线', '宇宙射线'],
  ['gamma-ray', 'gamma ray', '伽马射线', 'γ射线'],
  ['pulsar', '脉冲星'],
  ['neutron star', '中子星'],
  ['supernova', 'supernovae', '超新星'],
  ['gravitational lensing', 'weak lensing', 'strong lensing', '引力透镜'],
  ['dark energy', '暗能量'],
  ['stellar evolution', '恒星演化'],
  ['radiative transfer', '辐射转移'],
  ['spectral method', 'spectral methods', '谱方法'],
  ['navier-stokes', 'navier stokes', '纳维-斯托克斯', 'ns方程'],
  ['sph', 'smoothed particle hydrodynamics', '光滑粒子流体动力学'],
  ['soft matter', '软物质'],
  ['active matter', '活性物质'],
  ['granular', '颗粒物质'],
  ['dmft', 'dynamical mean-field', 'dynamical mean field', '动力学平均场'],
  ['quantum monte carlo', 'qmc', '量子蒙特卡洛'],
  ['quantum optics', '量子光学'],
  ['nonlinear optics', '非线性光学'],
  ['ultrafast', '超快'],
  ['metamaterial', 'metamaterials', '超材料'],
  ['metasurface', 'metasurfaces', '超表面'],
  ['plasmonics', 'plasmonic', '等离激元'],
  ['nanophotonics', '纳米光子学'],
  ['waveguide', '波导'],
  ['holography', '全息'],
  ['semiconductor', '半导体'],
  ['graphene', '石墨烯'],
  ['quantum dot', 'quantum dots', '量子点'],
  ['electronic structure', '电子结构'],
  ['crystallography', '晶体学'],
  ['quantum chemistry', '量子化学'],
  ['trapped ion', 'trapped ions', 'ion trap', '离子阱'],
  ['quantum annealing', '量子退火'],
  ['quantum key distribution', 'qkd', '量子密钥分发'],
  ['quantum simulation', '量子模拟'],
  ['quantum information', '量子信息'],
  ['quantum sensing', '量子传感'],
  ['atomic physics', '原子物理'],
  ['biophysics', '生物物理'],
  ['medical physics', '医学物理'],
  ['nmr', 'nuclear magnetic resonance', '核磁共振'],
  ['wakefield', '尾场'],
  ['free electron laser', 'xfel', '自由电子激光'],
  ['magnetosphere', '磁层'],
  ['ionosphere', '电离层'],
  ['earthquake', '地震'],
  ['weather', 'numerical weather prediction', '天气', '数值天气预报'],
  ['higgs', '希格斯'],
  ['muon', 'muons', '缪子', 'μ子'],
  ['symbolic computation', 'computer algebra', '符号计算'],
];

/**
 * Short acronyms that sit inside unrelated words ("ising" in denoising, "pic" in spectroscopic,
 * "ligo" in oligomer) only count where they stand at a word edge. start: no letter or digit before
 * the hit; end: none after it; either: one of the two (dd4hep, juliahep); both: a whole word.
 */
type Boundary = 'start' | 'end' | 'either' | 'both';
const TERM_BOUNDARY = new Map<string, Boundary>([
  ['ising', 'start'],
  ['pinn', 'start'],
  ['ligo', 'both'],
  ['daq', 'start'],
  ['pic', 'both'],
  ['sph', 'both'],
  ['fem', 'end'],
  ['hep', 'either'],
  ['nmr', 'either'],
  ['qmc', 'either'],
]);

function isWordCode(c: number): boolean {
  return (c >= 97 && c <= 122) || (c >= 48 && c <= 57) || (c >= 65 && c <= 90);
}

/** Whether a hit of length len at pos in text sits at the word edges the boundary asks for */
function edgeOk(text: string, pos: number, len: number, boundary: Boundary): boolean {
  const startOk = pos === 0 || !isWordCode(text.charCodeAt(pos - 1));
  const end = pos + len;
  const endOk = end >= text.length || !isWordCode(text.charCodeAt(end));
  if (boundary === 'start') return startOk;
  if (boundary === 'end') return endOk;
  if (boundary === 'either') return startOk || endOk;
  return startOk && endOk;
}

/** First index of needle in text within [from, to) that passes its boundary, or -1 */
function findTerm(text: string, needle: string, from: number, to: number, boundary: Boundary | undefined): number {
  let pos = text.indexOf(needle, from);
  while (pos !== -1 && pos + needle.length <= to) {
    if (boundary === undefined || edgeOk(text, pos, needle.length, boundary)) return pos;
    pos = text.indexOf(needle, pos + 1);
  }
  return -1;
}

/** Substring test that honours a term's boundary rule */
function containsTerm(text: string, needle: string): boolean {
  return findTerm(text, needle, 0, text.length, TERM_BOUNDARY.get(needle)) !== -1;
}

/** Language names match a query word only as whole words: "fusion" is not ColdFusion */
function wholeWordIn(label: string, needle: string): boolean {
  return findTerm(label, needle, 0, label.length, 'both') !== -1;
}

const SYNONYM_MAP = new Map<string, string[]>();
for (const group of SYNONYM_GROUPS) {
  for (const term of group) {
    const existing = SYNONYM_MAP.get(term) || [];
    for (const peer of group) {
      if (peer !== term && !existing.includes(peer)) existing.push(peer);
    }
    SYNONYM_MAP.set(term, existing);
  }
}

interface ParsedQuery {
  termGroups: string[][];
  negTerms: string[];
  opLang: string;
  opLicense: string;
  opPlatform: string;
  opDomainBit: number;
  opDomainImpossible: boolean;
  starsMin: number;
  starsMax: number;
  excludeArchivedOp: boolean;
}

function parseSearchQuery(rawQ: string, catalog: LoadedCatalog): ParsedQuery {
  const parsed: ParsedQuery = {
    termGroups: [],
    negTerms: [],
    opLang: '',
    opLicense: '',
    opPlatform: '',
    opDomainBit: 0,
    opDomainImpossible: false,
    starsMin: -1,
    starsMax: Infinity,
    excludeArchivedOp: false,
  };
  const trimmed = rawQ.trim();
  if (!trimmed) return parsed;

  const tokens: string[] = [];
  const tokenRe = /"([^"]+)"|(\S+)/g;
  let m: RegExpExecArray | null;
  while ((m = tokenRe.exec(trimmed)) !== null) {
    const val = (m[1] ?? m[2] ?? '').trim().toLowerCase();
    if (val) tokens.push(val);
  }

  for (const tok of tokens) {
    if (tok === '-archived' || tok === 'is:unarchived') {
      parsed.excludeArchivedOp = true;
      continue;
    }
    const colonIdx = tok.indexOf(':');
    if (colonIdx > 0 && !tok.startsWith('-')) {
      const op = tok.slice(0, colonIdx);
      const val = tok.slice(colonIdx + 1);
      if (val) {
        if (op === 'lang' || op === 'language') {
          parsed.opLang = val === 'cpp' ? 'c++' : val === 'js' ? 'javascript' : val === 'ts' ? 'typescript' : val;
          continue;
        }
        if (op === 'license' || op === 'lic') {
          parsed.opLicense = val;
          continue;
        }
        if (op === 'platform' || op === 'plat') {
          parsed.opPlatform = val;
          continue;
        }
        if (op === 'domain' || op === 'dom') {
          let domIdx = catalog.domainIdxById[val];
          if (domIdx === undefined) {
            const found = catalog.meta.domains.find(
              (d) => d.id.includes(val) || d.name_en.toLowerCase().includes(val) || d.name_zh.toLowerCase().includes(val),
            );
            if (found) domIdx = catalog.domainIdxById[found.id];
          }
          if (domIdx !== undefined) {
            parsed.opDomainBit = 1 << domIdx;
          } else {
            parsed.opDomainImpossible = true;
          }
          continue;
        }
        if (op === 'stars' || op === 'star') {
          const sm = /^(>=|<=|>|<)?(\d+)$/.exec(val);
          if (sm) {
            const cmp = sm[1] || '>=';
            const n = Number(sm[2]);
            if (cmp === '>') parsed.starsMin = Math.max(parsed.starsMin, n + 1);
            else if (cmp === '>=') parsed.starsMin = Math.max(parsed.starsMin, n);
            else if (cmp === '<') parsed.starsMax = Math.min(parsed.starsMax, n - 1);
            else if (cmp === '<=') parsed.starsMax = Math.min(parsed.starsMax, n);
            continue;
          }
        }
      }
    }

    if (tok.startsWith('-') && tok.length > 1) {
      parsed.negTerms.push(tok.slice(1));
      continue;
    }

    const syns = SYNONYM_MAP.get(tok);
    parsed.termGroups.push(syns ? [tok, ...syns] : [tok]);
  }

  return parsed;
}

export const DEFAULT_FILTERS: FilterState = {
  q: '',
  domain: '',
  sub: '',
  platform: '',
  preset: 'all',
  lang: '',
  stars: 'all',
  freshness: 'all',
  hideArchived: true,
  source: '',
  license: '',
  sort: 'quality',
  viewMode: 'list',
  page: 1,
  pageSize: 30,
};

interface CompiledTermGroup {
  /** Variants left after dropping any that contain a shorter variant */
  minimal: string[];
  textHit: Uint8Array;
  domBits: number;
  subHit: Uint8Array;
  anySub: boolean;
  platHit: Uint8Array;
  anyPlat: boolean;
  srcBits: number;
  langHit: Uint8Array;
  anyLang: boolean;
  /** False when no field, subfield, platform, registry or language label matched: only textHit counts */
  anyLabel: boolean;
}

/** Sets out[id] = 1 for every record whose own text contains needle: one native scan per chunk. */
function markTextHits(chunks: SearchTextChunk[], needle: string, out: Uint8Array): void {
  const wideNeedle = /[^\u0000-\u00ff]/.test(needle);
  const boundary = TERM_BOUNDARY.get(needle);
  for (let c = 0; c < chunks.length; c++) {
    const { text, starts, ids, wide } = chunks[c];
    if (wideNeedle && !wide) continue;
    const last = starts.length - 1;
    let pos = text.indexOf(needle);
    while (pos !== -1) {
      if (boundary !== undefined && !edgeOk(text, pos, needle.length, boundary)) {
        pos = text.indexOf(needle, pos + 1);
        continue;
      }
      let lo = 0;
      let hi = last;
      while (lo < hi) {
        const mid = (lo + hi + 1) >> 1;
        if (starts[mid] <= pos) lo = mid;
        else hi = mid - 1;
      }
      out[ids[lo]] = 1;
      if (lo === last) break;
      pos = text.indexOf(needle, starts[lo + 1]);
    }
  }
}

/** Record id's own text, as a slice of its chunk (no copy in V8). */
function recordTextOf(catalog: LoadedCatalog, id: number): string {
  const loc = catalog.searchTextLoc;
  const chunk = catalog.searchText[loc.chunk[id]];
  const k = loc.slot[id];
  const from = chunk.starts[k];
  const to = k + 1 < chunk.starts.length ? chunk.starts[k + 1] - 1 : chunk.text.length;
  // A slice keeps indexOf from running past this record into the rest of the chunk
  return chunk.text.slice(from, to);
}

function anyVariantIn(label: string, variants: string[]): boolean {
  for (let v = 0; v < variants.length; v++) {
    if (containsTerm(label, variants[v])) return true;
  }
  return false;
}

// Narrow to candidate records once they are under 1/6 of the catalog: per-record tests beat a full scan there
const NARROW_SCAN_RATIO = 6;

const SORT_CACHE_THRESHOLD = 1024;
type CachedSortKey = Exclude<SortKey, 'quality'>;
const sortOrderCache = new WeakMap<LoadedCatalog, Partial<Record<CachedSortKey, Int32Array>>>();
let sortMaskScratch = new Uint8Array(0);
function getSortMaskBuffer(len: number): Uint8Array {
  if (sortMaskScratch.length < len) sortMaskScratch = new Uint8Array(len);
  return sortMaskScratch;
}

function compareRecords(a: RepoRecord, b: RepoRecord, sort: CachedSortKey): number {
  if (sort === 'stars') {
    return b.stars - a.stars || b.quality - a.quality;
  }
  if (sort === 'pushed') {
    return a.pushedDays - b.pushedDays || b.stars - a.stars;
  }
  if (sort === 'rising') {
    return b.starsDelta - a.starsDelta || a.pushedDays - b.pushedDays || b.stars - a.stars;
  }
  if (sort === 'created') {
    return b.createdDateNum - a.createdDateNum || b.stars - a.stars;
  }
  if (sort === 'name') {
    // Plain code-unit order: localeCompare costs ~100+ ms on large catalogs
    return a.fullNameLower < b.fullNameLower ? -1 : a.fullNameLower > b.fullNameLower ? 1 : 0;
  }
  return 0;
}

function getSortedOrder(catalog: LoadedCatalog, sort: CachedSortKey): Int32Array {
  let byMode = sortOrderCache.get(catalog);
  const cached = byMode?.[sort];
  if (cached) return cached;
  const list = catalog.repos;
  const order = new Int32Array(list.length);
  for (let i = 0; i < list.length; i++) order[i] = i;
  order.sort((a, b) => compareRecords(list[a], list[b], sort) || a - b);
  if (!byMode) {
    byMode = {};
    sortOrderCache.set(catalog, byMode);
  }
  byMode[sort] = order;
  return order;
}

function emitSortedFromIds(catalog: LoadedCatalog, ids: Int32Array, count: number, sort: CachedSortKey): RepoRecord[] {
  const list = catalog.repos;
  const order = getSortedOrder(catalog, sort);
  const out: RepoRecord[] = new Array(count);
  if (count === list.length) {
    for (let i = 0; i < order.length; i++) out[i] = list[order[i]];
    return out;
  }
  const mask = getSortMaskBuffer(list.length);
  mask.fill(0, 0, list.length);
  for (let i = 0; i < count; i++) mask[ids[i]] = 1;
  for (let i = 0, k = 0; i < order.length; i++) {
    const id = order[i];
    if (mask[id]) out[k++] = list[id];
  }
  return out;
}

function sortWithCachedOrder(catalog: LoadedCatalog, out: RepoRecord[], sort: CachedSortKey): RepoRecord[] {
  const list = catalog.repos;
  const order = getSortedOrder(catalog, sort);
  if (out.length === list.length) {
    for (let i = 0; i < order.length; i++) out[i] = list[order[i]];
    return out;
  }
  const mask = getSortMaskBuffer(list.length);
  mask.fill(0, 0, list.length);
  for (let i = 0; i < out.length; i++) mask[out[i].id] = 1;
  for (let i = 0, k = 0; i < order.length; i++) {
    const id = order[i];
    if (mask[id]) out[k++] = list[id];
  }
  return out;
}

let candidateScratch = new Int32Array(0);
function getCandidateBuffer(len: number): Int32Array {
  if (candidateScratch.length < len) candidateScratch = new Int32Array(len);
  return candidateScratch;
}

function collectMetadataCandidates(
  list: RepoRecord[],
  buf: Int32Array,
  excludeArchived: boolean,
  hasOtherMetaFilter: boolean,
  domBit: number,
  opDomainBit: number,
  subIdx: number | undefined,
  platIdx: number | undefined,
  opPlatIdx: number | undefined,
  srcBit: number,
  langFilterIdx: number,
  langFilterStr: string,
  opLang: string,
  licFilter: string,
  opLicense: string,
  hasStarOp: boolean,
  starsMin: number,
  starsMax: number,
  preset: FilterState['preset'],
  starsBucket: FilterState['stars'],
  maxPushed: number,
): number {
  let n = 0;
  if (!hasOtherMetaFilter) {
    for (let i = 0; i < list.length; i++) {
      if (!list[i].isArchived) buf[n++] = i;
    }
    return n;
  }
  for (let i = 0; i < list.length; i++) {
    const r = list[i];
    if (excludeArchived && r.isArchived) continue;
    if (domBit && (r.domMask & domBit) === 0) continue;
    if (opDomainBit && (r.domMask & opDomainBit) === 0) continue;
    if (subIdx !== undefined && !r.subIdxs.includes(subIdx)) continue;
    if (platIdx !== undefined && r.platformIdx !== platIdx) continue;
    if (opPlatIdx !== undefined && r.platformIdx !== opPlatIdx) continue;
    if (srcBit && (r.srcMask & srcBit) === 0) continue;
    if (langFilterIdx >= 0 && r.langIdx !== langFilterIdx) continue;
    if (langFilterStr && r.langLower !== langFilterStr) continue;
    if (opLang && (opLang.length < 3 ? r.langLower !== opLang : !r.langLower.includes(opLang))) continue;
    if (licFilter && r.licenseLower !== licFilter) continue;
    if (opLicense && r.licenseLower !== opLicense && !r.licenseLower.includes(opLicense)) continue;
    if (hasStarOp && (r.stars < starsMin || r.stars > starsMax)) continue;
    if (preset !== 'all') {
      switch (preset) {
        case 'beyond-github':
          if (!r.isNonGithub) continue;
          break;
        case 'niche':
          if (!r.isNicheGem) continue;
          break;
        case 'new':
          if (!r.isNew) continue;
          break;
        case 'active90':
          if (r.pushedDays > 90 || r.isArchived) continue;
          break;
        case 'joss':
          if (!r.isJoss) continue;
          break;
        case 'systems':
          if (!SYSTEMS_LANGS.has(r.langLower)) continue;
          break;
        case 'awesome':
          if (!r.isAwesome) continue;
          break;
      }
    }
    if (starsBucket !== 'all') {
      switch (starsBucket) {
        case '500+':
          if (r.stars < 500) continue;
          break;
        case '100-499':
          if (r.stars < 100 || r.stars > 499) continue;
          break;
        case '20-99':
          if (r.stars < 20 || r.stars > 99) continue;
          break;
        case '1-19':
          if (r.stars < 1 || r.stars > 19) continue;
          break;
      }
    }
    if (r.pushedDays > maxPushed) continue;
    buf[n++] = r.id;
  }
  return n;
}

/** A record matches a term group through a label (field, subfield, platform, registry, language) or its text. */
function groupMatches(cg: CompiledTermGroup, r: RepoRecord): boolean {
  if (cg.textHit[r.id] === 1) return true;
  if (cg.domBits !== 0 && (cg.domBits & (r.domMask !== 0 ? r.domMask : 1 << r.primaryDomIdx)) !== 0) return true;
  if (cg.anyPlat && cg.platHit[r.platformIdx] === 1) return true;
  if (cg.srcBits !== 0 && (cg.srcBits & r.srcMask) !== 0) return true;
  if (cg.anyLang && cg.langHit[r.langIdx] === 1) return true;
  if (cg.anySub) {
    for (let k = 0; k < r.subIdxs.length; k++) {
      if (cg.subHit[r.subIdxs[k]] === 1) return true;
    }
  }
  return false;
}

function compileTermGroup(
  variants: string[],
  catalog: LoadedCatalog,
  candidates: Int32Array | null,
): CompiledTermGroup {
  const labels = catalog.searchLabels;
  // A variant that contains another variant only matches records the shorter one already matches
  // (only when the shorter one has no boundary rule, since its hit inside v may not count)
  const minimal = variants.filter(
    (v, i) => !variants.some((u, j) => j !== i && u !== v && !TERM_BOUNDARY.has(u) && v.includes(u)),
  );
  const textHit = new Uint8Array(catalog.repos.length);
  if (candidates === null) {
    for (const v of minimal) markTextHits(catalog.searchText, v, textHit);
  } else if (minimal.length === 1) {
    const needle = minimal[0];
    const isWide = /[^\u0000-\u00ff]/.test(needle);
    const boundary = TERM_BOUNDARY.get(needle);
    const chunks = catalog.searchText;
    const locChunk = catalog.searchTextLoc.chunk;
    const locSlot = catalog.searchTextLoc.slot;
    if (boundary === undefined) {
      for (let c = 0; c < candidates.length; c++) {
        const id = candidates[c];
        const chunk = chunks[locChunk[id]];
        if (isWide && !chunk.wide) continue;
        const k = locSlot[id];
        const end = k + 1 < chunk.starts.length ? chunk.starts[k + 1] - 1 : chunk.text.length;
        if (chunk.text.slice(chunk.starts[k], end).includes(needle)) textHit[id] = 1;
      }
    } else {
      for (let c = 0; c < candidates.length; c++) {
        const id = candidates[c];
        const chunk = chunks[locChunk[id]];
        if (isWide && !chunk.wide) continue;
        const k = locSlot[id];
        const end = k + 1 < chunk.starts.length ? chunk.starts[k + 1] - 1 : chunk.text.length;
        const text = chunk.text.slice(chunk.starts[k], end);
        if (findTerm(text, needle, 0, text.length, boundary) !== -1) textHit[id] = 1;
      }
    }
  } else {
    const isWide = minimal.map((v) => /[^\u0000-\u00ff]/.test(v));
    const boundaries = minimal.map((v) => TERM_BOUNDARY.get(v));
    const chunks = catalog.searchText;
    const locChunk = catalog.searchTextLoc.chunk;
    const locSlot = catalog.searchTextLoc.slot;
    for (let c = 0; c < candidates.length; c++) {
      const id = candidates[c];
      const chunk = chunks[locChunk[id]];
      const k = locSlot[id];
      const end = k + 1 < chunk.starts.length ? chunk.starts[k + 1] - 1 : chunk.text.length;
      const text = chunk.text.slice(chunk.starts[k], end);
      for (let v = 0; v < minimal.length; v++) {
        if (isWide[v] && !chunk.wide) continue;
        const b = boundaries[v];
        if (b === undefined ? text.includes(minimal[v]) : findTerm(text, minimal[v], 0, text.length, b) !== -1) {
          textHit[id] = 1;
          break;
        }
      }
    }
  }
  let domBits = 0;
  for (let i = 0; i < labels.domains.length; i++) {
    if (anyVariantIn(labels.domains[i], variants)) domBits |= 1 << i;
  }
  const subHit = new Uint8Array(labels.subs.length);
  let anySub = false;
  for (let i = 0; i < labels.subs.length; i++) {
    if (anyVariantIn(labels.subs[i], variants)) {
      subHit[i] = 1;
      anySub = true;
    }
  }
  const platHit = new Uint8Array(labels.platforms.length);
  let anyPlat = false;
  for (let i = 0; i < labels.platforms.length; i++) {
    if (anyVariantIn(labels.platforms[i], variants)) {
      platHit[i] = 1;
      anyPlat = true;
    }
  }
  let srcBits = 0;
  for (let i = 0; i < labels.registrySources.length; i++) {
    const entry = labels.registrySources[i];
    if (anyVariantIn(entry.token, variants)) srcBits |= entry.bit;
  }
  const langHit = new Uint8Array(labels.langs.length);
  let anyLang = false;
  for (let i = 0; i < labels.langs.length; i++) {
    const l = labels.langs[i];
    for (let v = 0; v < variants.length; v++) {
      if (wholeWordIn(l, variants[v])) {
        langHit[i] = 1;
        anyLang = true;
        break;
      }
    }
  }
  const anyLabel = domBits !== 0 || anySub || srcBits !== 0 || anyPlat || anyLang;
  return { minimal, textHit, domBits, subHit, anySub, platHit, anyPlat, srcBits, langHit, anyLang, anyLabel };
}

export function filterAndSortRepos(catalog: LoadedCatalog, filters: FilterState): RepoRecord[] {
  const pq = parseSearchQuery(filters.q, catalog);
  if (pq.opDomainImpossible) return [];

  const domIdx = filters.domain ? catalog.domainIdxById[filters.domain] : undefined;
  const domBit = domIdx !== undefined ? 1 << domIdx : 0;

  const subIdx = filters.sub ? catalog.subIdxById[filters.sub] : undefined;

  let platIdx: number | undefined;
  if (filters.platform) {
    platIdx = catalog.platformIdxById[filters.platform];
    if (platIdx === undefined) return [];
  }

  let opPlatIdx: number | undefined;
  if (pq.opPlatform) {
    opPlatIdx = catalog.platformIdxById[pq.opPlatform];
    if (opPlatIdx === undefined) {
      const matchedPlat = catalog.platforms.find((p) => p.id.includes(pq.opPlatform));
      if (matchedPlat) opPlatIdx = catalog.platformIdxById[matchedPlat.id];
      else return [];
    }
  }

  const srcIdx = filters.source ? catalog.sourceIdxById[filters.source] : undefined;
  const srcBit = srcIdx !== undefined ? 1 << srcIdx : 0;

  const langFilter = filters.lang ? filters.lang.toLowerCase() : '';
  let langFilterIdx = -1;
  let langFilterStr = '';
  if (langFilter) {
    const langs = catalog.searchLabels.langs;
    const idx = langs.indexOf(langFilter);
    if (idx === -1) {
      if (langFilter !== 'other') return [];
      langFilterStr = langFilter;
    } else if (langFilter !== 'other' && langs.lastIndexOf(langFilter) === idx) {
      langFilterIdx = idx;
    } else {
      langFilterStr = langFilter;
    }
  }
  const licFilter = filters.license ? filters.license.toLowerCase() : '';

  const out: RepoRecord[] = [];
  const list = catalog.repos;
  const termGroupCount = pq.termGroups.length;
  const negCount = pq.negTerms.length;
  const hasStarOp = pq.starsMin >= 0 || pq.starsMax < Infinity;
  const excludeArchived = filters.hideArchived || pq.excludeArchivedOp;
  const hasOtherMetaFilter =
    domBit !== 0 ||
    pq.opDomainBit !== 0 ||
    subIdx !== undefined ||
    platIdx !== undefined ||
    opPlatIdx !== undefined ||
    srcBit !== 0 ||
    langFilter !== '' ||
    pq.opLang !== '' ||
    licFilter !== '' ||
    pq.opLicense !== '' ||
    hasStarOp ||
    filters.preset !== 'all' ||
    filters.stars !== 'all' ||
    filters.freshness !== 'all';
  const hasMetaFilter = excludeArchived || hasOtherMetaFilter;

  const compiled: CompiledTermGroup[] = [];
  const preset = filters.preset;
  const starsBucket = filters.stars;
  const freshness = filters.freshness;
  const maxPushed =
    freshness === '30d' ? 30 : freshness === '180d' ? 180 : freshness === '365d' ? 365 : Infinity;

  if (termGroupCount === 0 && negCount === 0) {
    if (!hasMetaFilter) {
      if (filters.sort !== 'quality' && list.length > SORT_CACHE_THRESHOLD) {
        const order = getSortedOrder(catalog, filters.sort);
        const sorted: RepoRecord[] = new Array(list.length);
        for (let i = 0; i < order.length; i++) sorted[i] = list[order[i]];
        return sorted;
      }
      for (let i = 0; i < list.length; i++) out.push(list[i]);
    } else {
      const buf = getCandidateBuffer(list.length);
      const n = collectMetadataCandidates(
        list, buf, excludeArchived, hasOtherMetaFilter, domBit, pq.opDomainBit, subIdx, platIdx, opPlatIdx, srcBit,
        langFilterIdx, langFilterStr, pq.opLang, licFilter, pq.opLicense, hasStarOp, pq.starsMin, pq.starsMax,
        preset, starsBucket, maxPushed,
      );
      if (filters.sort !== 'quality' && n > SORT_CACHE_THRESHOLD) {
        return emitSortedFromIds(catalog, buf, n, filters.sort);
      }
      for (let i = 0; i < n; i++) out.push(list[buf[i]]);
    }
  } else {
    let candidates: Int32Array | null = null;
    const deferredArchiveOnly = excludeArchived && !hasOtherMetaFilter;
    if (hasOtherMetaFilter) {
      const buf = getCandidateBuffer(list.length);
      const n = collectMetadataCandidates(
        list, buf, excludeArchived, hasOtherMetaFilter, domBit, pq.opDomainBit, subIdx, platIdx, opPlatIdx, srcBit,
        langFilterIdx, langFilterStr, pq.opLang, licFilter, pq.opLicense, hasStarOp, pq.starsMin, pq.starsMax,
        preset, starsBucket, maxPushed,
      );
      if (n === 0) return [];
      candidates = buf.subarray(0, n);
    } else if (deferredArchiveOnly) {
      let anyActive = false;
      for (let i = 0; i < list.length; i++) {
        if (!list[i].isArchived) {
          anyActive = true;
          break;
        }
      }
      if (!anyActive) return [];
    }

    for (let g = 0; g < termGroupCount; g++) {
      const narrow = candidates !== null && candidates.length * NARROW_SCAN_RATIO < list.length;
      const cg = compileTermGroup(pq.termGroups[g], catalog, narrow ? candidates : null);
      compiled.push(cg);
      if (candidates === null) {
        const buf = getCandidateBuffer(list.length);
        let n = 0;
        if (!cg.anyLabel) {
          const hit = cg.textHit;
          if (deferredArchiveOnly) {
            for (let id = 0; id < hit.length; id++) {
              if (hit[id] === 1 && !list[id].isArchived) buf[n++] = id;
            }
          } else {
            for (let id = 0; id < hit.length; id++) {
              if (hit[id] === 1) buf[n++] = id;
            }
          }
        } else if (deferredArchiveOnly) {
          for (let i = 0; i < list.length; i++) {
            const r = list[i];
            if (!r.isArchived && groupMatches(cg, r)) buf[n++] = r.id;
          }
        } else {
          for (let i = 0; i < list.length; i++) {
            if (groupMatches(cg, list[i])) buf[n++] = list[i].id;
          }
        }
        if (n === 0) return [];
        candidates = buf.subarray(0, n);
      } else {
        let n = 0;
        if (!cg.anyLabel) {
          const hit = cg.textHit;
          for (let c = 0; c < candidates.length; c++) {
            const id = candidates[c];
            if (hit[id] === 1) candidates[n++] = id;
          }
        } else {
          for (let c = 0; c < candidates.length; c++) {
            const id = candidates[c];
            if (groupMatches(cg, list[id])) candidates[n++] = id;
          }
        }
        if (n === 0) return [];
        candidates = candidates.subarray(0, n);
      }
    }

    if (negCount > 0) {
      if (candidates !== null && candidates.length * NARROW_SCAN_RATIO < list.length) {
        const negBounds = pq.negTerms.map((v) => TERM_BOUNDARY.get(v));
        let n = 0;
        for (let c = 0; c < candidates.length; c++) {
          const id = candidates[c];
          const text = recordTextOf(catalog, id);
          let excluded = false;
          for (let k = 0; k < negCount; k++) {
            const neg = pq.negTerms[k];
            const b = negBounds[k];
            if (b === undefined ? text.includes(neg) : findTerm(text, neg, 0, text.length, b) !== -1) {
              excluded = true;
              break;
            }
          }
          if (!excluded) candidates[n++] = id;
        }
        if (n === 0) return [];
        candidates = candidates.subarray(0, n);
      } else {
        const negHit = new Uint8Array(list.length);
        for (const neg of pq.negTerms) markTextHits(catalog.searchText, neg, negHit);
        if (candidates !== null) {
          let n = 0;
          for (let c = 0; c < candidates.length; c++) {
            const id = candidates[c];
            if (negHit[id] !== 1) candidates[n++] = id;
          }
          if (n === 0) return [];
          candidates = candidates.subarray(0, n);
        } else if (deferredArchiveOnly) {
          for (let i = 0; i < list.length; i++) {
            const r = list[i];
            if (negHit[r.id] !== 1 && !r.isArchived) out.push(r);
          }
        } else {
          for (let i = 0; i < list.length; i++) {
            const r = list[i];
            if (negHit[r.id] !== 1) out.push(r);
          }
        }
      }
    }

    if (candidates !== null) {
      for (let c = 0; c < candidates.length; c++) {
        out.push(list[candidates[c]]);
      }
    }
  }

  // Sort
  if (filters.sort === 'quality') {
    if (termGroupCount === 0) {
      // Already pre-sorted by quality desc
      return out;
    }
    // Precompute relevance boost once per match (O(M)) for instant sorting on 20k+ catalogs
    const primaryTerms = pq.termGroups.map((g) => g[0]);
    const qJoined = primaryTerms.join(' ');
    const slashQ = `/${qJoined}`;
    const boost = new Uint8Array(list.length);
    for (let i = 0; i < out.length; i++) {
      const r = out[i];
      let b = 0;
      // Names with spaces are paper or record titles (Zenodo, swMATH): a hit there is not a name hit
      const titleLike = r.fullNameLower.includes(' ');
      if (r.fullNameLower === qJoined || r.fullNameLower.endsWith(slashQ)) {
        // A generic word ("cfd") names many abandoned repos: only established ones take the top slot
        if (r.quality >= 50) b += 60;
      } else if (!titleLike && r.fullNameLower.includes(qJoined)) {
        b += 40;
      }
      let nameHits = 0;
      let directAll = true;
      // Synonyms count as direct hits: a LIGO tool described as "gravitational wave" ranks for 引力波
      for (let t = 0; t < termGroupCount; t++) {
        const cg = compiled[t];
        let inName = false;
        for (let v = 0; v < cg.minimal.length && !titleLike; v++) {
          if (containsTerm(r.fullNameLower, cg.minimal[v])) {
            inName = true;
            break;
          }
        }
        if (inName) {
          nameHits++;
        } else if (cg.textHit[r.id] !== 1 && cg.langHit[r.langIdx] !== 1) {
          directAll = false;
        }
      }
      b += nameHits > 3 ? 30 : nameHits * 10;
      if (directAll) b += 15;
      if (r.id >= 0 && r.id < boost.length) {
        boost[r.id] = b;
      }
    }
    out.sort((a, b) => {
      const diff = boost[b.id] - boost[a.id];
      if (diff !== 0) return diff;
      return b.quality - a.quality || b.stars - a.stars;
    });
  } else {
    const sort = filters.sort;
    if (out.length > SORT_CACHE_THRESHOLD) {
      return sortWithCachedOrder(catalog, out, sort);
    }
    out.sort((a, b) => compareRecords(a, b, sort));
  }

  return out;
}

// Build posting lists lazily. Most users never open the related-repos drawer, and a
// preview catalog must not contribute candidates to the full catalog.
interface RelatedIndex {
  domains: number[][];
  subs: number[][];
}
const relatedIndexes = new WeakMap<LoadedCatalog, RelatedIndex>();

function getRelatedIndex(catalog: LoadedCatalog): RelatedIndex {
  const cached = relatedIndexes.get(catalog);
  if (cached) return cached;
  const domains: number[][] = [];
  const subs: number[][] = [];
  for (let idx = 0; idx < catalog.repos.length; idx++) {
    const r = catalog.repos[idx];
    (domains[r.primaryDomIdx] ??= []).push(idx);
    for (const sub of r.subIdxs) {
      (subs[sub] ??= []).push(idx);
    }
  }
  const index = { domains, subs };
  relatedIndexes.set(catalog, index);
  return index;
}

export function findSimilarRepos(catalog: LoadedCatalog, target: RepoRecord, limit = 6): RepoRecord[] {
  if (!Number.isFinite(limit) || limit < 1) return [];
  limit = Math.floor(limit);

  const repos = catalog.repos;
  const { domains, subs } = getRelatedIndex(catalog);
  const overlap = new Uint8Array(repos.length);
  const subCandidates: number[] = [];

  for (const sub of new Set(target.subIdxs)) {
    const bucket = subs[sub];
    if (!bucket) continue;
    for (let i = 0; i < bucket.length; i++) {
      const idx = bucket[i];
      if (overlap[idx]++ === 0) subCandidates.push(idx);
    }
  }

  const top: { repo: RepoRecord; sim: number; idx: number }[] = [];
  const insertTop = (repo: RepoRecord, sim: number, idx: number) => {
    if (top.length === limit) {
      const tail = top[limit - 1];
      if (sim < tail.sim || (sim === tail.sim && idx >= tail.idx)) return;
    }
    let at = top.length;
    while (at > 0 && (sim > top[at - 1].sim || (sim === top[at - 1].sim && idx < top[at - 1].idx))) {
      at--;
    }
    if (at >= limit) return;
    top.splice(at, 0, { repo, sim, idx });
    if (top.length > limit) top.pop();
  };

  for (let i = 0; i < subCandidates.length; i++) {
    const idx = subCandidates[i];
    const r = repos[idx];
    if (r.id === target.id) continue;
    const baseSim = (r.primaryDomIdx === target.primaryDomIdx ? 3 : 0) + overlap[idx] * 4;
    if (top.length === limit && baseSim * 10 + 10 < top[limit - 1].sim) continue;
    const score = baseSim * 10 + Math.min(10, Math.log10(r.stars + 1) * 2);
    insertTop(r, score, idx);
  }

  // Maximum possible domain-only score is 3 * 10 + 10 = 40.
  if (top.length < limit || top[limit - 1].sim <= 40) {
    const domBucket = domains[target.primaryDomIdx];
    if (domBucket) {
      for (let i = 0; i < domBucket.length; i++) {
        const idx = domBucket[i];
        if (overlap[idx] !== 0) continue;
        const r = repos[idx];
        if (r.id === target.id) continue;
        const score = 30 + Math.min(10, Math.log10(r.stars + 1) * 2);
        insertTop(r, score, idx);
      }
    }
  }

  return top.map((x) => x.repo);
}

/**
 * CSV for spreadsheets. Descriptions and names are crawled third-party text, so a cell that starts
 * with = + - @ (or a tab/CR) is prefixed with ' to stop Excel/Sheets from running it as a formula.
 * A UTF-8 BOM makes Excel read Chinese and other non-ASCII text correctly.
 */
export function exportReposAsCsv(catalog: LoadedCatalog, repos: RepoRecord[]): string {
  const esc = (raw: string) => {
    const v = /^[=+\-@\t\r]/.test(raw) ? `'${raw}` : raw;
    return `"${v.replace(/"/g, '""')}"`;
  };
  const lines = [
    'full_name,platform,url,stars,forks,language,license,primary_domain,release_tag,install_cmd,pushed_days_ago,description',
  ];
  for (const r of repos) {
    const dom = catalog.domainIdByIdx[r.primaryDomIdx] || '';
    lines.push(
      [
        esc(r.fullName),
        esc(r.platformId),
        esc(safeHttpUrl(r.url)),
        r.stars,
        r.forks,
        esc(r.language),
        esc(r.license),
        esc(dom),
        esc(r.releaseTag),
        esc(r.installCmd),
        r.pushedDays,
        esc(r.desc),
      ].join(',')
    );
  }
  return '\uFEFF' + lines.join('\r\n');
}
