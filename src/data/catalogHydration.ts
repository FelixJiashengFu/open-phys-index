import seedAliases from '../../data/state/seed_aliases.json';
import { fastHttpUrl, safeInstallCmd } from './safeUrl';
import type {
  CatalogMeta,
  PlatformMeta,
  RepoRecord,
  SubcategoryMeta,
  WeeklyChangelog,
} from '../types/catalog';

export const ROW_BATCH_SIZE = 1000;
export const SEARCH_CHUNK_CHAR_BUDGET = 150_000;

export interface LoadedCatalog {
  meta: CatalogMeta;
  repos: RepoRecord[];
  /** Lower-cased full_name -> record, built once at hydration (weekly digest jumps, deep links). */
  repoByNameLower: Map<string, RepoRecord>;
  descZhMap: Record<string, string>;
  platforms: PlatformMeta[];
  subcategories: (SubcategoryMeta & { domainId: string })[];
  domainIdByIdx: string[];
  domainIdxById: Record<string, number>;
  platformIdxById: Record<string, number>;
  subIdxById: Record<string, number>;
  sourceIdxById: Record<string, number>;
  /** Lower-cased label tables a query is matched against once, instead of once per record */
  searchLabels: SearchLabels;
  /** Each record's own text (name, description, topics, curated Chinese) packed for native indexOf scans */
  searchText: SearchTextChunk[];
  /** Where each record's text sits: searchText[chunk[id]], entry slot[id] (for per-record checks) */
  searchTextLoc: SearchTextLoc;
}

/** Records ids[k] joined by NUL; starts[k] is record k's offset in text. wide: holds chars above U+00FF. */
export interface SearchTextChunk {
  ids: Int32Array;
  starts: Int32Array;
  text: string;
  wide: boolean;
}

export interface SearchTextLoc {
  chunk: Int32Array;
  slot: Int32Array;
}

export interface SearchLabels {
  domains: string[];
  subs: string[];
  platforms: string[];
  registrySources: { bit: number; token: string }[];
  langs: string[];
}

export interface RawReposJson {
  v: number;
  fields: string[];
  rows: any[][];
}

export interface InitialCatalogData {
  catalog: LoadedCatalog;
  changelog: WeeklyChangelog | null;
  isPartial: boolean;
}

export interface CatalogMetaTables {
  platforms: PlatformMeta[];
  subcategories: (SubcategoryMeta & { domainId: string })[];
  domainIdByIdx: string[];
  domainIdxById: Record<string, number>;
  platformIdxById: Record<string, number>;
  subIdxById: Record<string, number>;
  sourceIdxById: Record<string, number>;
  searchLabels: SearchLabels;
}

export interface HydrationContext {
  tables: CatalogMetaTables;
  descZhMap: Record<string, string>;
  langNames: string[];
  langNamesLower: string[];
  licNames: string[];
  licNamesLower: string[];
  subSearchStrings: string[];
  platformSearchStrings: string[];
  getDomainMetaLower: (mask: number, fallbackIdx: number) => string;
  getRegistrySourcesLower: (mask: number) => string;
}

const SEARCH_CHUNK_SIZE = 1024;
const WIDE_CHAR_RE = /[^\u0000-\u00ff]/;
const TYPOGRAPHIC_RE = /[\u2010-\u2015\u2018\u2019\u201c\u201d\u2026\u2122]/g;
const TYPOGRAPHIC_ASCII: Record<string, string> = {
  '\u2018': "'",
  '\u2019': "'",
  '\u201c': '"',
  '\u201d': '"',
  '\u2026': '...',
  '\u2122': '',
};

const DEFAULT_GITHUB_PLATFORM: PlatformMeta = {
  id: 'github',
  name_zh: 'GitHub',
  name_en: 'GitHub',
  count: 0,
};

// Generic GitHub discovery channels excluded from keyword searchMetaLower to avoid noisy hits
const GENERIC_SOURCES = new Set(['topic', 'readme', 'org', 'seed', 'awesome']);

/** Curly quotes and dashes would make a chunk two-byte in V8, which slows every indexOf over it. */
function asciiPunctuation(text: string): string {
  if (!WIDE_CHAR_RE.test(text)) return text;
  return text.replace(TYPOGRAPHIC_RE, (ch) => TYPOGRAPHIC_ASCII[ch] ?? '-');
}

