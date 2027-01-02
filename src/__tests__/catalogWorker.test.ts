// @vitest-environment jsdom
import { afterEach, describe, expect, it, vi } from 'vitest';
import {
  hydrateCatalog,
  hydrateCatalogTimeSliced,
} from '../data/catalogHydration';
import {
  createCatalogWorkerHandler,
  formatReposAsJson,
  type WorkerInboundMessage,
  type WorkerOutboundMessage,
} from '../data/catalogWorker';
import { resolveInsightsAnalytics } from '../data/insightsAnalytics';
import { fetchFullCatalogData } from '../data/loadCatalog';
import { DEFAULT_FILTERS, exportReposAsCsv, filterAndSortRepos, findSimilarRepos } from '../data/searchEngine';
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
    i === 1 ? 'gkeyllorg/gkeyll' : `org/phys-repo-${i}`,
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
    i === 1 ? 'https://github.com/gkeyllorg/gkeyll' : `https://github.com/org/phys-repo-${i}`,
    '',
  ]);
  const raw = useTopicsVocab
    ? { v: 2, fields: new Array(21).fill('f'), topicsVocab: ['physics', 'simulation'], rows }
    : { v: 2, fields: new Array(21).fill('f'), rows };
  return { meta, raw, descZhMap: { 'org/phys-repo-0': '引力波分析库' } };
}

function createInProcessMockWorker(
  raw: ReturnType<typeof makeFixture>['raw'],
  onOutbound?: (msg: WorkerOutboundMessage) => void,
  terminateSpy = vi.fn(),
) {
  return class MockWorker {
    onmessage: ((e: MessageEvent<WorkerOutboundMessage>) => void) | null = null;
    onerror: ((e: ErrorEvent) => void) | null = null;
    onmessageerror: (() => void) | null = null;
    terminate = terminateSpy;
    private handle = createCatalogWorkerHandler(
      (msg) => {
        onOutbound?.(msg);
        const cloned = structuredClone(msg);
        queueMicrotask(() => {
          this.onmessage?.({ data: cloned } as MessageEvent<WorkerOutboundMessage>);
        });
      },
      async () => structuredClone(raw),
    );
    postMessage(msg: WorkerInboundMessage) {
      this.handle(structuredClone(msg));
    }
  };
}

