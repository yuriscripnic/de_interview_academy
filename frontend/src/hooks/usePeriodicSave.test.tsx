import { act, renderHook } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";

import { usePeriodicSave } from "./usePeriodicSave";

afterEach(() => {
  vi.useRealTimers();
});

test("saves changed code every interval and skips unchanged code", async () => {
  vi.useFakeTimers();
  const onSave = vi.fn().mockResolvedValue(undefined);
  const { rerender } = renderHook(
    ({ value }: { value: string }) =>
      usePeriodicSave({
        value,
        ready: true,
        resetKey: "problem",
        onSave,
        intervalMs: 1000,
      }),
    { initialProps: { value: "initial" } },
  );

  await act(async () => {
    await vi.advanceTimersByTimeAsync(1000);
  });
  expect(onSave).not.toHaveBeenCalled();

  rerender({ value: "changed" });
  await act(async () => {
    await vi.advanceTimersByTimeAsync(1000);
  });
  expect(onSave).toHaveBeenCalledWith("changed");

  onSave.mockClear();
  await act(async () => {
    await vi.advanceTimersByTimeAsync(1000);
  });
  expect(onSave).not.toHaveBeenCalled();
});

test("retries after a failed save on the next interval", async () => {
  vi.useFakeTimers();
  const onSave = vi
    .fn()
    .mockRejectedValueOnce(new Error("offline"))
    .mockResolvedValue(undefined);
  const { rerender } = renderHook(
    ({ value }: { value: string }) =>
      usePeriodicSave({
        value,
        ready: true,
        resetKey: "problem",
        onSave,
        intervalMs: 1000,
      }),
    { initialProps: { value: "initial" } },
  );
  rerender({ value: "changed" });
  await act(async () => {
    await vi.advanceTimersByTimeAsync(1000);
  });
  expect(onSave).toHaveBeenCalledTimes(1);
  await act(async () => {
    await vi.advanceTimersByTimeAsync(1000);
  });
  expect(onSave).toHaveBeenCalledTimes(2);
  expect(onSave).toHaveBeenLastCalledWith("changed");
});
