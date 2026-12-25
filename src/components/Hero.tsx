import { useEffect, useRef, useState } from 'react';
import { Search } from 'lucide-react';
import type { InputController } from '@ui-sdk/react/input';
import { GlassInput } from '@/components/liquid-glass/glass-input';
import { GlassTabs } from '@/components/liquid-glass/glass-tabs';
import { t } from '../i18n/translations';
import type { CatalogMeta, Lang, PlatformMeta, ViewTab } from '../types/catalog';
import { Column } from './Frame';

/*
 * The one place colour lives in the chrome: a flat mosaic of particle-zoo tiles for the glass
 * search field and the view switch to bend. Quarks violet, leptons green, gauge bosons red,
 * the Higgs yellow, hadrons blue, constants cyan and nuclei orange — the Standard Model chart's
 * colour code. Plain DOM and flat colour only (the glass engine's DOM snapshot cannot see
 * gradients, masks or filters); each tile fades by its own opacity.
 */
const COLS = 17;
const ROWS = 5;
const Q = '#bf5af2';
const L = '#30d158';
const B = '#ff375f';
const HIGGS = '#ffd60a';
const HAD = '#0a84ff';
const K = '#64d2ff';
const NUC = '#ff9f0a';
const ELEMENTS: [string, string][] = [
  ['u', Q], ['e', L], ['γ', B], ['H', HIGGS], ['p', HAD], ['ħ', K], ['d', Q], ['μ', L], ['g', B], ['n', HAD],
  ['c', Q], ['τ', L], ['Z', B], ['π', HAD], ['α', NUC], ['s', Q], ['νe', L], ['W', B], ['K', HAD], ['G', K],
  ['t', Q], ['νμ', L], ['Λ', HAD], ['kB', K], ['b', Q], ['ντ', L], ['D', NUC], ['Ω', HAD], ['ε0', K], ['ū', Q],
  ['e⁺', L], ['Σ', HAD], ['β', NUC], ['Ξ', HAD], ['ρ', HAD], ['J/ψ', HAD], ['Υ', HAD], ['η', HAD], ['φ', HAD],
  ['μ0', K], ['¹²C', NUC], ['⁴He', NUC],
];

const fade = (col: number, row: number) => {
  const d = Math.hypot((col - (COLS - 1) / 2) / (COLS / 2), (row - (ROWS - 1) / 2) / (ROWS / 1.6));
  return Math.min(1, Math.max(0, (1 - d) / 0.5));
};

function Mosaic() {
  return (
    <div
      aria-hidden="true"
      className="absolute left-1/2 top-1/2 -z-10 grid -translate-x-1/2 -translate-y-1/2 gap-1.5 select-none"
      style={{ gridTemplateColumns: `repeat(${COLS}, 44px)` }}
    >
      {Array.from({ length: COLS * ROWS }, (_, i) => {
        const [, color] = ELEMENTS[(i * 7 + Math.floor(i / COLS) * 3) % ELEMENTS.length];
        const o = fade(i % COLS, Math.floor(i / COLS));
        return (
          <span
            key={i}
            className="block size-11 rounded-[11px]"
            style={{ backgroundColor: color, opacity: o * 0.92 }}
          />
        );
      })}
    </div>
  );
}

const SEARCH_DEBOUNCE_MS = 150;

interface HeroProps {
  lang: Lang;
  meta: CatalogMeta;
  platforms: PlatformMeta[];
  version: string;
  activeTab: ViewTab;
  onChangeTab: (tab: ViewTab) => void;
  query: string;
  onQueryChange: (q: string) => void;
  resetVersion?: number;
  searchController: InputController;
  searchAnchorRef: React.RefObject<HTMLDivElement | null>;
  onSelectNiche: () => void;
  onSelectBeyondGithub: () => void;
}

