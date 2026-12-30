// @vitest-environment jsdom
import { act, Suspense } from 'react';
import { createRoot, type Root } from 'react-dom/client';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { lazyWithRetry } from '../components/lazyWithRetry';
import { PanelErrorBoundary } from '../components/PanelErrorBoundary';

async function flushMicrotasks() {
  for (let i = 0; i < 6; i += 1) {
    await Promise.resolve();
  }
}

describe('Lazy secondary views', () => {
  let container: HTMLDivElement;
  let root: Root;

  beforeEach(() => {
    (globalThis as unknown as { IS_REACT_ACT_ENVIRONMENT?: boolean }).IS_REACT_ACT_ENVIRONMENT = true;
    container = document.createElement('div');
    document.body.appendChild(container);
    root = createRoot(container);
  });

  afterEach(async () => {
    await act(async () => {
      root.unmount();
    });
    container.remove();
  });

  it('recovers from a transient chunk load failure when clicking Retry', async () => {
    const consoleError = vi.spyOn(console, 'error').mockImplementation(() => {});
    let shouldFail = true;
    let attempts = 0;
    const FlakyPanel = lazyWithRetry(() => {
      attempts += 1;
      if (shouldFail) {
        return Promise.reject(new Error('ChunkLoadError: simulated network failure'));
      }
      const Loaded = () => <div data-testid="recovered-panel">Loaded after retry</div>;
      return Promise.resolve(Loaded);
    });

    try {
      await act(async () => {
        root.render(
          <PanelErrorBoundary lang="en" resetKey="insights">
            <Suspense fallback={<div>Loading...</div>}>
              <FlakyPanel />
            </Suspense>
          </PanelErrorBoundary>,
        );
        await flushMicrotasks();
      });

      const attemptsBeforeRetry = attempts;
      expect(attemptsBeforeRetry).toBeGreaterThanOrEqual(1);
      const retryBtn = Array.from(container.querySelectorAll('button')).find(
        (btn) => btn.textContent?.trim() === 'Retry',
      );
      expect(retryBtn).toBeTruthy();

      shouldFail = false;
      await act(async () => {
        retryBtn!.click();
        await flushMicrotasks();
      });

      const recovered = container.querySelector('[data-testid="recovered-panel"]');
      expect(recovered?.textContent).toBe('Loaded after retry');
      expect(attempts).toBeGreaterThan(attemptsBeforeRetry);
    } finally {
      consoleError.mockRestore();
    }
  });
});
