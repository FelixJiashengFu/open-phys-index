// @vitest-environment jsdom
import { act, createRef } from 'react';
import { createRoot, type Root } from 'react-dom/client';
import { createInputController } from '@ui-sdk/react/input';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { hydrateCatalog, type LoadedCatalog } from '../data/loadCatalog';
import { t } from '../i18n/translations';
import type { CatalogMeta, Guide, WeeklyChangelog } from '../types/catalog';

let mockGuides: Guide[] = [];

vi.mock('../hooks/useGuides', () => ({
  useGuides: () => ({
    guides: mockGuides,
    failed: false,
    retry: vi.fn(),
  }),
}));

import { GuidesView } from '../components/GuidesView';
import { Hero } from '../components/Hero';
import { WeeklyView } from '../components/InsightsView';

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
      { name: 'Other', count: 1 },
    ],
    licenses: [
      { name: 'Unspecified', count: 0 },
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
      0, // langIdx: Python
      1, // licIdx: BSD-3-Clause
      25,
      '2026-01-01',
      0, // flags
      0, // primaryDomIdx
      1, // domMask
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
      'org/other-lang-tool',
      'Tool with Other language',
      1,
      0,
      1, // langIdx: Other
      2, // licIdx: MIT
      0,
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
      75,
      0,
      'https://github.com/org/other-lang-tool',
      '',
    ],
  ];

  return hydrateCatalog(meta, { v: 2, fields: [], rows }, {});
}

function buildGuides(): Guide[] {
  return [
    {
      id: 'quantum-open-systems',
      domain: 'quantum',
      title_en: 'Simulate open quantum systems',
      title_zh: '模拟开放量子系统',
      goal_en: 'Run Lindblad master equation workflows.',
      goal_zh: '运行林德布拉德主方程工作流。',
      steps: [
        {
          tool: 'qutip/qutip',
          use_en: 'Solve master equations',
          use_zh: '求解主方程',
        },
        {
          tool: 'org/other-lang-tool',
          use_en: 'Post-process trajectories',
          use_zh: '后处理轨迹',
        },
        {
          tool: 'org/pending-tool',
          use_en: 'Optional extension',
          use_zh: '可选扩展',
        },
      ],
    },
    {
      id: 'quantum-circuits',
      domain: 'quantum',
      title_en: 'Build quantum circuits',
      title_zh: '构建量子电路',
      goal_en: 'Design and simulate circuits.',
      goal_zh: '设计和模拟量子电路。',
      steps: [
        {
          tool: 'qutip/qutip',
          use_en: 'Prototype operators',
          use_zh: '原型算符',
        },
      ],
    },
  ];
}

function buildChangelog(): WeeklyChangelog {
  const summary = {
    date: '2026-01-01',
    mode: 'weekly',
    total_repos: 2,
    new_count: 1,
    rising_count: 1,
  };
  return {
    generated_at: '2026-01-01T00:00:00Z',
    run_mode: 'weekly',
    summary,
    new_repos: [
      {
        full_name: 'qutip/qutip',
        url: 'https://github.com/qutip/qutip',
        stars: 2450,
        stars_delta: 25,
        language: 'Python',
        desc: 'Quantum Toolbox in Python',
        domain: 'quantum',
        platform: 'github',
        release_tag: 'v5.0.0',
        release_date: '2026-01-01',
        pushed_days: 1,
        created_date: '2015-01-01',
        flags: 0,
      },
    ],
    rising_repos: [
      {
        full_name: 'qutip/qutip',
        url: 'https://github.com/qutip/qutip',
        stars: 2450,
        stars_delta: 25,
        language: 'Python',
        desc: 'Quantum Toolbox in Python',
        domain: 'quantum',
        platform: 'github',
        release_tag: 'v5.0.0',
        release_date: '2026-01-01',
        pushed_days: 1,
        created_date: '2015-01-01',
        flags: 0,
      },
    ],
    recent_releases: [],
    niche_highlights: [],
    sync_history: [
      {
        date: '2026-01-01',
        mode: 'weekly',
        total_repos: 2,
        new_count: 1,
        rising_count: 1,
      },
    ],
  };
}

