import { useEffect, useRef } from "react";

interface PeriodicSaveOptions {
  value: string;
  ready: boolean;
  resetKey: string;
  onSave: (value: string) => Promise<unknown>;
  intervalMs?: number;
}

/**
 * Saves `value` every `intervalMs` while it differs from the last saved
 * snapshot. Saving never blocks editing; in-flight saves are skipped.
 */
export function usePeriodicSave({
  value,
  ready,
  resetKey,
  onSave,
  intervalMs = 5000,
}: PeriodicSaveOptions) {
  const valueRef = useRef(value);
  const onSaveRef = useRef(onSave);
  const lastSavedRef = useRef<string | null>(null);
  const savingRef = useRef(false);

  useEffect(() => {
    valueRef.current = value;
  }, [value]);

  useEffect(() => {
    onSaveRef.current = onSave;
  });

  useEffect(() => {
    savingRef.current = false;
    lastSavedRef.current = null;
    if (!ready) return;
    lastSavedRef.current = valueRef.current;
    const timer = window.setInterval(() => {
      if (savingRef.current) return;
      const current = valueRef.current;
      if (current === lastSavedRef.current) return;
      savingRef.current = true;
      Promise.resolve(onSaveRef.current(current))
        .then(() => {
          lastSavedRef.current = current;
        })
        .catch(() => {
          // Keep the previous snapshot so the next tick retries.
        })
        .finally(() => {
          savingRef.current = false;
        });
    }, intervalMs);
    return () => window.clearInterval(timer);
  }, [ready, resetKey, intervalMs]);
}
