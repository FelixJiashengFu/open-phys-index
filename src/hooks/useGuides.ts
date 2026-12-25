import { useEffect, useState } from 'react';
import type { Guide } from '../types/catalog';

let cached: Guide[] | null = null;
let pending: Promise<Guide[]> | null = null;

function loadGuides(): Promise<Guide[]> {
  pending ??= import('../../data/guides.json')
    .then((m) => (cached = m.default as Guide[]))
    .catch((err) => {
      pending = null; // a dropped connection must not disable the view until reload
      throw err;
    });
  return pending;
}

/** Curated task routes, fetched in their own chunk the first time a view needs them. */
export function useGuides(enabled = true): { guides: Guide[]; failed: boolean; retry: () => void } {
  const [guides, setGuides] = useState<Guide[]>(cached ?? []);
  const [failed, setFailed] = useState(false);
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    if (!enabled || guides.length > 0) return;
    let live = true;
    setFailed(false);
    loadGuides().then(
      (g) => live && setGuides(g),
      () => live && setFailed(true)
    );
    return () => {
      live = false;
    };
  }, [enabled, guides.length, attempt]);

  return { guides, failed, retry: () => setAttempt((n) => n + 1) };
}
