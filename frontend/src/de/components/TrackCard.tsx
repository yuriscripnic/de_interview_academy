import { Link } from "react-router-dom";

import type { TrackSummary } from "../../api/types";

export function TrackCard({ track }: { track: TrackSummary }) {
  const percent = track.total_questions
    ? Math.round((100 * track.mastered) / track.total_questions)
    : 0;
  return (
    <Link
      to={`/de/tracks/${track.slug}`}
      data-testid={`track-card-${track.slug}`}
      className="block rounded-xl border border-white/10 bg-panel p-5 transition hover:border-gold"
    >
      <div className="flex items-baseline justify-between gap-3">
        <h2 className="text-lg font-semibold text-parchment">{track.title}</h2>
        <span className="text-sm text-muted">
          {track.mastered}/{track.total_questions} mastered
        </span>
      </div>
      <p className="mt-2 line-clamp-2 text-sm text-muted">
        {track.description}
      </p>
      <div className="mt-4 h-2 overflow-hidden rounded-full bg-white/10">
        <div
          className="h-full rounded-full bg-emerald"
          style={{ width: `${percent}%` }}
        />
      </div>
      <p className="mt-3 text-xs text-muted">
        {track.solved_with_hints} with hints · {track.in_progress} in progress ·{" "}
        {track.topics.length} topics
      </p>
    </Link>
  );
}
