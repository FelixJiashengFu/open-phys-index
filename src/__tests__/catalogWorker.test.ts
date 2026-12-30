// @vitest-environment jsdom
import { afterEach, describe, expect, it, vi } from 'vitest';
import {
  buildSearchChunks,
  hydrateCatalog,
  hydrateCatalogTimeSliced,
  hydrateRow,
  prepareHydrationContext,
} from '../data/catalogHydration';
import { fetchFullCatalogData } from '../data/loadCatalog';
import type { WorkerInboundMessage, WorkerOutboundMessage } from '../data/catalogWorker';
import type { CatalogMeta } from '../types/catalog';

function makeFixture(count: number, useTopicsVocab = false) {
  const meta: CatalogMeta = {
    v: 2,
    generated_at: '2026-01-01T00:00:00Z',
    next_scheduled_sync: '2026-01-08T00:00:00Z',
    run_mode: 'full',
    total_repos: count,
    total_candidates_scanned: count,
    filtered_out_count: 0,
    weekly_new_count: 1,
    weekly_rising_count: 1,
    niche_gems_count: 1,
    domains: [
      {
        id: 'quantum',
        name_zh: '量子物理',
        name_en: 'Quantum Physics',
        desc_zh: '量子物理',
        desc_en: 'Quantum Physics',
        icon: 'cpu',
        count,
        subcategories: [{ id: 'q-sub', name_zh: '量子计算', name_en: 'Quantum Computing', count }],
      },
    ],
    platforms: [{ id: 'github', name_zh: 'GitHub', name_en: 'GitHub', count }],
    languages: [{ name: 'Python', count }],
    licenses: [{ name: 'MIT', count }],
    sources: ['github_search'],
    channel_stats: { github_search: count },
  };
  const rows = Array.from({ length: count }, (_, i) => [
    `org/phys-repo-${i}`,
    i % 10 === 0 ? `引力波仿真 ${i}` : `Physics simulation package ${i}`,
    1000 - i,
    20 + i,
    0,
    0,
    5 + i,
    '2025-02-14',
    0,
    0,
    1,
    [0],
    1,
    useTopicsVocab ? [0, 1] : ['physics', 'simulation'],
    'https://example.org',
    'v1.0.0',
    3,
    80,
    0,
    `https://github.com/org/phys-repo-${i}`,
    '',
  ]);
  const raw = useTopicsVocab
    ? { v: 2, fields: new Array(21).fill('f'), topicsVocab: ['physics', 'simulation'], rows }
    : { v: 2, fields: new Array(21).fill('f'), rows };
  return { meta, raw, descZhMap: { 'org/phys-repo-0': '引力波分析库' } };
}