export function buildSearchChunks(recordText: string[]): { chunks: SearchTextChunk[]; loc: SearchTextLoc } {
  const narrow: number[] = [];
  const wide: number[] = [];
  for (let i = 0; i < recordText.length; i++) {
    recordText[i] = asciiPunctuation(recordText[i]);
    (WIDE_CHAR_RE.test(recordText[i]) ? wide : narrow).push(i);
  }
  const chunks: SearchTextChunk[] = [];
  const loc: SearchTextLoc = {
    chunk: new Int32Array(recordText.length),
    slot: new Int32Array(recordText.length),
  };
  for (const [group, isWide] of [
    [narrow, false],
    [wide, true],
  ] as const) {
    for (let first = 0; first < group.length; first += SEARCH_CHUNK_SIZE) {
      const ids = Int32Array.from(group.slice(first, first + SEARCH_CHUNK_SIZE));
      const starts = new Int32Array(ids.length);
      const parts: string[] = new Array(ids.length);
      let offset = 0;
      for (let k = 0; k < ids.length; k++) {
        parts[k] = recordText[ids[k]];
        starts[k] = offset;
        loc.chunk[ids[k]] = chunks.length;
        loc.slot[ids[k]] = k;
        offset += parts[k].length + 1;
      }
      chunks.push({ ids, starts, text: parts.join('\u0000'), wide: isWide });
    }
  }
  return { chunks, loc };
}

/** Parse a 10-char YYYY-MM-DD date into a sortable YYYYMMDD integer (0 for empty/malformed). */
export function parseCreatedDateNum(s: string): number {
  if (s.length !== 10 || s.charCodeAt(4) !== 45 || s.charCodeAt(7) !== 45) return 0;
  const y0 = s.charCodeAt(0) - 48;
  const y1 = s.charCodeAt(1) - 48;
  const y2 = s.charCodeAt(2) - 48;
  const y3 = s.charCodeAt(3) - 48;
  const m0 = s.charCodeAt(5) - 48;
  const m1 = s.charCodeAt(6) - 48;
  const d0 = s.charCodeAt(8) - 48;
  const d1 = s.charCodeAt(9) - 48;
  if (
    (y0 | y1 | y2 | y3 | m0 | m1 | d0 | d1) < 0 ||
    y0 > 9 || y1 > 9 || y2 > 9 || y3 > 9 ||
    m0 > 9 || m1 > 9 || d0 > 9 || d1 > 9
  ) {
    return 0;
  }
  return ((y0 * 1000 + y1 * 100 + y2 * 10 + y3) * 100 + (m0 * 10 + m1)) * 100 + (d0 * 10 + d1);
}

export function applySeedAliases(repoByNameLower: Map<string, RepoRecord>): void {
  // Task routes and shared ?repo= links may still use the name a project had before it moved
  for (const [oldName, newName] of Object.entries(seedAliases as Record<string, string>)) {
    const moved = repoByNameLower.get(newName);
    if (moved && !repoByNameLower.has(oldName)) repoByNameLower.set(oldName, moved);
  }
}