describe('worker-resident catalog queries & fallback hydration', () => {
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

  it('keeps catalog resident in Worker with topicsVocab decoding, seed aliases, and full RPC parity', async () => {
    const { meta, raw, descZhMap } = makeFixture(30, true);
    const expected = hydrateCatalog(meta, raw, descZhMap);
    const sliced = await hydrateCatalogTimeSliced(meta, raw, descZhMap);
    const outboundMessages: WorkerOutboundMessage[] = [];
    const terminateSpy = vi.fn();

    globalThis.Worker = createInProcessMockWorker(
      raw,
      (msg) => outboundMessages.push(msg),
      terminateSpy,
    ) as unknown as typeof Worker;

    const controller = new AbortController();
    const loaded = await fetchFullCatalogData(meta, descZhMap, controller.signal);

    expect(outboundMessages.map((m) => m.type)).toEqual(['ready']);
    expect(loaded.repos.length).toBe(0);
    expect(loaded.repoByNameLower.size).toBe(0);
    expect(loaded.workerClient).toBeDefined();
    expect(terminateSpy).not.toHaveBeenCalled();
    expect(sliced.repos).toEqual(expected.repos);

    const queryFilters = { ...DEFAULT_FILTERS, q: '引力波' };
    const queryRes = await loaded.workerClient!.query(queryFilters, 1, 10);
    const expectedFiltered = filterAndSortRepos(expected, queryFilters);
    expect(queryRes.totalCount).toBe(expectedFiltered.length);
    expect(queryRes.pageSlice).toEqual(expectedFiltered.slice(0, 10));
    expect(queryRes.pageSlice[0].topics).toEqual(['physics', 'simulation']);
    expect('searchMetaLower' in queryRes.pageSlice[0]).toBe(false);

    // Verify applySeedAliases parity: old alias ammarhakim/gkylzero resolves to gkeyllorg/gkeyll.
    const lookedUp = await loaded.workerClient!.lookupByNames([
      'ORG/PHYS-REPO-0',
      'ammarhakim/gkylzero',
      'missing/repo',
    ]);
    expect(lookedUp.size).toBe(2);
    expect(lookedUp.get('org/phys-repo-0')).toEqual(expected.repoByNameLower.get('org/phys-repo-0'));
    expect(lookedUp.get('ammarhakim/gkylzero')).toEqual(expected.repoByNameLower.get('ammarhakim/gkylzero'));
    expect(lookedUp.get('ammarhakim/gkylzero')?.fullNameLower).toBe('gkeyllorg/gkeyll');

    const similar = await loaded.workerClient!.findSimilar('org/phys-repo-0', 6);
    expect(similar).toEqual(findSimilarRepos(expected, expected.repos[0], 6));

    const csvExport = await loaded.workerClient!.exportMatches(queryFilters, 'csv', 5000);
    expect(csvExport.exportedCount).toBe(expectedFiltered.length);
    expect(csvExport.totalCount).toBe(expectedFiltered.length);
    expect(csvExport.content).toBe(exportReposAsCsv(expected, expectedFiltered));

    const jsonExport = await loaded.workerClient!.exportMatches(queryFilters, 'json', 5000);
    expect(jsonExport.content).toBe(formatReposAsJson(expectedFiltered));

    const analytics = await loaded.workerClient!.getAnalytics();
    expect(analytics).toEqual(resolveInsightsAnalytics(expected.meta, expected.repos));

    controller.abort();
    expect(terminateSpy).toHaveBeenCalledTimes(1);
    await expect(loaded.workerClient!.query(DEFAULT_FILTERS, 1, 10)).rejects.toThrow();
  });

  it('matches out-of-order RPC responses strictly by requestId', async () => {
    const { meta, raw, descZhMap } = makeFixture(20);
    const terminateSpy = vi.fn();

    class OutOfOrderMockWorker {
      onmessage: ((e: MessageEvent<WorkerOutboundMessage>) => void) | null = null;
      onerror: ((e: ErrorEvent) => void) | null = null;
      onmessageerror: (() => void) | null = null;
      terminate = terminateSpy;
      private delayed: WorkerOutboundMessage | null = null;
      private handle = createCatalogWorkerHandler(
        (msg) => {
          const cloned = structuredClone(msg);
          if (cloned.type === 'queryResult' && cloned.requestId === 1) {
            this.delayed = cloned;
            return;
          }
          queueMicrotask(() => {
            this.onmessage?.({ data: cloned } as MessageEvent<WorkerOutboundMessage>);
            if (cloned.type === 'queryResult' && cloned.requestId === 2 && this.delayed) {
              const first = this.delayed;
              this.delayed = null;
              queueMicrotask(() => {
                this.onmessage?.({ data: first } as MessageEvent<WorkerOutboundMessage>);
              });
            }
          });
        },
        async () => structuredClone(raw),
      );
      postMessage(msg: WorkerInboundMessage) {
        this.handle(structuredClone(msg));
      }
    }

    globalThis.Worker = OutOfOrderMockWorker as unknown as typeof Worker;
    const loaded = await fetchFullCatalogData(meta, descZhMap);

    const p1 = loaded.workerClient!.query({ ...DEFAULT_FILTERS, q: 'phys-repo-0' }, 1, 10);
    const p2 = loaded.workerClient!.query({ ...DEFAULT_FILTERS, q: 'package' }, 1, 10);

    const [r1, r2] = await Promise.all([p1, p2]);
    expect(r1.totalCount).toBe(1);
    expect(r2.totalCount).toBe(18);

    loaded.workerClient!.dispose();
    expect(terminateSpy).toHaveBeenCalledTimes(1);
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