function createMatchMediaMock(initialMatches: boolean) {
  let matches = initialMatches;
  const listeners = new Set<(event: MediaQueryListEvent) => void>();

  const mql = {
    get matches() {
      return matches;
    },
    media: '(min-width: 1024px)',
    onchange: null,
    addEventListener: vi.fn((type: string, cb: EventListenerOrEventListenerObject) => {
      if (type === 'change' && typeof cb === 'function') {
        listeners.add(cb as (event: MediaQueryListEvent) => void);
      }
    }),
    removeEventListener: vi.fn((type: string, cb: EventListenerOrEventListenerObject) => {
      if (type === 'change' && typeof cb === 'function') {
        listeners.delete(cb as (event: MediaQueryListEvent) => void);
      }
    }),
    addListener: vi.fn(),
    removeListener: vi.fn(),
    dispatchEvent: vi.fn(),
  } as unknown as MediaQueryList;

  const mockFn = vi.fn().mockImplementation((query: string) => ({
    ...mql,
    get matches() {
      return query === '(min-width: 1024px)' ? matches : false;
    },
    media: query,
    addEventListener: mql.addEventListener,
    removeEventListener: mql.removeEventListener,
    addListener: mql.addListener,
    removeListener: mql.removeListener,
  }));

  const setMatches = (next: boolean) => {
    matches = next;
    const event = { matches: next, media: '(min-width: 1024px)' } as MediaQueryListEvent;
    listeners.forEach((cb) => cb(event));
  };

  return { mockFn, setMatches };
}

