import { describe, expect, it } from 'vitest';
import { hydrateCatalog, type LoadedCatalog } from '../data/loadCatalog';
import { findSimilarRepos } from '../data/searchEngine';
import type { CatalogMeta, RepoRecord } from '../types/catalog';

function bruteForceSimilar(catalog: LoadedCatalog, target: RepoRecord, limit = 6): RepoRecord[] {
  if (!Number.isFinite(limit) || limit < 1) return [];
  const cap = Math.floor(limit);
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
  return scored.slice(0, cap).map((x) => x.repo);
}

interface SyntheticRowSpec {
  name: string;
  stars: number;
  domIdx: number;
  subIdxs: number[];
}

function makeCatalog(specs: SyntheticRowSpec[]): LoadedCatalog {
  const meta: CatalogMeta = {
    v: 2,
    generated_at: '2026-01-01T00:00:00Z',
    next_scheduled_sync: '2026-01-08T00:00:00Z',
    run_mode: 'full',
    total_repos: specs.length,
    total_candidates_scanned: specs.length,
    filtered_out_count: 0,
    weekly_new_count: 0,
    weekly_rising_count: 0,
    niche_gems_count: 0,
    domains: [
      {
        id: 'd0',
        name_zh: '领域0',
        name_en: 'Domain 0',
        desc_zh: '测试',
        desc_en: 'Test',
        icon: 'atom',
        count: specs.length,
        subcategories: [
          { id: 's0', name_zh: '子0', name_en: 'Sub 0', count: specs.length },
          { id: 's1', name_zh: '子1', name_en: 'Sub 1', count: specs.length },
          { id: 's2', name_zh: '子2', name_en: 'Sub 2', count: specs.length },
        ],
      },
      {
        id: 'd1',
        name_zh: '领域1',
        name_en: 'Domain 1',
        desc_zh: '测试',
        desc_en: 'Test',
        icon: 'atom',
        count: 0,
        subcategories: [
          { id: 's3', name_zh: '子3', name_en: 'Sub 3', count: 0 },
        ],
      },
    ],
    platforms: [{ id: 'github', name_zh: 'GitHub', name_en: 'GitHub', count: specs.length }],
    languages: [{ name: 'Python', count: specs.length }],
    licenses: [{ name: 'MIT', count: specs.length }],
    sources: ['github_search'],
    channel_stats: { github_search: specs.length },
  };

  const rows = specs.map((spec, i) => [
    spec.name,
    `Description ${i}`,
    spec.stars,
    10,
    0,
    0,
    5,
    '2025-01-01',
    0,
    0,
    1,
    spec.subIdxs,
    1,
    ['physics'],
    'https://example.org',
    'v1.0.0',
    0,
    70,
    0,
    `https://github.com/${spec.name}`,
    '',
  ]);

  const catalog = hydrateCatalog(meta, { v: 2, fields: [], rows }, {});
  // Override primaryDomIdx directly since hydrateCatalog reads row[8]
  specs.forEach((spec, i) => {
    catalog.repos[i].primaryDomIdx = spec.domIdx;
    catalog.repos[i].subIdxs = [...spec.subIdxs];
  });
  return catalog;
}