export function prepareHydrationContext(
  meta: CatalogMeta,
  rowCount: number,
  descZhMap: Record<string, string> = {},
): HydrationContext {
  const domainIdByIdx = meta.domains.map((d) => d.id);
  const domainIdxById: Record<string, number> = {};
  const subcategories: (SubcategoryMeta & { domainId: string })[] = [];
  const subIdxById: Record<string, number> = {};

  meta.domains.forEach((d, idx) => {
    domainIdxById[d.id] = idx;
    for (const s of d.subcategories) {
      subIdxById[s.id] = subcategories.length;
      subcategories.push({ ...s, domainId: d.id });
    }
  });

  const platforms: PlatformMeta[] =
    Array.isArray(meta.platforms) && meta.platforms.length > 0
      ? meta.platforms
      : [{ ...DEFAULT_GITHUB_PLATFORM, count: meta.total_repos || rowCount }];

  const platformIdxById: Record<string, number> = {};
  platforms.forEach((p, idx) => {
    platformIdxById[p.id] = idx;
  });

  const sourceIdxById: Record<string, number> = {};
  meta.sources.forEach((s, idx) => {
    sourceIdxById[s] = idx;
  });

  const langNames = meta.languages.map((l) => l.name);
  const langNamesLower = langNames.map((l) => l.toLowerCase());
  const licNames = meta.licenses.map((l) => l.name);
  const licNamesLower = licNames.map((l) => l.toLowerCase());

  const domainSearchStrings = meta.domains.map((d) =>
    `${d.id} ${d.name_zh} ${d.name_en}`.toLowerCase()
  );
  const subSearchStrings = subcategories.map((s) =>
    `${s.id} ${s.name_zh} ${s.name_en}`.toLowerCase()
  );
  const platformSearchStrings = platforms.map((p) =>
    `${p.id} ${p.name_zh} ${p.name_en}`.toLowerCase()
  );

  // Pre-build mask -> lowercase metadata caches for ultra-fast hydration
  const domMetaCache = new Map<number, string>();
  const getDomainMetaLower = (mask: number, fallbackIdx: number): string => {
    const effectiveMask = mask !== 0 ? mask : 1 << fallbackIdx;
    const cached = domMetaCache.get(effectiveMask);
    if (cached !== undefined) return cached;
    const parts: string[] = [];
    for (let di = 0; di < domainSearchStrings.length; di++) {
      if ((effectiveMask & (1 << di)) !== 0) {
        parts.push(domainSearchStrings[di]);
      }
    }
    const joined = parts.join(' ');
    domMetaCache.set(effectiveMask, joined);
    return joined;
  };

  const registrySourceIndices: { bit: number; token: string }[] = [];
  for (let si = 0; si < meta.sources.length; si++) {
    const srcId = meta.sources[si].toLowerCase();
    if (!GENERIC_SOURCES.has(srcId)) {
      registrySourceIndices.push({ bit: 1 << si, token: srcId });
    }
  }
  const srcMetaCache = new Map<number, string>();
  const getRegistrySourcesLower = (mask: number): string => {
    const cached = srcMetaCache.get(mask);
    if (cached !== undefined) return cached;
    const parts: string[] = [];
    for (let i = 0; i < registrySourceIndices.length; i++) {
      const entry = registrySourceIndices[i];
      if ((mask & entry.bit) !== 0) {
        parts.push(entry.token);
      }
    }
    const joined = parts.join(' ');
    srcMetaCache.set(mask, joined);
    return joined;
  };

  return {
    tables: {
      platforms,
      subcategories,
      domainIdByIdx,
      domainIdxById,
      platformIdxById,
      subIdxById,
      sourceIdxById,
      searchLabels: {
        domains: domainSearchStrings,
        subs: subSearchStrings,
        platforms: platformSearchStrings,
        registrySources: registrySourceIndices,
        langs: langNamesLower,
      },
    },
    descZhMap,
    langNames,
    langNamesLower,
    licNames,
    licNamesLower,
    subSearchStrings,
    platformSearchStrings,
    getDomainMetaLower,
    getRegistrySourcesLower,
  };
}

