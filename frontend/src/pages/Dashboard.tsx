import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";

import * as api from "../api/client";
import type { Dashboard as DeDashboard, DashboardData as DsaDashboard } from "../api/types";
import { EmptyState } from "../components/EmptyState";
import { LevelBadge } from "../components/LevelBadge";
import { StreakPill } from "../components/StreakPill";
import { XPBar } from "../components/XPBar";
import { PatternCard } from "../dsa/components/PatternCard";
import { TrackCard } from "../de/components/TrackCard";

interface CombinedAttempt {
  key: string;
  domain: "dsa" | "de";
  title: string;
  to: string;
  status: string;
  passed: number;
  total: number;
  created_at: string;
}

export function Dashboard() {
  const dsa = useQuery({
    queryKey: ["dashboard", "dsa"],
    queryFn: () => api.apiGet<DsaDashboard>("/api/dsa/dashboard"),
  });
  const de = useQuery({
    queryKey: ["dashboard", "de"],
    queryFn: () => api.apiGet<DeDashboard>("/api/de/dashboard"),
  });

  if (dsa.isLoading || de.isLoading) {
    return <p className="text-muted">Loading dashboard…</p>;
  }
  if (!dsa.data && !de.data) {
    return (
      <EmptyState
        title="Dashboard unavailable"
        body="The dashboard could not be loaded. Try again shortly."
      />
    );
  }

  const recent: CombinedAttempt[] = [];
  if (dsa.data) {
    for (const attempt of dsa.data.recent_attempts) {
      recent.push({
        key: `dsa-${attempt.id}`,
        domain: "dsa",
        title: attempt.problem_title,
        to: `/dsa/problems/${attempt.problem_slug}`,
        status: attempt.status,
        passed: attempt.passed,
        total: attempt.total,
        created_at: attempt.created_at,
      });
    }
  }
  if (de.data) {
    for (const attempt of de.data.recent_activity) {
      recent.push({
        key: `de-${attempt.id}`,
        domain: "de",
        title: attempt.question_title,
        to: `/de/questions/${attempt.question_slug}`,
        status: attempt.status,
        passed: attempt.passed,
        total: attempt.total,
        created_at: attempt.created_at,
      });
    }
  }
  recent.sort(
    (a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime(),
  );

  return (
    <div className="space-y-8">
      <h1 className="text-2xl font-semibold">Dashboard</h1>

      {dsa.data ? (
        <section data-testid="dsa-section" className="space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div className="flex items-center gap-3">
              <LevelBadge level={dsa.data.profile.level} />
              <h2 className="text-xl font-semibold">DSA Academy</h2>
            </div>
            <StreakPill
              current={dsa.data.profile.current_streak}
              longest={dsa.data.profile.longest_streak}
            />
          </div>
          <XPBar
            level={dsa.data.profile.level}
            xpIntoLevel={dsa.data.profile.xp_into_level}
            xpForNext={dsa.data.profile.xp_for_next}
          />
          <div className="flex flex-wrap gap-4 text-sm text-muted">
            <span>{dsa.data.profile.solved_count} solved</span>
            <span>{dsa.data.profile.mastered_count} mastered</span>
            {dsa.data.continue_problem ? (
              <Link to={`/dsa/problems/${dsa.data.continue_problem}`} className="text-gold hover:underline">
                Continue {dsa.data.continue_problem}
              </Link>
            ) : null}
            <Link to="/dsa/patterns" className="hover:text-gold">
              Open DSA Patterns →
            </Link>
          </div>
          <div className="grid gap-4 md:grid-cols-2">
            {dsa.data.patterns.map((pattern) => (
              <PatternCard key={pattern.slug} pattern={pattern} />
            ))}
          </div>
        </section>
      ) : null}

      {de.data ? (
        <section data-testid="de-section" className="space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div className="flex items-center gap-3">
              <LevelBadge level={de.data.profile.level} />
              <h2 className="text-xl font-semibold">DE Academy</h2>
            </div>
            <StreakPill
              current={de.data.profile.current_streak}
              longest={de.data.profile.longest_streak}
            />
          </div>
          <XPBar
            level={de.data.profile.level}
            xpIntoLevel={de.data.profile.xp_into_level}
            xpForNext={de.data.profile.xp_for_next}
          />
          <div className="flex flex-wrap gap-4 text-sm text-muted">
            <span>{de.data.profile.solved_count} solved</span>
            <span>{de.data.profile.mastered_count} mastered</span>
            <span data-testid="concept-reviews">
              {de.data.concept_reviews.total} reviewed · {de.data.concept_reviews.got_it} got it ·{" "}
              {de.data.concept_reviews.needs_review} needs review
            </span>
            {de.data.continue_question ? (
              <Link
                to={
                  de.data.continue_question.type === "conceptual"
                    ? `/de/study/${de.data.continue_question.slug}`
                    : `/de/questions/${de.data.continue_question.slug}`
                }
                className="text-gold hover:underline"
              >
                Continue {de.data.continue_question.title}
              </Link>
            ) : null}
            <Link to="/de/tracks" className="hover:text-gold">
              Open DE Tracks →
            </Link>
          </div>
          <div className="grid gap-4 md:grid-cols-2">
            {de.data.tracks.map((track) => (
              <TrackCard key={track.slug} track={track} />
            ))}
          </div>
        </section>
      ) : null}

      <section
        data-testid="combined-recent-activity"
        className="rounded-xl border border-white/10 bg-panel p-5"
      >
        <h2 className="text-sm font-semibold uppercase tracking-wide text-muted">
          Recent activity
        </h2>
        {recent.length === 0 ? (
          <p className="mt-2 text-sm text-muted">No attempts yet.</p>
        ) : (
          <ul className="mt-3 space-y-2 text-sm">
            {recent.slice(0, 10).map((attempt) => (
              <li key={attempt.key} className="flex items-center justify-between gap-3">
                <span className="flex items-center gap-2">
                  <span className="rounded-full border border-white/10 px-2 py-0.5 text-[10px] uppercase text-muted">
                    {attempt.domain}
                  </span>
                  <Link to={attempt.to} className="hover:text-gold">
                    {attempt.title}
                  </Link>
                </span>
                <span className="text-muted">
                  {attempt.status} · {attempt.passed}/{attempt.total}
                </span>
              </li>
            ))}
          </ul>
        )}
      </section>
    </div>
  );
}
