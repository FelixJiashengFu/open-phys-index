import { describe, expect, it } from 'vitest';
import { hydrateCatalog } from '../data/loadCatalog';
import type { CatalogMeta } from '../types/catalog';

const SAMPLE_META: CatalogMeta = {
  v: 2,
  generated_at: '2026-01-01T00:00:00Z',
  next_scheduled_sync: '2026-01-08T00:00:00Z',
  run_mode: 'weekly',
  total_repos: 2,
  total_candidates_scanned: 2,
  filtered_out_count: 0,
  weekly_new_count: 0,
  weekly_rising_count: 0,
  niche_gems_count: 0,
  platforms: [{ id: 'github', name_zh: 'GitHub', name_en: 'GitHub', count: 2 }],
  domains: [
    {
      id: 'quantum',
      name_zh: '量子',
      name_en: 'Quantum',
      desc_zh: '',
      desc_en: '',
      icon: 'atom',
      count: 2,
      subcategories: [],
    },
  ],
  languages: [{ name: 'Python', count: 2 }],
  licenses: [{ name: 'Unspecified', count: 2 }],
  sources: ['topic'],
  channel_stats: { topic: 2 },
};

describe('hydrateCatalog topicsVocab decoding', () => {
  it('decodes indexed topicsVocab rows identically to legacy raw string rows', () => {
    const vocab = ['Python', 'Quantum-Mechanics', 'CFD'];
    const indexedRow: any[] = [
      'org/phys-demo', 'Physics simulation toolkit', 100, 10, 0, 0, 2, '2025-01-01',
      0, 0, 1, [], 1, [0, 1, 2], '', '', 0, 85, 0, '', '',
    ];
    const legacyRow: any[] = [...indexedRow];
    legacyRow[13] = ['Python', 'Quantum-Mechanics', 'CFD'];

    const indexed = hydrateCatalog(SAMPLE_META, { v: 2, fields: [], topicsVocab: vocab, rows: [indexedRow] });
    const legacy = hydrateCatalog(SAMPLE_META, { v: 2, fields: [], rows: [legacyRow] });

    expect(indexed.repos[0].topics).toEqual(['Python', 'Quantum-Mechanics', 'CFD']);
    expect(indexed.repos[0].topics).toEqual(legacy.repos[0].topics);
    expect(indexed.repos[0].topicsLower).toBe('python quantum-mechanics cfd');
    expect(indexed.repos[0].topicsLower).toBe(legacy.repos[0].topicsLower);
  });

  it('safely skips out-of-bounds and non-integer indices while preserving valid entries', () => {
    const vocab = ['Python', 'CFD'];
    const row = [
      'org/oob-demo', 'Edge case row', 50, 5, 0, 0, 1, '2025-01-01',
      0, 0, 1, [], 1, [-1, 0, 2, 999, 1.5, null, 'Raw-Fallback', 1], '', '', 0, 75, 0, '', '',
    ];

    const catalog = hydrateCatalog(SAMPLE_META, { v: 2, fields: [], topicsVocab: vocab, rows: [row] });
    expect(catalog.repos[0].topics).toEqual(['Python', 'Raw-Fallback', 'CFD']);
    expect(catalog.repos[0].topicsLower).toBe('python raw-fallback cfd');
  });
});