describe('chunked catalog worker & fallback hydration', () => {
  const originalWorker = globalThis.Worker;

  afterEach(() => {
    globalThis.Worker = originalWorker;
  });

  it('produces identical LoadedCatalog from hydrateCatalog and hydrateCatalogTimeSliced', async () => {
    const { meta, raw, descZhMap } = makeFixture(1650);
    const sync = hydrateCatalog(meta, raw, descZhMap);
    const sliced = await hydrateCatalogTimeSliced(meta, raw, descZhMap);

    expect(sliced.repos).toEqual(sync.repos);
    expect(sliced.repoByNameLower.size).toBe(sync.repoByNameLower.size);
    expect(Array.from(sliced.searchTextLoc.chunk)).toEqual(Array.from(sync.searchTextLoc.chunk));
    expect(Array.from(sliced.searchTextLoc.slot)).toEqual(Array.from(sync.searchTextLoc.slot));
    expect(sliced.searchText.length).toBe(sync.searchText.length);
  });

  it('streams batches with topicsVocab decoding from Worker and matches sync/time-sliced hydration', async () => {
    const { meta, raw, descZhMap } = makeFixture(30, true);
    const expected = hydrateCatalog(meta, raw, descZhMap);
    const sliced = await hydrateCatalogTimeSliced(meta, raw, descZhMap);
    const terminateSpy = vi.fn();

    class MockWorker {
      onmessage: ((e: MessageEvent<WorkerOutboundMessage>) => void) | null = null;
      onerror: ((e: ErrorEvent) => void) | null = null;
      onmessageerror: (() => void) | null = null;
      terminate = terminateSpy;
      postMessage(msg: WorkerInboundMessage) {
        if (msg.type === 'hydrate') {
          queueMicrotask(() => {
            const ctx = prepareHydrationContext(msg.meta, raw.rows.length, msg.descZhMap, raw.topicsVocab);
            const recordText: string[] = new Array(raw.rows.length);
            const repos = raw.rows.map((r, i) => hydrateRow(ctx, r, i, recordText));
            const { chunks, loc } = buildSearchChunks(recordText);

            this.onmessage?.({ data: { type: 'meta', totalRows: repos.length, tables: ctx.tables } } as MessageEvent);
            this.onmessage?.({ data: { type: 'rows', offset: 0, rows: repos } } as MessageEvent);
            this.onmessage?.({ data: { type: 'indices', chunkCount: chunks.length, chunk: loc.chunk, slot: loc.slot } } as MessageEvent);
            this.onmessage?.({ data: { type: 'search-chunks', startIndex: 0, chunks } } as MessageEvent);
            this.onmessage?.({ data: { type: 'done' } } as MessageEvent);
          });
        }
      }
    }

    globalThis.Worker = MockWorker as unknown as typeof Worker;
    const loaded = await fetchFullCatalogData(meta, descZhMap);

    expect(terminateSpy).toHaveBeenCalledTimes(1);
    expect(loaded.repos).toEqual(expected.repos);
    expect(sliced.repos).toEqual(expected.repos);
    expect(loaded.repos[0].topics).toEqual(['physics', 'simulation']);
    expect('searchMetaLower' in loaded.repos[0]).toBe(false);
    expect(loaded.searchText.length).toBe(expected.searchText.length);
  });

  it('streams batches from Worker and terminates on completion', async () => {
    const { meta, raw, descZhMap } = makeFixture(30);
    const expected = hydrateCatalog(meta, raw, descZhMap);
    const terminateSpy = vi.fn();

    class MockWorker {
      onmessage: ((e: MessageEvent<WorkerOutboundMessage>) => void) | null = null;
      onerror: ((e: ErrorEvent) => void) | null = null;
      onmessageerror: (() => void) | null = null;
      terminate = terminateSpy;
      postMessage(msg: WorkerInboundMessage) {
        if (msg.type === 'hydrate') {
          queueMicrotask(() => {
            const ctx = prepareHydrationContext(msg.meta, raw.rows.length, msg.descZhMap);
            const recordText: string[] = new Array(raw.rows.length);
            const repos = raw.rows.map((r, i) => hydrateRow(ctx, r, i, recordText));
            const { chunks, loc } = buildSearchChunks(recordText);

            this.onmessage?.({ data: { type: 'meta', totalRows: repos.length, tables: ctx.tables } } as MessageEvent);
            this.onmessage?.({ data: { type: 'rows', offset: 0, rows: repos } } as MessageEvent);
            this.onmessage?.({ data: { type: 'indices', chunkCount: chunks.length, chunk: loc.chunk, slot: loc.slot } } as MessageEvent);
            this.onmessage?.({ data: { type: 'search-chunks', startIndex: 0, chunks } } as MessageEvent);
            this.onmessage?.({ data: { type: 'done' } } as MessageEvent);
          });
        }
      }
    }

    globalThis.Worker = MockWorker as unknown as typeof Worker;
    const loaded = await fetchFullCatalogData(meta, descZhMap);

    expect(terminateSpy).toHaveBeenCalledTimes(1);
    expect(loaded.repos).toEqual(expected.repos);
    expect(loaded.searchText.length).toBe(expected.searchText.length);
  });

  it('terminates the active worker and rejects with AbortError on AbortController.abort()', async () => {
    const { meta, descZhMap } = makeFixture(10);
    const terminateSpy = vi.fn();

    class HangingWorker {
      onmessage: ((e: MessageEvent<WorkerOutboundMessage>) => void) | null = null;
      onerror: ((e: ErrorEvent) => void) | null = null;
      onmessageerror: (() => void) | null = null;
      terminate = terminateSpy;
      postMessage() {}
    }

    globalThis.Worker = HangingWorker as unknown as typeof Worker;
    const controller = new AbortController();
    const promise = fetchFullCatalogData(meta, descZhMap, controller.signal);
    controller.abort();

    await expect(promise).rejects.toMatchObject({ name: 'AbortError' });
    expect(terminateSpy).toHaveBeenCalledTimes(1);
  });
});
