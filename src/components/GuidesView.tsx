import { useEffect, useMemo, useRef, useState } from 'react';
import { ArrowLeft, ArrowUpRight, Check, Link2 } from 'lucide-react';
import type { LoadedCatalog } from '../data/loadCatalog';
import { safeHttpUrl } from '../data/safeUrl';
import { useGuides } from '../hooks/useGuides';
import { useResolvedRepos } from '../hooks/useResolvedRepos';
import { t } from '../i18n/translations';
import type { Guide, Lang, RepoRecord } from '../types/catalog';
import { DomainIcon } from './DomainIcon';
import { MetricCounter } from './MetricValue';
import { RepoName } from './RepoRow';

interface GuidesViewProps {
  catalog: LoadedCatalog;
  lang: Lang;
  isHydratingFull?: boolean;
  activeGuideId: string;
  onSelectGuide: (id: string) => void;
  onInspect: (repo: RepoRecord) => void;
  onFilterDomain: (domainId: string) => void;
}

const pick = (lang: Lang, zh: string, en: string) => (lang === 'zh' ? zh : en);

function GuideDetail({
  guide,
  catalog,
  lang,
  isHydratingFull = false,
  onBack,
  onInspect,
  onFilterDomain,
}: {
  guide: Guide;
  catalog: LoadedCatalog;
  lang: Lang;
  isHydratingFull?: boolean;
  onBack: () => void;
  onInspect: (repo: RepoRecord) => void;
  onFilterDomain: (domainId: string) => void;
}) {
  const headingRef = useRef<HTMLHeadingElement>(null);
  const [copied, setCopied] = useState(false);
  const domain = catalog.meta.domains.find((d) => d.id === guide.domain);
  const stepTools = useMemo(() => guide.steps.map((s) => s.tool), [guide.steps]);
  const { map: resolvedRepos } = useResolvedRepos(catalog, stepTools);

  const firstGuide = useRef(guide.id);
  useEffect(() => {
    setCopied(false);
    if (guide.id === firstGuide.current) return;
    firstGuide.current = '';
    headingRef.current?.focus({ preventScroll: true }); // the button that was pressed may be gone on a phone
  }, [guide.id]);

  const copyLink = async () => {
    try {
      await navigator.clipboard.writeText(window.location.href);
      setCopied(true);
      setTimeout(() => setCopied(false), 1500);
    } catch {
      // clipboard blocked: the address bar holds the same link
    }
  };

  const pill =
    'press inline-flex items-center gap-1.5 min-h-9 px-3.5 py-1.5 rounded-full border text-left text-[13px] font-medium cursor-pointer hover:bg-[var(--accent-primary-soft)]';

  return (
    <article aria-labelledby="guide-title" className="min-w-0">
      <button
        type="button"
        onClick={onBack}
        className="press lg:hidden mb-4 inline-flex items-center gap-1.5 min-h-9 text-[13px] font-medium cursor-pointer"
        style={{ color: 'var(--text-secondary)' }}
      >
        <ArrowLeft className="w-4 h-4" aria-hidden="true" />
        {t(lang, 'guidesBack')}
      </button>

      <h3 id="guide-title" ref={headingRef} tabIndex={-1} className="font-display outline-none text-[1.7rem] sm:text-[2.1rem] leading-tight">
        {pick(lang, guide.title_zh, guide.title_en)}
      </h3>
      <p className="mt-2 max-w-2xl text-[15px] leading-relaxed" style={{ color: 'var(--text-secondary)' }}>
        {pick(lang, guide.goal_zh, guide.goal_en)}
      </p>

      <div className="mt-4 flex flex-wrap gap-2">
        <button type="button" onClick={copyLink} className={pill} style={{ borderColor: 'var(--border-control)' }}>
          {copied ? <Check className="w-3.5 h-3.5" aria-hidden="true" /> : <Link2 className="w-3.5 h-3.5" aria-hidden="true" />}
          <span aria-live="polite">{copied ? t(lang, 'copied') : t(lang, 'copyLink')}</span>
        </button>
        {domain && (
          <button
            type="button"
            onClick={() => onFilterDomain(domain.id)}
            className={pill}
            style={{ borderColor: 'var(--border-control)' }}
          >
            <DomainIcon name={domain.icon} className="w-3.5 h-3.5 shrink-0" />
            <span>{t(lang, 'guidesAllInDomain', { domain: pick(lang, domain.name_zh, domain.name_en) })}</span>
          </button>
        )}
      </div>

      <ol className="mt-7">
        {guide.steps.map((step, i) => {
          const repo = resolvedRepos.get(step.tool.toLowerCase());
          const last = i === guide.steps.length - 1;
          return (
            <li key={step.tool} className="relative flex gap-4 pb-6">
              {!last && (
                <span
                  aria-hidden="true"
                  className="absolute left-[15px] top-9 bottom-0 w-px"
                  style={{ backgroundColor: 'var(--border-strong)' }}
                />
              )}
              <span
                aria-hidden="true"
                className="shrink-0 flex size-8 items-center justify-center rounded-full border font-mono-num text-[13px] font-semibold"
                style={{ borderColor: 'var(--border-strong)', backgroundColor: 'var(--bg-surface)' }}
              >
                {i + 1}
              </span>
              <div className="min-w-0 flex-1 pt-1">
                <p className="text-[15px] font-semibold leading-snug" style={{ color: 'var(--text-primary)' }}>
                  {pick(lang, step.use_zh, step.use_en)}
                </p>
                <div className="mt-1.5 flex flex-wrap items-center gap-x-2.5 gap-y-1 text-[13px]">
                  {repo ? (
                    <button
                      type="button"
                      onClick={() => onInspect(repo)}
                      className="min-h-6 text-left font-medium underline decoration-[var(--border-strong)] underline-offset-4 hover:decoration-current cursor-pointer break-all"
                    >
                      <RepoName fullName={repo.fullName} query="" />
                    </button>
                  ) : (
                    <span className="font-medium break-all">
                      <RepoName fullName={step.tool} query="" />
                    </span>
                  )}
                  <a
                    href={safeHttpUrl(repo?.url) || `https://github.com/${step.tool}`}
                    target="_blank"
                    rel="noopener noreferrer"
                    aria-label={t(lang, 'guidesOpenTool', { tool: step.tool })}
                    className="inline-flex size-6 items-center justify-center rounded-full hover:bg-[var(--accent-primary-soft)]"
                    style={{ color: 'var(--text-muted)' }}
                  >
                    <ArrowUpRight className="w-3.5 h-3.5" aria-hidden="true" />
                  </a>
                  <span className="font-mono-num text-[12px]" style={{ color: 'var(--text-muted)' }}>
                    {repo ? (
                      <>
                        <MetricCounter metric="stars" value={repo.stars} lang={lang} display="glyph" />
                        {repo.language && repo.language !== 'Other' && (
                          <>
                            <span aria-hidden="true"> · </span>
                            <span>{repo.language}</span>
                          </>
                        )}
                        {repo.license && (
                          <>
                            <span aria-hidden="true"> · </span>
                            <span>{repo.license}</span>
                          </>
                        )}
                      </>
                    ) : isHydratingFull ? (
                      ''
                    ) : (
                      t(lang, 'guidesPendingTool')
                    )}
                  </span>
                </div>
              </div>
            </li>
          );
        })}
      </ol>
    </article>
  );
}

