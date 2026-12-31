import { useState } from "react";

import type { InterviewStartRequest } from "../hooks/queries";

const TRACKS = ["any", "python", "sql", "pyspark"] as const;
const DIFFICULTIES = ["any", "beginner", "intermediate", "advanced"] as const;

interface InterviewSetupProps {
  starting: boolean;
  onStart: (request: InterviewStartRequest) => void;
}

export function InterviewSetup({ starting, onStart }: InterviewSetupProps) {
  const [track, setTrack] = useState<string>("any");
  const [difficulty, setDifficulty] = useState<string>("any");
  const [minutes, setMinutes] = useState<number>(45);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold">Interview practice</h1>
        <p className="mt-2 text-sm text-muted">
          A random coding question from your chosen track, hints hidden. Talk
          through your approach, code, and submit. Finish for a written report.
        </p>
      </div>
      <form
        className="space-y-4 rounded-xl border border-white/10 bg-panel p-5"
        onSubmit={(event) => {
          event.preventDefault();
          onStart({
            track,
            difficulty,
            time_limit_s: Math.max(1, Math.round(minutes)) * 60,
          });
        }}
      >
        <div className="grid gap-4 md:grid-cols-3">
          <label className="block text-sm">
            <span className="mb-1 block text-xs uppercase tracking-wide text-muted">
              Track
            </span>
            <select
              aria-label="Track"
              value={track}
              onChange={(event) => setTrack(event.target.value)}
              className="w-full rounded-lg border border-white/10 bg-ink px-3 py-2"
            >
              {TRACKS.map((item) => (
                <option key={item} value={item}>
                  {item}
                </option>
              ))}
            </select>
          </label>
          <label className="block text-sm">
            <span className="mb-1 block text-xs uppercase tracking-wide text-muted">
              Difficulty
            </span>
            <select
              aria-label="Difficulty"
              value={difficulty}
              onChange={(event) => setDifficulty(event.target.value)}
              className="w-full rounded-lg border border-white/10 bg-ink px-3 py-2"
            >
              {DIFFICULTIES.map((item) => (
                <option key={item} value={item}>
                  {item}
                </option>
              ))}
            </select>
          </label>
          <label className="block text-sm">
            <span className="mb-1 block text-xs uppercase tracking-wide text-muted">
              Time limit (minutes)
            </span>
            <input
              type="number"
              aria-label="Time limit (minutes)"
              min={1}
              max={180}
              value={minutes}
              onChange={(event) => setMinutes(Number(event.target.value))}
              className="w-full rounded-lg border border-white/10 bg-ink px-3 py-2"
            />
          </label>
        </div>
        <button
          type="submit"
          disabled={starting}
          className="touch-target-y rounded-lg bg-gold px-4 py-2 text-sm font-semibold text-ink disabled:opacity-40"
        >
          {starting ? "Starting…" : "Start interview"}
        </button>
      </form>
    </div>
  );
}
