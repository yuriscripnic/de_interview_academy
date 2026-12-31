import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";

import { EmptyState } from "../../components/EmptyState";
import { StudyPanel } from "../components/StudyPanel";
import { TutorPanel } from "../components/TutorPanel";
import {
  useMeta,
  useQuestion,
  useRateConcept,
  useRevealConcept,
} from "../hooks/queries";

export function Study() {
  const { slug: routeSlug } = useParams();
  const slug = routeSlug ?? "";
  const question = useQuestion(slug);
  const meta = useMeta();
  const reveal = useRevealConcept(slug);
  const rate = useRateConcept(slug);
  const [answer, setAnswer] = useState<string | null>(null);
  const [rating, setRating] = useState<"got-it" | "needs-review" | null>(null);

  useEffect(() => {
    setAnswer(null);
    setRating(null);
  }, [slug]);

  useEffect(() => {
    const persisted = question.data?.concept_review?.rating;
    if (persisted) {
      setRating(persisted);
    }
  }, [question.data?.concept_review?.rating]);

  if (question.isLoading) {
    return <p className="text-muted">Loading study question…</p>;
  }
  if (question.isError || !question.data) {
    return (
      <EmptyState
        title="Question unavailable"
        body="This question could not be loaded."
      />
    );
  }
  const data = question.data;
  if (data.type !== "conceptual") {
    return (
      <EmptyState
        title="Not a conceptual question"
        body="Open this question in the coding workspace instead."
      />
    );
  }

  const handleReveal = async () => {
    const result = await reveal.mutateAsync();
    setAnswer(result.answer);
    if (result.review.rating) {
      setRating(result.review.rating);
    }
  };

  const handleRate = async (next: "got-it" | "needs-review") => {
    const result = await rate.mutateAsync(next);
    setRating(result.rating);
  };

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h1 className="text-xl font-semibold">{data.title}</h1>
        <Link to={`/de/tracks/${data.track}`} className="text-sm text-muted hover:text-gold">
          {data.track}
        </Link>
      </div>
      <div className="grid gap-4 lg:grid-cols-[minmax(0,1fr)_minmax(0,22rem)]">
        <StudyPanel
          question={data}
          answer={answer}
          rating={rating}
          revealing={reveal.isPending}
          ratingPending={rate.isPending}
          onReveal={() => void handleReveal()}
          onRate={(next) => void handleRate(next)}
        />
        <div>
          <TutorPanel
            questionSlug={slug}
            code=""
            enabled={meta.data?.tutor_enabled ?? false}
          />
        </div>
      </div>
    </div>
  );
}