export function hydrateRow(
  ctx: HydrationContext,
  row: any[],
  idx: number,
  recordText: string[],
): RepoRecord {
  const {
    tables: { platforms },
    descZhMap,
    langNames,
    langNamesLower,
    licNames,
    licNamesLower,
    subSearchStrings,
    platformSearchStrings,
    getDomainMetaLower,
    getRegistrySourcesLower,
  } = ctx;

  const fullName = String(row[0] || '');
  const desc = String(row[1] || '');
  const stars = Number(row[2] || 0);
  const forks = Number(row[3] || 0);
  const langIdx = Number(row[4] || 0);
  const licIdx = Number(row[5] || 0);
  const pushedDays = Number(row[6] ?? 9999);
  const createdDate = String(row[7] || '');
  const createdDateNum = parseCreatedDateNum(createdDate);
  const flags = Number(row[8] || 0);
  const primaryDomIdx = Number(row[9] || 0);
  const domMask = Number(row[10] || 0);
  const subIdxs = Array.isArray(row[11]) ? (row[11] as number[]) : [];
  const srcMask = Number(row[12] || 0);
  const topics = Array.isArray(row[13]) ? (row[13] as string[]) : [];
  const rawHomepage = String(row[14] || '');
  const homepage = rawHomepage.trim();
  const releaseTag = String(row[15] || '');
  const starsDelta = Number(row[16] || 0);
  const quality = Number(row[17] || 0);

  // v2 multi-platform fields (backward-compatible with 18-column v1 rows)
  const rawPlatIdx = row.length > 18 ? Number(row[18] || 0) : 0;
  const platformIdx = rawPlatIdx >= 0 && rawPlatIdx < platforms.length ? rawPlatIdx : 0;
  const platformMeta = platforms[platformIdx] || DEFAULT_GITHUB_PLATFORM;
  const rawUrl = row.length > 19 ? String(row[19] || '') : '';
  const installCmd = row.length > 20 ? safeInstallCmd(String(row[20] || '')) : '';
  const url =
    (rawUrl ? fastHttpUrl(rawUrl) : '') ||
    (platformIdx === 0 ? `https://github.com/${fullName}` : fastHttpUrl(homepage));
  const isNonGithub = (flags & 32) !== 0 || platformIdx !== 0;

  const language = langNames[langIdx] || 'Other';
  const langLower = langNamesLower[langIdx] || 'other';
  const license = licIdx > 0 ? licNames[licIdx] || '' : '';
  const licenseLower = licIdx > 0 ? licNamesLower[licIdx] || '' : '';

  const domMeta = getDomainMetaLower(domMask, primaryDomIdx);
  const platMeta = platformSearchStrings[platformIdx] || '';
  const srcMeta = getRegistrySourcesLower(srcMask);
  let searchMetaLower = domMeta;
  if (subIdxs.length > 0) {
    let subMeta = '';
    for (let k = 0; k < subIdxs.length; k++) {
      const sStr = subSearchStrings[subIdxs[k]];
      if (sStr) subMeta = subMeta ? `${subMeta} ${sStr}` : sStr;
    }
    if (subMeta) {
      searchMetaLower = searchMetaLower ? `${searchMetaLower} ${subMeta}` : subMeta;
    }
  }
  if (platMeta) {
    searchMetaLower = searchMetaLower ? `${searchMetaLower} ${platMeta}` : platMeta;
  }
  if (srcMeta) {
    searchMetaLower = searchMetaLower ? `${searchMetaLower} ${srcMeta}` : srcMeta;
  }
  if (langLower) {
    searchMetaLower = searchMetaLower ? `${searchMetaLower} ${langLower}` : langLower;
  }
  const fullNameLower = fullName.toLowerCase();
  const descLower = desc.toLowerCase();
  const topicsLower = topics.join(' ').toLowerCase();
  const curatedZh = descZhMap[fullNameLower];
  const curatedZhLower = curatedZh ? curatedZh.toLowerCase() : '';
  if (curatedZhLower) {
    searchMetaLower = searchMetaLower ? `${searchMetaLower} ${curatedZhLower}` : curatedZhLower;
  }
  recordText[idx] = curatedZhLower
    ? `${fullNameLower} ${descLower} ${topicsLower} ${curatedZhLower}`
    : `${fullNameLower} ${descLower} ${topicsLower}`;

  return {
    id: idx,
    fullName,
    fullNameLower,
    desc,
    descLower,
    stars,
    forks,
    langIdx,
    language,
    langLower,
    licIdx,
    license,
    licenseLower,
    pushedDays,
    createdDate,
    createdDateNum,
    flags,
    isArchived: (flags & 1) !== 0,
    isNew: (flags & 2) !== 0,
    isNicheGem: (flags & 4) !== 0,
    isJoss: (flags & 8) !== 0,
    isAwesome: (flags & 16) !== 0,
    isNonGithub,
    primaryDomIdx,
    domMask,
    subIdxs,
    srcMask,
    topics,
    topicsLower,
    searchMetaLower,
    homepage,
    releaseTag,
    starsDelta,
    quality,
    platformIdx,
    platformId: platformMeta.id,
    platformNameZh: platformMeta.name_zh,
    platformNameEn: platformMeta.name_en,
    url,
    installCmd,
  };
}

