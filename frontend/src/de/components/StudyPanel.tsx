import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

import type { QuestionDetail } from "../../api/types";

interface StudyPanelProps {
  question: QuestionDetail;
  answer: string | null;
  rating: "got-it" | "needs-review" | null;
  revealing: boolean;
  ratingPending: boolean;
  onReveal: () => void;
  onRate: (rating: "got-it" | "needs-review") => void;
}

export function StudyPanel({
  question,
  answer,
  rating,
  revealing,
  ratingPending,
  onReveal,
  onRate,
}: StudyPanelProps) {
  const hasReview = answer !== null || question.concept_review !== null;
  return (
    <article className="space-y-4 rounded-xl border border-white/10 bg-panel p-5">
      <div className="flex items-center justify-between gap-2 text-xs text-muted">
        <div className="flex items-center gap-2">
          <span className="rounded-full border border-white/10 px-2 py-0.5">
            {question.difficulty}
          </span>
          <span className="rounded-full border border-white/10 px-2 py-0.5">
            conceptual
          </span>
        </div>
        <span>{question.estimated_minutes} min</span>
      </div>
      <h1 className="text-2xl font-semibold">{question.title}</h1>
      <div className="space-y-3 text-sm leading-relaxed text-parchment">
        <ReactMarkdown remarkPlugins={[remarkGfm]}>
          {question.statement}
        </ReactMarkdown>
      </div>
      {question.tags.length > 0 ? (
        <div className="flex flex-wrap gap-1.5">
          {question.tags.map((tag) => (
            <span
              key={tag}
              className="rounded-full border border-white/10 px-2 py-0.5 text-xs text-muted"
            >
              {tag}
            </span>
          ))}
        </div>
      ) : null}
      {answer === null ? (
        <button
          type="button"
          onClick={onReveal}
          disabled={revealing}
          className="touch-target-y rounded-lg bg-gold px-4 py-2 text-sm font-semibold text-ink disabled:opacity-40"
        >
          Reveal model answer
        </button>
      ) : (
        <section
          data-testid="model-answer"
          className="space-y-2 rounded-lg border border-white/10 bg-ink/60 p-4"
        >
          <h2 className="text-sm font-semibold uppercase tracking-wide text-muted">
            Model answer
          </h2>
          <div className="space-y-2 text-sm leading-relaxed text-parchment">
            <ReactMarkdown remarkPlugins={[remarkGfm]}>
              {answer}
            </ReactMarkdown>
          </div>
        </section>
      )}
      {hasReview ? (
        <section className="space-y-2">
          <p className="text-sm font-medium">How did you do?</p>
          <div className="flex flex-wrap gap-2">
            <button
              type="button"
              aria-pressed={rating === "got-it"}
              disabled={ratingPending}
              onClick={() => onRate("got-it")}
              className={`touch-target-y rounded-lg border px-3 py-2 text-sm ${
                rating === "got-it"
                  ? "border-emerald bg-emerald/10 text-emerald"
                  : "border-white/15 hover:border-emerald"
              }`}
            >
              Got it
            </button>
            <button
              type="button"
              aria-pressed={rating === "needs-review"}
              disabled={ratingPending}
              onClick={() => onRate("needs-review")}
              className={`touch-target-y rounded-lg border px-3 py-2 text-sm ${
                rating === "needs-review"
                  ? "border-rose bg-rose/10 text-rose"
                  : "border-white/15 hover:border-rose"
              }`}
            >
              Needs review
            </button>
          </div>
          {rating ? (
            <p data-testid="persisted-rating" className="text-sm text-muted">
              Rating: {rating === "got-it" ? "Got it" : "Needs review"}
            </p>
          ) : null}
        </section>
      ) : null}
    </article>
  );
}
