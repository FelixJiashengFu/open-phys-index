// @vitest-environment jsdom
import { act, createRef } from 'react';
import { createRoot, type Root } from 'react-dom/client';
import { createInputController } from '@ui-sdk/react/input';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { Hero } from '../components/Hero';
import { InsightsView } from '../components/InsightsView';
import { LiveAnnouncerProvider } from '../components/LiveAnnouncer';
import { LoadingView } from '../components/StatusViews';
import { hydrateCatalog, type LoadedCatalog } from '../data/loadCatalog';
import { t } from '../i18n/translations';
import type { CatalogMeta } from '../types/catalog';

function buildCatalog(): LoadedCatalog {
  const meta: CatalogMeta = {
    v: 2,
    generated_at: '2026-01-01T00:00:00Z',
    next_scheduled_sync: '2026-01-08T00:00:00Z',
    run_mode: 'full',
    total_repos: 2,
    total_candidates_scanned: 2,
    filtered_out_count: 0,
    weekly_new_count: 1,
    weekly_rising_count: 1,
    niche_gems_count: 1,
    domains: [
      {
        id: 'quantum',
        name_zh: '量子物理',
        name_en: 'Quantum Physics',
        desc_zh: '量子工具',
        desc_en: 'Quantum tools',
        icon: 'atom',
        count: 2,
        subcategories: [
          { id: 'quantum-sim', name_zh: '量子模拟', name_en: 'Quantum Simulation', count: 2 },
        ],
      },
    ],
    platforms: [
      { id: 'github', name_zh: 'GitHub', name_en: 'GitHub', count: 2 },
    ],
    languages: [
      { name: 'Python', count: 1 },
      { name: 'C++', count: 1 },
    ],
    licenses: [
      { name: 'BSD-3-Clause', count: 1 },
      { name: 'MIT', count: 1 },
    ],
    sources: ['github_search'],
    channel_stats: { github_search: 2 },
  };

  const rows = [
    [
      'qutip/qutip',
      'Quantum Toolbox in Python',
      2450,
      700,
      0,
      0,
      25,
      '2026-01-01',
      0,
      0,
      1,
      [0],
      1,
      ['quantum'],
      'https://qutip.org',
      'v5.0.0',
      0,
      92,
      0,
      'https://github.com/qutip/qutip',
      '',
    ],
    [
      'org/cpp-physics',
      'C++ Physics Simulation Library',
      120,
      20,
      1,
      1,
      5,
      '2026-01-01',
      0,
      0,
      1,
      [0],
      1,
      ['quantum'],
      '',
      '',
      0,
      78,
      0,
      'https://github.com/org/cpp-physics',
      '',
    ],
  ];

  return hydrateCatalog(meta, { v: 2, fields: [], rows }, {});
}

function getHeadingLevels(rootEl: HTMLElement): number[] {
  return Array.from(rootEl.querySelectorAll('h1, h2, h3, h4, h5, h6')).map((el) =>
    Number(el.tagName.slice(1)),
  );
}

