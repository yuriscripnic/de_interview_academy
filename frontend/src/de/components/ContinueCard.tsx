import { Link } from "react-router-dom";

import type { ContinueQuestion } from "../../api/types";
import { EmptyState } from "../../components/EmptyState";

export function ContinueCard({
  question,
}: {
  question: ContinueQuestion | null;
}) {
  if (!question) {
    return (
      <EmptyState
        title="Nothing queued"
        body="Run or study a question to see your next step here."
      />
    );
  }
  const to =
    question.type === "conceptual"
      ? `/de/study/${question.slug}`
      : `/de/questions/${question.slug}`;
  return (
    <section className="rounded-xl border border-gold/30 bg-gold/5 p-5">
      <h2 className="text-sm font-semibold uppercase tracking-wide text-gold">
        Continue
      </h2>
      <Link
        to={to}
        className="mt-2 block text-lg font-semibold hover:underline"
      >
        {question.title}
      </Link>
      <p className="mt-1 text-sm text-muted">
        {question.track} · {question.type}
      </p>
    </section>
  );
}
