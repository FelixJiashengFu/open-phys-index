import type { FilterState, RepoRecord } from '../types/catalog';
import type { LoadedCatalog, SearchLabels, SearchTextChunk } from './loadCatalog';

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
];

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
  srcBits: number;
  langHit: Uint8Array;
}

/** Sets out[id] = 1 for every record whose own text contains needle: one native scan per chunk. */
function markTextHits(chunks: SearchTextChunk[], needle: string, out: Uint8Array): void {
  const wideNeedle = /[^\u0000-\u00ff]/.test(needle);
  for (let c = 0; c < chunks.length; c++) {
    const { text, starts, ids, wide } = chunks[c];
    if (wideNeedle && !wide) continue;
    const last = starts.length - 1;
    let pos = text.indexOf(needle);
    while (pos !== -1) {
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

function anyVariantIn(label: string, variants: string[]): boolean {
  for (let v = 0; v < variants.length; v++) {
    if (label.includes(variants[v])) return true;
  }
  return false;
}

function compileTermGroup(
  variants: string[],
  labels: SearchLabels,
  chunks: SearchTextChunk[],
  size: number,
): CompiledTermGroup {
  // A variant that contains another variant only matches records the shorter one already matches
  const minimal = variants.filter((v, i) => !variants.some((u, j) => j !== i && u !== v && v.includes(u)));
  const textHit = new Uint8Array(size);
  for (const v of minimal) markTextHits(chunks, v, textHit);
  let domBits = 0;
  labels.domains.forEach((d, i) => {
    if (anyVariantIn(d, variants)) domBits |= 1 << i;
  });
  const subHit = new Uint8Array(labels.subs.length);
  let anySub = false;
  labels.subs.forEach((sub, i) => {
    if (anyVariantIn(sub, variants)) {
      subHit[i] = 1;
      anySub = true;
    }
  });
  const platHit = new Uint8Array(labels.platforms.length);
  labels.platforms.forEach((p, i) => {
    if (anyVariantIn(p, variants)) platHit[i] = 1;
  });
  let srcBits = 0;
  for (const entry of labels.registrySources) {
    if (anyVariantIn(entry.token, variants)) srcBits |= entry.bit;
  }
  const langHit = new Uint8Array(labels.langs.length);
  labels.langs.forEach((l, i) => {
    if (anyVariantIn(l, variants)) langHit[i] = 1;
  });
  return { minimal, textHit, domBits, subHit, anySub, platHit, srcBits, langHit };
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
  const licFilter = filters.license ? filters.license.toLowerCase() : '';

  const out: RepoRecord[] = [];
  const list = catalog.repos;
  const termGroupCount = pq.termGroups.length;
  const negCount = pq.negTerms.length;
  const hasStarOp = pq.starsMin >= 0 || pq.starsMax < Infinity;
  const compiled = pq.termGroups.map((variants) =>
    compileTermGroup(variants, catalog.searchLabels, catalog.searchText, list.length),
  );
  let negHit: Uint8Array | null = null;
  if (negCount > 0) {
    negHit = new Uint8Array(list.length);
    for (const neg of pq.negTerms) markTextHits(catalog.searchText, neg, negHit);
  }

  for (let i = 0; i < list.length; i++) {
    const r = list[i];

    if ((filters.hideArchived || pq.excludeArchivedOp) && r.isArchived) continue;
    if (domBit && (r.domMask & domBit) === 0) continue;
    if (pq.opDomainBit && (r.domMask & pq.opDomainBit) === 0) continue;
    if (subIdx !== undefined && !r.subIdxs.includes(subIdx)) continue;
    if (platIdx !== undefined && r.platformIdx !== platIdx) continue;
    if (opPlatIdx !== undefined && r.platformIdx !== opPlatIdx) continue;
    if (srcBit && (r.srcMask & srcBit) === 0) continue;
    if (langFilter && r.langLower !== langFilter) continue;
    if (pq.opLang && (pq.opLang.length < 3 ? r.langLower !== pq.opLang : !r.langLower.includes(pq.opLang))) continue;
    if (licFilter && r.licenseLower !== licFilter) continue;
    if (pq.opLicense && r.licenseLower !== pq.opLicense && !r.licenseLower.includes(pq.opLicense)) continue;
    if (hasStarOp && (r.stars < pq.starsMin || r.stars > pq.starsMax)) continue;

    // Quick preset
    switch (filters.preset) {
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

    // Star buckets
    switch (filters.stars) {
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

    // Freshness
    if (filters.freshness === '30d' && r.pushedDays > 30) continue;
    if (filters.freshness === '180d' && r.pushedDays > 180) continue;
    if (filters.freshness === '365d' && r.pushedDays > 365) continue;

    if (negHit !== null && negHit[r.id] === 1) continue;

    // Multi-term keyword + bilingual synonym match: label hits (domain, subfield, platform, registry,
    // language) are bitmask tests compiled once per query; only the record's own text is scanned
    if (termGroupCount > 0) {
      const effDom = r.domMask !== 0 ? r.domMask : 1 << r.primaryDomIdx;
      let matchedAll = true;
      for (let g = 0; g < termGroupCount; g++) {
        const cg = compiled[g];
        let matchedGroup =
          (cg.domBits & effDom) !== 0 ||
          cg.platHit[r.platformIdx] === 1 ||
          (cg.srcBits & r.srcMask) !== 0 ||
          cg.langHit[r.langIdx] === 1;
        if (!matchedGroup && cg.anySub) {
          for (let k = 0; k < r.subIdxs.length; k++) {
            if (cg.subHit[r.subIdxs[k]] === 1) {
              matchedGroup = true;
              break;
            }
          }
        }
        if (!matchedGroup && cg.textHit[r.id] === 1) matchedGroup = true;
        if (!matchedGroup) {
          matchedAll = false;
          break;
        }
      }
      if (!matchedAll) continue;
    }

    out.push(r);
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
          if (r.fullNameLower.includes(cg.minimal[v])) {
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
  } else if (filters.sort === 'stars') {
    out.sort((a, b) => b.stars - a.stars || b.quality - a.quality);
  } else if (filters.sort === 'pushed') {
    out.sort((a, b) => a.pushedDays - b.pushedDays || b.stars - a.stars);
  } else if (filters.sort === 'rising') {
    out.sort((a, b) => b.starsDelta - a.starsDelta || a.pushedDays - b.pushedDays || b.stars - a.stars);
  } else if (filters.sort === 'created') {
    out.sort((a, b) => b.createdDate.localeCompare(a.createdDate) || b.stars - a.stars);
  } else if (filters.sort === 'name') {
    out.sort((a, b) => a.fullNameLower.localeCompare(b.fullNameLower));
  }

  return out;
}

export function findSimilarRepos(catalog: LoadedCatalog, target: RepoRecord, limit = 6): RepoRecord[] {
  const targetSubSet = new Set(target.subIdxs);
  const scored: { repo: RepoRecord; sim: number }[] = [];

  for (const r of catalog.repos) {
    if (r.id === target.id) continue;
    let sim = 0;
    if (r.primaryDomIdx === target.primaryDomIdx) sim += 3;
    for (const s of r.subIdxs) {
      if (targetSubSet.has(s)) sim += 4;
    }
    if (sim > 0) {
      scored.push({ repo: r, sim: sim * 10 + Math.min(10, Math.log10(r.stars + 1) * 2) });
    }
  }

  scored.sort((a, b) => b.sim - a.sim);
  return scored.slice(0, limit).map((x) => x.repo);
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
        esc(r.url),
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