describe('Heading hierarchy (WCAG 2.2 SC 1.3.1)', () => {
  let container: HTMLDivElement;
  let root: Root;

  beforeEach(() => {
    (globalThis as Record<string, unknown>).IS_REACT_ACT_ENVIRONMENT = true;
    HTMLCanvasElement.prototype.getContext = vi.fn(() => null) as unknown as typeof HTMLCanvasElement.prototype.getContext;
    container = document.createElement('div');
    document.body.appendChild(container);
    root = createRoot(container);
  });

  afterEach(() => {
    act(() => {
      root.unmount();
    });
    container.remove();
    vi.restoreAllMocks();
  });

  it('renders h1 in full-page LoadingView by default', () => {
    act(() => {
      root.render(
        <LiveAnnouncerProvider>
          <LoadingView lang="en" />
        </LiveAnnouncerProvider>,
      );
    });

    const h1s = container.querySelectorAll('h1');
    expect(h1s).toHaveLength(1);
    expect(h1s[0].textContent).toBe(t('en', 'loadingTitle'));
    expect(container.querySelectorAll('h2')).toHaveLength(0);
  });

  it('renders h2 in inline LoadingView so Hero remains the sole h1 during lazy tab loading', () => {
    const catalog = buildCatalog();
    const searchController = createInputController();

    act(() => {
      root.render(
        <LiveAnnouncerProvider>
          <Hero
            lang="en"
            meta={catalog.meta}
            platforms={catalog.platforms}
            version="1.0.0"
            activeTab="insights"
            onChangeTab={vi.fn()}
            query=""
            onQueryChange={vi.fn()}
            resetVersion={0}
            searchController={searchController}
            searchAnchorRef={createRef<HTMLDivElement>()}
            onSelectNiche={vi.fn()}
            onSelectBeyondGithub={vi.fn()}
          />
          <main id="main-content">
            <LoadingView lang="en" inline />
          </main>
        </LiveAnnouncerProvider>,
      );
    });

    expect(container.querySelectorAll('h1')).toHaveLength(1);
    const mainH2s = container.querySelectorAll('main h2');
    expect(mainH2s).toHaveLength(1);
    expect(mainH2s[0].textContent).toBe(t('en', 'loadingTitle'));
    expect(container.querySelectorAll('main h1')).toHaveLength(0);
  });

  it('renders InsightsView with h2 view title, h3 child analytics cards, and valid aria-labelledby links', () => {
    const catalog = buildCatalog();
    const searchController = createInputController();

    act(() => {
      root.render(
        <LiveAnnouncerProvider>
          <Hero
            lang="en"
            meta={catalog.meta}
            platforms={catalog.platforms}
            version="1.0.0"
            activeTab="insights"
            onChangeTab={vi.fn()}
            query=""
            onQueryChange={vi.fn()}
            resetVersion={0}
            searchController={searchController}
            searchAnchorRef={createRef<HTMLDivElement>()}
            onSelectNiche={vi.fn()}
            onSelectBeyondGithub={vi.fn()}
          />
          <main id="main-content">
            <InsightsView
              catalog={catalog}
              lang="en"
              onFilterPlatform={vi.fn()}
              onFilterDomain={vi.fn()}
              onFilterLang={vi.fn()}
              onFilterSource={vi.fn()}
              onFilterLicense={vi.fn()}
            />
          </main>
        </LiveAnnouncerProvider>,
      );
    });

    expect(container.querySelectorAll('h1')).toHaveLength(1);
    expect(container.querySelectorAll('main h1')).toHaveLength(0);

    const h2s = Array.from(container.querySelectorAll('main h2'));
    expect(h2s).toHaveLength(1);
    expect(h2s[0].textContent).toBe(t('en', 'insightsTitle'));

    const h3s = Array.from(container.querySelectorAll('main h3'));
    expect(h3s.map((h) => h.textContent)).toEqual([
      t('en', 'platformDistTitle'),
      t('en', 'domainDistTitle'),
      t('en', 'langDistTitle'),
      t('en', 'channelDistTitle'),
      t('en', 'lorenzCardTitle'),
      t('en', 'qualityHistTitle'),
      t('en', 'licenseDistTitle'),
      t('en', 'reliabilityTitle'),
    ]);

    // Verify no skipped heading levels
    const levels = getHeadingLevels(container);
    for (let i = 1; i < levels.length; i += 1) {
      expect(levels[i] - levels[i - 1]).toBeLessThanOrEqual(1);
    }

    // Verify SVG aria-labelledby links resolve to valid h3 elements
    const svgs = Array.from(container.querySelectorAll('main svg[role="img"]'));
    expect(svgs).toHaveLength(2);
    const labelledTexts = svgs.map((svg) => {
      const id = svg.getAttribute('aria-labelledby');
      expect(id).toBeTruthy();
      const target = document.getElementById(id!);
      expect(target?.tagName).toBe('H3');
      return target?.textContent;
    });
    expect(labelledTexts).toEqual([
      t('en', 'lorenzCardTitle'),
      t('en', 'qualityHistTitle'),
    ]);
  });
});