describe('GuidesView and WeeklyView accessibility semantics', () => {
  let container: HTMLDivElement;
  let root: Root;
  let originalMatchMedia: typeof window.matchMedia | undefined;

  beforeEach(() => {
    (globalThis as Record<string, unknown>).IS_REACT_ACT_ENVIRONMENT = true;
    mockGuides = buildGuides();
    originalMatchMedia = window.matchMedia;
    Element.prototype.scrollIntoView = vi.fn();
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
    if (originalMatchMedia === undefined) {
      delete (window as { matchMedia?: typeof window.matchMedia }).matchMedia;
    } else {
      window.matchMedia = originalMatchMedia;
    }
    vi.restoreAllMocks();
  });

  it('maintains a single h1 across Hero + GuidesView and nests GuideDetail under h2 -> h3', () => {
    const { mockFn } = createMatchMediaMock(true);
    window.matchMedia = mockFn;
    const catalog = buildCatalog();
    const searchController = createInputController();

    act(() => {
      root.render(
        <>
          <Hero
            lang="en"
            meta={catalog.meta}
            platforms={catalog.platforms}
            version="1.0.0"
            activeTab="guides"
            onChangeTab={vi.fn()}
            query=""
            onQueryChange={vi.fn()}
            resetVersion={0}
            searchController={searchController}
            searchAnchorRef={createRef<HTMLDivElement>()}
            onSelectNiche={vi.fn()}
            onSelectBeyondGithub={vi.fn()}
          />
          <GuidesView
            catalog={catalog}
            lang="en"
            activeGuideId=""
            onSelectGuide={vi.fn()}
            onInspect={vi.fn()}
            onFilterDomain={vi.fn()}
          />
        </>,
      );
    });

    const h1s = container.querySelectorAll('h1');
    expect(h1s).toHaveLength(1);

    const h2s = container.querySelectorAll('h2');
    expect(h2s).toHaveLength(1);
    expect(h2s[0].textContent).toBe(t('en', 'guidesTitle'));

    const guideHeading = container.querySelector('#guide-title');
    expect(guideHeading?.tagName).toBe('H3');
    expect(guideHeading?.getAttribute('tabindex')).toBe('-1');
    expect(guideHeading?.textContent).toBe('Simulate open quantum systems');

    const article = container.querySelector('article[aria-labelledby="guide-title"]');
    expect(article).not.toBeNull();
  });

  it('renders MetricCounter with aria-hidden star glyph, localized sr-only units, and aria-hidden separators', () => {
    const { mockFn } = createMatchMediaMock(true);
    window.matchMedia = mockFn;
    const catalog = buildCatalog();

    act(() => {
      root.render(
        <GuidesView
          catalog={catalog}
          lang="en"
          isHydratingFull={false}
          activeGuideId="quantum-open-systems"
          onSelectGuide={vi.fn()}
          onInspect={vi.fn()}
          onFilterDomain={vi.fn()}
        />,
      );
    });

    const stepItems = Array.from(container.querySelectorAll('article ol > li'));
    expect(stepItems).toHaveLength(3);

    // Step 1: repo with language=Python and license=BSD-3-Clause
    const firstMeta = stepItems[0].querySelector('div.min-w-0 span.font-mono-num') as HTMLElement;
    const firstHiddenSpans = Array.from(firstMeta.querySelectorAll('[aria-hidden="true"]'));
    expect(firstHiddenSpans.map((el) => el.textContent)).toEqual(['★', ' · ', ' · ']);
    expect(firstMeta.querySelector('.sr-only')?.textContent?.trim()).toBe('stars');
    expect(firstMeta.textContent).toContain('2,450');
    expect(firstMeta.textContent).toContain('Python');
    expect(firstMeta.textContent).toContain('BSD-3-Clause');

    // Step 2: repo with stars=1 (singular), language='Other' (omitted), license='MIT'
    const secondMeta = stepItems[1].querySelector('div.min-w-0 span.font-mono-num') as HTMLElement;
    const secondHiddenSpans = Array.from(secondMeta.querySelectorAll('[aria-hidden="true"]'));
    expect(secondHiddenSpans.map((el) => el.textContent)).toEqual(['★', ' · ']);
    expect(secondMeta.querySelector('.sr-only')?.textContent?.trim()).toBe('star');
    expect(secondMeta.textContent).not.toContain('Other');
    expect(secondMeta.textContent).toContain('MIT');

    // Step 3: pending repo (not hydrating) shows pending tool fallback
    const thirdMeta = stepItems[2].querySelector('div.min-w-0 span.font-mono-num') as HTMLElement;
    expect(thirdMeta.textContent).toBe(t('en', 'guidesPendingTool'));

    // Re-render in Chinese while hydrating full catalog
    act(() => {
      root.render(
        <GuidesView
          catalog={catalog}
          lang="zh"
          isHydratingFull={true}
          activeGuideId="quantum-open-systems"
          onSelectGuide={vi.fn()}
          onInspect={vi.fn()}
          onFilterDomain={vi.fn()}
        />,
      );
    });

    const zhStepItems = Array.from(container.querySelectorAll('article ol > li'));
    expect(zhStepItems[0].querySelector('.sr-only')?.textContent?.trim()).toBe('星标');
    expect(zhStepItems[2].querySelector('div.min-w-0 span.font-mono-num')?.textContent).toBe('');
  });

  it('sets aria-current="true" on default desktop guide, omits on mobile without selection, and handles missing matchMedia', () => {
    const catalog = buildCatalog();
    const { mockFn, setMatches } = createMatchMediaMock(true);
    window.matchMedia = mockFn;

    // Desktop with empty activeGuideId -> guides[0] has aria-current="true"
    act(() => {
      root.render(
        <GuidesView
          catalog={catalog}
          lang="en"
          activeGuideId=""
          onSelectGuide={vi.fn()}
          onInspect={vi.fn()}
          onFilterDomain={vi.fn()}
        />,
      );
    });

    const getNavButtons = () => Array.from(container.querySelectorAll('nav button'));
    expect(getNavButtons()).toHaveLength(2);
    expect(getNavButtons()[0].getAttribute('aria-current')).toBe('true');
    expect(getNavButtons()[1].getAttribute('aria-current')).toBeNull();

    // Media query transitions to mobile (< 1024px) -> no aria-current when activeGuideId is empty
    act(() => {
      setMatches(false);
    });
    expect(getNavButtons()[0].getAttribute('aria-current')).toBeNull();
    expect(getNavButtons()[1].getAttribute('aria-current')).toBeNull();

    // Mobile with explicit activeGuideId -> chosen guide has aria-current="true"
    act(() => {
      root.render(
        <GuidesView
          catalog={catalog}
          lang="en"
          activeGuideId="quantum-circuits"
          onSelectGuide={vi.fn()}
          onInspect={vi.fn()}
          onFilterDomain={vi.fn()}
        />,
      );
    });
    expect(getNavButtons()[0].getAttribute('aria-current')).toBeNull();
    expect(getNavButtons()[1].getAttribute('aria-current')).toBe('true');

    // Missing window.matchMedia defaults isDesktop to false without throwing
    act(() => {
      root.unmount();
    });
    delete (window as { matchMedia?: typeof window.matchMedia }).matchMedia;
    root = createRoot(container);

    act(() => {
      root.render(
        <GuidesView
          catalog={catalog}
          lang="en"
          activeGuideId=""
          onSelectGuide={vi.fn()}
          onInspect={vi.fn()}
          onFilterDomain={vi.fn()}
        />,
      );
    });
    expect(getNavButtons()[0].getAttribute('aria-current')).toBeNull();
    expect(getNavButtons()[1].getAttribute('aria-current')).toBeNull();
  });

  it('nests DigestColumn and sync history headings as h3 under WeeklyView h2', () => {
    const catalog = buildCatalog();
    const changelog = buildChangelog();

    act(() => {
      root.render(
        <WeeklyView
          changelog={changelog}
          catalog={catalog}
          lang="en"
          bilingualDesc={false}
          onJumpToRepo={vi.fn()}
        />,
      );
    });

    expect(container.querySelectorAll('h1')).toHaveLength(0);

    const h2s = container.querySelectorAll('h2');
    expect(h2s).toHaveLength(1);
    expect(h2s[0].textContent).toBe(t('en', 'weeklyTitle'));

    const h3s = Array.from(container.querySelectorAll('h3'));
    expect(h3s).toHaveLength(5);
    expect(h3s.map((h) => h.textContent)).toEqual([
      t('en', 'weeklyRisingSection'),
      t('en', 'weeklyReleaseSection'),
      t('en', 'weeklyNicheSection'),
      t('en', 'weeklyNewSection'),
      t('en', 'syncHistoryTitle'),
    ]);
  });
});
