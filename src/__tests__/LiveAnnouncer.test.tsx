// @vitest-environment jsdom
import { act } from 'react';
import { createRoot, type Root } from 'react-dom/client';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { LiveAnnouncerProvider, useLiveAnnouncer } from '../components/LiveAnnouncer';
import { RepoDrawer } from '../components/RepoDrawer';
import { GuidesView } from '../components/GuidesView';
import { hydrateCatalog, type LoadedCatalog } from '../data/loadCatalog';
import type { CatalogMeta } from '../types/catalog';

const mockUseGuides = vi.fn();

vi.mock('../hooks/useGuides', () => ({
  useGuides: (...args: unknown[]) => mockUseGuides(...args),
}));

function buildMinimalCatalog(): LoadedCatalog {
  const meta: CatalogMeta = {
    v: 2,
    generated_at: '2026-01-01T00:00:00Z',
    next_scheduled_sync: '2026-01-08T00:00:00Z',
    run_mode: 'full',
    total_repos: 1,
    total_candidates_scanned: 1,
    filtered_out_count: 0,
    weekly_new_count: 1,
    weekly_rising_count: 1,
    niche_gems_count: 0,
    domains: [
      {
        id: 'core',
        name_zh: '核心领域',
        name_en: 'Core Domain',
        desc_zh: '核心测试领域',
        desc_en: 'Core test domain',
        icon: 'cpu',
        count: 1,
        subcategories: [{ id: 'core-sub', name_zh: '子类', name_en: 'Subcategory', count: 1 }],
      },
    ],
    platforms: [{ id: 'github', name_zh: 'GitHub', name_en: 'GitHub', count: 1 }],
    languages: [{ name: 'Python', count: 1 }],
    licenses: [{ name: 'MIT', count: 1 }],
    sources: ['github_search'],
    channel_stats: { github_search: 1 },
  };

  const rows = [
    [
      'org/physics-solver',
      'Physics differential equation solver',
      500,
      20,
      40,
      0,
      0,
      '2026-01-01',
      '2020-01-01',
      1,
      [0],
      1,
      ['physics'],
      'https://example.org',
      'v1.0.0',
      0,
      80,
      0,
      'https://github.com/org/physics-solver',
      'pip install physics-solver',
    ],
  ];

  return hydrateCatalog(meta, { v: 2, fields: [], rows }, {});
}