describe('findSimilarRepos posting lists and bounded top-K', () => {
  it('matches brute-force top-6 ranking exactly across diverse candidates', () => {
    const specs: SyntheticRowSpec[] = [
      { name: 'org/target', stars: 500, domIdx: 0, subIdxs: [0, 1] },
      { name: 'org/same-dom-both-subs-low', stars: 5, domIdx: 0, subIdxs: [0, 1] },
      { name: 'org/same-dom-both-subs-high', stars: 9000, domIdx: 0, subIdxs: [0, 1] },
      { name: 'org/diff-dom-both-subs', stars: 50000, domIdx: 1, subIdxs: [0, 1] },
      { name: 'org/same-dom-one-sub-a', stars: 200, domIdx: 0, subIdxs: [0] },
      { name: 'org/same-dom-one-sub-b', stars: 200, domIdx: 0, subIdxs: [1] },
      { name: 'org/diff-dom-one-sub', stars: 10000, domIdx: 1, subIdxs: [1] },
      { name: 'org/domain-only-high', stars: 200000, domIdx: 0, subIdxs: [3] },
      { name: 'org/domain-only-low', stars: 10, domIdx: 0, subIdxs: [] },
      { name: 'org/unrelated', stars: 999999, domIdx: 1, subIdxs: [3] },
    ];
    const catalog = makeCatalog(specs);

    for (const target of catalog.repos) {
      const actual = findSimilarRepos(catalog, target, 6);
      const expected = bruteForceSimilar(catalog, target, 6);
      expect(actual.map((r) => r.id)).toEqual(expected.map((r) => r.id));
    }
  });

  it('breaks equal-score ties by smaller array index, including cross-posting-list score=40 ties', () => {
    // Domain-only repo with >= 99,999 stars scores 3*10 + 10 = 40.
    // Different-domain, 1-subfield repo with 0 stars also scores 4*10 + 0 = 40.
    // Stable sort preserves earlier catalog.repos array index.
    const specs: SyntheticRowSpec[] = [
      { name: 'org/dom-only-early', stars: 150000, domIdx: 0, subIdxs: [] }, // idx 0, score 40
      { name: 'org/sub-only-mid', stars: 0, domIdx: 1, subIdxs: [0] }, // idx 1, score 40
      { name: 'org/dom-only-late', stars: 200000, domIdx: 0, subIdxs: [] }, // idx 2, score 40
      { name: 'org/sub-only-late', stars: 0, domIdx: 1, subIdxs: [0] }, // idx 3, score 40
      { name: 'org/target', stars: 100, domIdx: 0, subIdxs: [0] }, // idx 4
    ];
    const catalog = makeCatalog(specs);
    const target = catalog.repos[4];

    for (const limit of [1, 2, 3, 4, 6]) {
      const actual = findSimilarRepos(catalog, target, limit);
      const expected = bruteForceSimilar(catalog, target, limit);
      expect(actual.map((r) => r.id)).toEqual(expected.map((r) => r.id));
    }
  });

  it('handles limit <= 0, NaN, Infinity, and fractional limits safely', () => {
    const catalog = makeCatalog([
      { name: 'org/a', stars: 100, domIdx: 0, subIdxs: [0] },
      { name: 'org/b', stars: 200, domIdx: 0, subIdxs: [0] },
      { name: 'org/c', stars: 300, domIdx: 0, subIdxs: [0] },
    ]);
    const target = catalog.repos[0];

    expect(findSimilarRepos(catalog, target, 0)).toEqual([]);
    expect(findSimilarRepos(catalog, target, -3)).toEqual([]);
    expect(findSimilarRepos(catalog, target, Number.NaN)).toEqual([]);
    expect(findSimilarRepos(catalog, target, Number.POSITIVE_INFINITY)).toEqual([]);
    expect(findSimilarRepos(catalog, target, 1.9).map((r) => r.id)).toEqual([2]);
  });

  it('handles empty subIdxs, duplicate target.subIdxs, missing buckets, and non-contiguous ids', () => {
    const catalog = makeCatalog([
      { name: 'org/target', stars: 10, domIdx: 0, subIdxs: [0, 0, 99] },
      { name: 'org/sub-match', stars: 50, domIdx: 1, subIdxs: [0] },
      { name: 'org/dom-match', stars: 500, domIdx: 0, subIdxs: [] },
      { name: 'org/empty-target', stars: 10, domIdx: 1, subIdxs: [] },
    ]);
    // Assign non-contiguous synthetic IDs
    catalog.repos[0].id = 1001;
    catalog.repos[1].id = 5005;
    catalog.repos[2].id = 9009;
    catalog.repos[3].id = 42;

    const dupActual = findSimilarRepos(catalog, catalog.repos[0], 6);
    const dupExpected = bruteForceSimilar(catalog, catalog.repos[0], 6);
    expect(dupActual.map((r) => r.id)).toEqual(dupExpected.map((r) => r.id));

    const emptySubActual = findSimilarRepos(catalog, catalog.repos[3], 6);
    const emptySubExpected = bruteForceSimilar(catalog, catalog.repos[3], 6);
    expect(emptySubActual.map((r) => r.id)).toEqual(emptySubExpected.map((r) => r.id));
  });

  it('isolates preview and full catalogs via WeakMap keying', () => {
    const previewCatalog = makeCatalog([
      { name: 'org/target', stars: 100, domIdx: 0, subIdxs: [0] },
      { name: 'org/preview-only', stars: 50, domIdx: 0, subIdxs: [0] },
    ]);
    const fullCatalog = makeCatalog([
      { name: 'org/target', stars: 100, domIdx: 0, subIdxs: [0] },
      { name: 'org/preview-only', stars: 50, domIdx: 0, subIdxs: [0] },
      { name: 'org/full-only-top', stars: 50000, domIdx: 0, subIdxs: [0] },
    ]);

    const previewHits = findSimilarRepos(previewCatalog, previewCatalog.repos[0], 6);
    expect(previewHits.map((r) => r.fullName)).toEqual(['org/preview-only']);

    const fullHits = findSimilarRepos(fullCatalog, fullCatalog.repos[0], 6);
    expect(fullHits.map((r) => r.fullName)).toEqual(['org/full-only-top', 'org/preview-only']);
  });
});