export function hydrateCatalog(
  meta: CatalogMeta,
  raw: RawReposJson,
  descZhMap: Record<string, string> = {},
): LoadedCatalog {
  const ctx = prepareHydrationContext(meta, raw.rows.length, descZhMap);
  const recordText: string[] = new Array(raw.rows.length);
  const repos: RepoRecord[] = new Array(raw.rows.length);
  const repoByNameLower = new Map<string, RepoRecord>();

  for (let idx = 0; idx < raw.rows.length; idx++) {
    const r = hydrateRow(ctx, raw.rows[idx], idx, recordText);
    repos[idx] = r;
    repoByNameLower.set(r.fullNameLower, r);
  }
  applySeedAliases(repoByNameLower);

  // Records with CJK or other wide characters get their own chunks so the rest stays one-byte in V8
  const { chunks: searchText, loc: searchTextLoc } = buildSearchChunks(recordText);

  return {
    meta,
    repos,
    repoByNameLower,
    descZhMap,
    ...ctx.tables,
    searchText,
    searchTextLoc,
  };
}

function yieldToEventLoop(): Promise<void> {
  return new Promise((resolve) => setTimeout(resolve, 0));
}

export async function hydrateCatalogTimeSliced(
  meta: CatalogMeta,
  raw: RawReposJson,
  descZhMap: Record<string, string> = {},
  signal?: AbortSignal,
): Promise<LoadedCatalog> {
  const total = raw.rows.length;
  if (total <= ROW_BATCH_SIZE) {
    signal?.throwIfAborted();
    return hydrateCatalog(meta, raw, descZhMap);
  }

  const ctx = prepareHydrationContext(meta, total, descZhMap);
  const recordText: string[] = new Array(total);
  const repos: RepoRecord[] = new Array(total);
  const repoByNameLower = new Map<string, RepoRecord>();

  for (let start = 0; start < total; start += ROW_BATCH_SIZE) {
    signal?.throwIfAborted();
    const end = Math.min(start + ROW_BATCH_SIZE, total);
    for (let idx = start; idx < end; idx++) {
      const r = hydrateRow(ctx, raw.rows[idx], idx, recordText);
      repos[idx] = r;
      repoByNameLower.set(r.fullNameLower, r);
    }
    if (end < total) {
      await yieldToEventLoop();
    }
  }
  applySeedAliases(repoByNameLower);

  signal?.throwIfAborted();
  const narrow: number[] = [];
  const wide: number[] = [];
  for (let start = 0; start < total; start += ROW_BATCH_SIZE * 4) {
    signal?.throwIfAborted();
    const end = Math.min(start + ROW_BATCH_SIZE * 4, total);
    for (let i = start; i < end; i++) {
      recordText[i] = asciiPunctuation(recordText[i]);
      (WIDE_CHAR_RE.test(recordText[i]) ? wide : narrow).push(i);
    }
    if (end < total) {
      await yieldToEventLoop();
    }
  }

  signal?.throwIfAborted();
  const chunks: SearchTextChunk[] = [];
  const loc: SearchTextLoc = {
    chunk: new Int32Array(total),
    slot: new Int32Array(total),
  };
  let sinceYield = 0;
  for (const [group, isWide] of [
    [narrow, false],
    [wide, true],
  ] as const) {
    for (let first = 0; first < group.length; first += SEARCH_CHUNK_SIZE) {
      const ids = Int32Array.from(group.slice(first, first + SEARCH_CHUNK_SIZE));
      const starts = new Int32Array(ids.length);
      const parts: string[] = new Array(ids.length);
      let offset = 0;
      for (let k = 0; k < ids.length; k++) {
        parts[k] = recordText[ids[k]];
        starts[k] = offset;
        loc.chunk[ids[k]] = chunks.length;
        loc.slot[ids[k]] = k;
        offset += parts[k].length + 1;
      }
      chunks.push({ ids, starts, text: parts.join('\u0000'), wide: isWide });
      sinceYield++;
      if (sinceYield >= 8) {
        sinceYield = 0;
        await yieldToEventLoop();
        signal?.throwIfAborted();
      }
    }
  }

  return {
    meta,
    repos,
    repoByNameLower,
    descZhMap,
    ...ctx.tables,
    searchText: chunks,
    searchTextLoc: loc,
  };
}