export function Hero({
  lang,
  meta,
  platforms,
  version,
  activeTab,
  onChangeTab,
  query,
  onQueryChange,
  resetVersion,
  searchController,
  searchAnchorRef,
  onSelectNiche,
  onSelectBeyondGithub,
}: HeroProps) {
  const [draftQuery, setDraftQuery] = useState(query);
  const debounceRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const lastCommittedRef = useRef(query);
  const onQueryChangeRef = useRef(onQueryChange);
  onQueryChangeRef.current = onQueryChange;
  const prevResetVersionRef = useRef(resetVersion);

  const cancelPendingCommit = () => {
    if (debounceRef.current !== null) {
      clearTimeout(debounceRef.current);
      debounceRef.current = null;
    }
  };

  useEffect(() => {
    if (query === lastCommittedRef.current) return;
    cancelPendingCommit();
    lastCommittedRef.current = query;
    setDraftQuery(query);
  }, [query]);

  useEffect(() => {
    if (resetVersion === prevResetVersionRef.current) return;
    prevResetVersionRef.current = resetVersion;
    cancelPendingCommit();
    lastCommittedRef.current = '';
    setDraftQuery('');
  }, [resetVersion]);

  useEffect(() => cancelPendingCommit, []);

  const commitQueryNow = (next: string) => {
    cancelPendingCommit();
    lastCommittedRef.current = next;
    onQueryChangeRef.current(next);
  };

  const handleSearchChange = (next: string) => {
    if (activeTab !== 'catalog') onChangeTab('catalog');
    setDraftQuery(next);
    cancelPendingCommit();
    if (next === '') {
      if (query !== '' || lastCommittedRef.current !== '') {
        lastCommittedRef.current = '';
        onQueryChangeRef.current('');
      }
      return;
    }
    debounceRef.current = setTimeout(() => {
      debounceRef.current = null;
      lastCommittedRef.current = next;
      onQueryChangeRef.current(next);
    }, SEARCH_DEBOUNCE_MS);
  };
  const activePlatforms = platforms.filter((p) => p.count > 0).length || platforms.length;
  const subCount = meta.domains.reduce((acc, d) => acc + d.subcategories.length, 0);
  const syncDate = meta.generated_at ? meta.generated_at.slice(0, 10) : '—';
  const intro = t(lang, 'siteIntro', {
    total: meta.total_repos,
    platforms: activePlatforms,
    domains: meta.domains.length,
    subs: subCount,
  });

  const figures: { fig: string; value: string; label: string; onClick?: () => void }[] = [
    { fig: 'Fig 0.1', value: meta.total_repos.toLocaleString(), label: t(lang, 'kpiTools') },
    { fig: 'Fig 0.2', value: String(activePlatforms), label: t(lang, 'kpiPlatforms'), onClick: onSelectBeyondGithub },
    { fig: 'Fig 0.3', value: `${meta.domains.length} · ${subCount}`, label: t(lang, 'kpiDomains') },
    { fig: 'Fig 0.4', value: meta.niche_gems_count.toLocaleString(), label: t(lang, 'kpiGems'), onClick: onSelectNiche },
    { fig: 'Fig 0.5', value: syncDate, label: t(lang, 'kpiSync') },
  ];

  const isApplePlatform =
    typeof navigator !== 'undefined' && /Mac|iPhone|iPad|iPod/i.test(navigator.platform || navigator.userAgent);
  const searchShortcutHint = isApplePlatform ? '⌘K' : 'Ctrl+K';

  return (
    <section aria-label={t(lang, 'statsSummary')} className="relative">
      <Column className="pt-10 sm:pt-14 pb-10 text-center">
        <p className="eyebrow enter">
          {t(lang, 'heroEyebrow')} · v{version}
        </p>
        <h1 className="enter font-display mt-4 text-[2.4rem] leading-[1.05] sm:text-6xl lg:text-[4.25rem]" style={{ color: 'var(--text-primary)' }}>
          {t(lang, 'heroTitle')}
        </h1>
        <p className="enter mx-auto mt-5 max-w-2xl text-[15px] leading-relaxed" style={{ color: 'var(--text-muted)' }}>
          {intro}
        </p>

        {/* Glass over the mosaic: the search field bends the element tiles behind it */}
        <div
          data-glass-backdrop="hero-mosaic"
          className="relative isolate mx-auto mt-10 flex h-[15.5rem] max-w-3xl items-center justify-center overflow-hidden sm:overflow-visible"
        >
          <Mosaic />
          <div ref={searchAnchorRef} className="w-full max-w-xl px-1 scroll-mt-[calc(var(--header-offset)+2rem)]">
            <GlassInput
              size="lg"
              backdrop='[data-glass-backdrop="hero-mosaic"]'
              slack={{ x: 32, y: 32, fixedWidth: true }}
              type="text"
              inputMode="search"
              enterKeyHint="search"
              controller={searchController}
              value={draftQuery}
              onValueChange={handleSearchChange}
              onKeyDown={(e: React.KeyboardEvent<HTMLInputElement>) => {
                if (e.key === 'Enter' && debounceRef.current !== null) {
                  commitQueryNow(draftQuery);
                } else if (e.key === 'Escape' && !draftQuery) {
                  (e.currentTarget as HTMLInputElement).blur();
                }
              }}
              aria-label={t(lang, 'heroSearchLabel')}
              placeholder={t(lang, 'searchPlaceholder')}
              clearLabel={t(lang, 'clearSearch')}
              start={<Search aria-hidden="true" />}
              end={
                draftQuery ? undefined : (
                  <kbd
                    aria-hidden="true"
                    className="hidden sm:inline-flex h-6 min-w-6 items-center justify-center whitespace-nowrap rounded-md border px-1.5 font-mono-num text-[11px]"
                    style={{ borderColor: 'currentColor' }}
                  >
                    {searchShortcutHint}
                  </kbd>
                )
              }
              autoComplete="off"
              spellCheck={false}
              className="w-full"
            />
          </div>
        </div>

        {/* The view switch: a glass lens that travels between the four views */}
        <div data-glass-backdrop="hero-tabs" className="mt-7 flex justify-center">
          <GlassTabs<ViewTab>
            aria-label={t(lang, 'viewSwitchLabel')}
            size="lg"
            backdrop='[data-glass-backdrop="hero-tabs"]'
            value={activeTab}
            onValueChange={onChangeTab}
            options={[
              { value: 'catalog', label: t(lang, 'tabCatalog') },
              { value: 'guides', label: t(lang, 'tabGuides') },
              { value: 'weekly', label: t(lang, 'tabWeekly') },
              { value: 'insights', label: t(lang, 'tabInsights') },
            ]}
          />
        </div>

        {/* Figures */}
        <div className="mx-auto mt-10 grid max-w-5xl grid-cols-2 gap-x-4 gap-y-8 sm:grid-cols-3 lg:grid-cols-5">
          {figures.map((f) => {
            const body = (
              <>
                <span className="eyebrow block">{f.fig}</span>
                <span className="block mt-2 font-display text-[1.75rem] leading-none sm:text-[2rem]" style={{ color: 'var(--text-primary)' }}>
                  {f.value}
                </span>
                <span className="block mt-2 text-[13px] font-medium" style={{ color: 'var(--text-secondary)' }}>
                  {f.label}
                </span>
              </>
            );
            return f.onClick ? (
              <button key={f.fig} type="button" onClick={f.onClick} className="press group cursor-pointer rounded-2xl px-2 py-1 hover:bg-[var(--accent-primary-soft)]">
                {body}
              </button>
            ) : (
              <div key={f.fig} className="px-2 py-1">
                {body}
              </div>
            );
          })}
        </div>
      </Column>
    </section>
  );
}