describe('LiveAnnouncerProvider and view live regions (open-phys-index)', () => {
  let rootContainer: HTMLDivElement;
  let root: Root | null = null;
  let rafQueue: Array<FrameRequestCallback> = [];
  let originalRaf: typeof window.requestAnimationFrame;
  let originalCancelRaf: typeof window.cancelAnimationFrame;

  const flushRaf = () => {
    const callbacks = rafQueue.splice(0, rafQueue.length);
    for (const cb of callbacks) cb(16);
  };

  beforeEach(() => {
    (globalThis as { IS_REACT_ACT_ENVIRONMENT?: boolean }).IS_REACT_ACT_ENVIRONMENT = true;
    rafQueue = [];
    originalRaf = window.requestAnimationFrame;
    originalCancelRaf = window.cancelAnimationFrame;
    window.requestAnimationFrame = (cb: FrameRequestCallback) => {
      rafQueue.push(cb);
      return rafQueue.length;
    };
    window.cancelAnimationFrame = () => {};

    rootContainer = document.createElement('div');
    rootContainer.id = 'root';
    document.body.appendChild(rootContainer);
    HTMLElement.prototype.scrollTo = vi.fn();
    mockUseGuides.mockReturnValue({ guides: [], failed: false, retry: vi.fn() });
  });

  afterEach(() => {
    if (root) {
      act(() => {
        root!.unmount();
      });
      root = null;
    }
    rootContainer.remove();
    window.requestAnimationFrame = originalRaf;
    window.cancelAnimationFrame = originalCancelRaf;
    vi.restoreAllMocks();
  });

  it('portals role="status" and role="alert" as direct children of document.body outside #root', () => {
    function Harness() {
      const { announce } = useLiveAnnouncer();
      return (
        <button type="button" onClick={() => announce('Saved', 'polite')}>
          Trigger
        </button>
      );
    }

    root = createRoot(rootContainer);
    act(() => {
      root!.render(
        <LiveAnnouncerProvider>
          <Harness />
        </LiveAnnouncerProvider>
      );
    });

    const status = document.body.querySelector(':scope > [role="status"]');
    const alert = document.body.querySelector(':scope > [role="alert"]');

    expect(status).not.toBeNull();
    expect(alert).not.toBeNull();
    expect(rootContainer.contains(status)).toBe(false);
    expect(rootContainer.contains(alert)).toBe(false);
    expect(status?.getAttribute('aria-live')).toBe('polite');
    expect(status?.getAttribute('aria-atomic')).toBe('true');
    expect(alert?.getAttribute('aria-live')).toBe('assertive');
    expect(alert?.getAttribute('aria-atomic')).toBe('true');
  });

  it('keeps live regions outside inert #root and announces copy success and failure from RepoDrawer', async () => {
    const catalog = buildMinimalCatalog();
    const repo = catalog.repos[0];
    const writeText = vi.fn().mockResolvedValueOnce(undefined).mockRejectedValueOnce(new Error('denied'));
    Object.defineProperty(navigator, 'clipboard', {
      configurable: true,
      value: { writeText },
    });

    root = createRoot(rootContainer);
    act(() => {
      root!.render(
        <LiveAnnouncerProvider>
          <RepoDrawer
            repo={repo}
            catalog={catalog}
            lang="en"
            onClose={vi.fn()}
            onInspect={vi.fn()}
            onSelectDomain={vi.fn()}
            onOpenGuide={vi.fn()}
          />
        </LiveAnnouncerProvider>
      );
    });

    expect(rootContainer.getAttribute('aria-hidden')).toBe('true');
    expect((rootContainer as HTMLElement & { inert?: boolean }).inert).toBe(true);

    const status = document.body.querySelector(':scope > [role="status"]');
    const alert = document.body.querySelector(':scope > [role="alert"]');
    expect(status).not.toBeNull();
    expect(alert).not.toBeNull();
    expect(rootContainer.contains(status)).toBe(false);
    expect(rootContainer.contains(alert)).toBe(false);

    const copyBtn = document.body.querySelector('[role="dialog"] button[aria-label*="Copy"]') as HTMLButtonElement | null;
    expect(copyBtn).not.toBeNull();

    // First click: copy succeeds -> polite status announcement
    await act(async () => {
      copyBtn!.click();
      await Promise.resolve();
    });
    act(() => {
      flushRaf();
    });
    expect(status?.textContent).toContain('git clone https://github.com/org/physics-solver.git');

    // Second click: copy fails -> assertive alert announcement
    await act(async () => {
      copyBtn!.click();
      await Promise.resolve();
    });
    act(() => {
      flushRaf();
    });
    expect(alert?.textContent?.trim().length).toBeGreaterThan(0);
  });

  it('exposes guidesLoadError with role="alert" and keeps retry button focusable in GuidesView', () => {
    const retry = vi.fn();
    mockUseGuides.mockReturnValue({ guides: [], failed: true, retry });
    const catalog = buildMinimalCatalog();

    root = createRoot(rootContainer);
    act(() => {
      root!.render(
        <GuidesView
          catalog={catalog}
          lang="en"
          activeGuideId=""
          onSelectGuide={vi.fn()}
          onInspect={vi.fn()}
          onFilterDomain={vi.fn()}
        />
      );
    });

    const alertEl = rootContainer.querySelector('[role="alert"]');
    expect(alertEl).not.toBeNull();
    expect(alertEl?.textContent?.trim().length).toBeGreaterThan(0);

    const retryBtn = Array.from(rootContainer.querySelectorAll('button')).find((b) =>
      b.textContent?.toLowerCase().includes('retry')
    );
    expect(retryBtn).toBeDefined();
    expect(alertEl?.contains(retryBtn!)).toBe(false);
    expect(retryBtn?.getAttribute('aria-hidden')).toBeNull();
    retryBtn?.click();
    expect(retry).toHaveBeenCalledTimes(1);
  });
});