export function GuidesView({ catalog, lang, isHydratingFull = false, activeGuideId, onSelectGuide, onInspect, onFilterDomain }: GuidesViewProps) {
  const { guides, failed, retry } = useGuides();
  const topRef = useRef<HTMLDivElement>(null);
  const [isDesktop, setIsDesktop] = useState(() =>
    typeof window !== 'undefined' && typeof window.matchMedia === 'function'
      ? window.matchMedia('(min-width: 1024px)').matches
      : false,
  );
  const chosen = guides.find((g) => g.id === activeGuideId);
  // Wide screens show a route beside the list from the start; phones open on the list
  const shown = chosen ?? guides[0];
  const groups = catalog.meta.domains
    .map((d) => ({ domain: d, items: guides.filter((g) => g.domain === d.id) }))
    .filter((g) => g.items.length > 0);

  useEffect(() => {
    if (typeof window === 'undefined' || typeof window.matchMedia !== 'function') return;
    const mq = window.matchMedia('(min-width: 1024px)');
    const update = (event?: MediaQueryListEvent) => {
      setIsDesktop(event ? event.matches : mq.matches);
    };
    update();
    if (typeof mq.addEventListener === 'function') {
      mq.addEventListener('change', update);
      return () => mq.removeEventListener('change', update);
    }
    mq.addListener(update);
    return () => mq.removeListener(update);
  }, []);

  // A shared link to one route opens on the route, not on the page header above it
  const linked = useRef(Boolean(activeGuideId));
  useEffect(() => {
    if (!linked.current || guides.length === 0) return;
    linked.current = false;
    topRef.current?.scrollIntoView({ block: 'start' });
  }, [guides.length]);

  const select = (id: string) => {
    onSelectGuide(id);
    topRef.current?.scrollIntoView({ block: 'start' });
  };

  return (
    <div ref={topRef} className="relative max-w-[1360px] mx-auto px-4 sm:px-8 py-10 scroll-mt-16">
      <div className={chosen ? 'hidden lg:block' : ''}>
        <h2 className="font-display text-3xl sm:text-[2.75rem] leading-tight">{t(lang, 'guidesTitle')}</h2>
        <p className="mt-2 max-w-2xl text-sm leading-relaxed" style={{ color: 'var(--text-secondary)' }}>
          {t(lang, 'guidesSubtitle', { n: guides.length || 35 })}
        </p>
      </div>

      {failed && (
        <div className="mt-8 text-sm" style={{ color: 'var(--text-secondary)' }}>
          <p role="alert">{t(lang, 'guidesLoadError')}</p>
          <button
            type="button"
            onClick={retry}
            className="press mt-3 h-9 px-4 rounded-full border font-medium cursor-pointer"
            style={{ borderColor: 'var(--border-default)' }}
          >
            {t(lang, 'retry')}
          </button>
        </div>
      )}

      {shown && (
        <div className="lg:mt-8 grid gap-10 lg:grid-cols-[320px_minmax(0,1fr)]">
          <nav aria-label={t(lang, 'guidesTitle')} className={`mt-7 lg:mt-0 ${chosen ? 'hidden lg:block' : ''}`}>
            {groups.map(({ domain, items }) => (
              <div key={domain.id} className="mb-5">
                <p className="flex items-center gap-1.5 text-[12px] font-medium" style={{ color: 'var(--text-muted)' }}>
                  <DomainIcon name={domain.icon} className="w-3.5 h-3.5 shrink-0" />
                  {pick(lang, domain.name_zh, domain.name_en)}
                </p>
                <ul className="mt-1.5">
                  {items.map((g) => {
                    const current = g.id === shown.id;
                    return (
                      <li key={g.id}>
                        <button
                          type="button"
                          onClick={() => select(g.id)}
                          aria-current={(chosen || isDesktop) && current ? 'true' : undefined}
                          className={`press w-full rounded-xl px-3 py-2.5 lg:py-2 -mx-3 text-left text-[15px] lg:text-[14px] font-medium leading-snug cursor-pointer hover:bg-[var(--accent-primary-soft)] ${
                            current ? 'lg:bg-[var(--accent-primary-soft)]' : ''
                          }`}
                          style={{ color: 'var(--text-primary)', width: 'calc(100% + 1.5rem)' }}
                        >
                          {pick(lang, g.title_zh, g.title_en)}
                        </button>
                      </li>
                    );
                  })}
                </ul>
              </div>
            ))}
          </nav>

          <div className={chosen ? '' : 'hidden lg:block'}>
            <GuideDetail
              guide={shown}
              catalog={catalog}
              lang={lang}
              isHydratingFull={isHydratingFull}
              onBack={() => select('')}
              onInspect={onInspect}
              onFilterDomain={onFilterDomain}
            />
          </div>
        </div>
      )}
    </div>
  );
}
