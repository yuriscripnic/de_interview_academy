import { Link, useParams } from "react-router-dom";

import { EmptyState } from "../../components/EmptyState";
import { TrackCard } from "../components/TrackCard";
import { useTrack, useTracks } from "../hooks/queries";

function TrackList() {
  const tracks = useTracks();
  if (tracks.isLoading) {
    return <p className="text-muted">Loading tracks…</p>;
  }
  if (tracks.isError || !tracks.data) {
    return (
      <EmptyState
        title="Tracks unavailable"
        body="The catalog could not be loaded. Try again shortly."
      />
    );
  }
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold">Tracks</h1>
        <p className="mt-2 text-sm text-muted">
          Python, SQL, PySpark, and cross-cutting data platform concepts.
        </p>
      </div>
      <section className="grid gap-4 md:grid-cols-2">
        {tracks.data.map((track) => (
          <TrackCard key={track.slug} track={track} />
        ))}
      </section>
    </div>
  );
}

function TrackDetailView({ track }: { track: string }) {
  const detail = useTrack(track);
  if (detail.isLoading) {
    return <p className="text-muted">Loading track…</p>;
  }
  if (detail.isError || !detail.data) {
    return (
      <EmptyState
        title="Track unavailable"
        body="This track could not be loaded. Return to the tracks page."
      />
    );
  }
  const data = detail.data;
  return (
    <div className="space-y-6">
      <div className="space-y-2">
        <Link to="/de/tracks" className="text-sm text-muted hover:text-gold">
          ← All tracks
        </Link>
        <h1 className="text-2xl font-semibold">{data.title}</h1>
        <p className="text-sm text-muted">{data.description}</p>
      </div>
      {data.topics.map((topic) => {
        const questions = data.questions.filter(
          (question) => question.topic === topic.slug,
        );
        if (questions.length === 0) {
          return null;
        }
        return (
          <section key={topic.slug} className="space-y-3">
            <div>
              <h2 className="text-lg font-semibold">{topic.title}</h2>
              <p className="text-sm text-muted">{topic.description}</p>
            </div>
            <ul className="divide-y divide-white/5 rounded-xl border border-white/10">
              {questions.map((question) => (
                <li
                  key={question.slug}
                  className="flex flex-wrap items-center justify-between gap-2 px-4 py-3"
                >
                  <Link
                    to={
                      question.type === "conceptual"
                        ? `/de/study/${question.slug}`
                        : `/de/questions/${question.slug}`
                    }
                    className="font-medium hover:text-gold"
                  >
                    {question.title}
                  </Link>
                  <span className="text-xs text-muted">
                    {question.difficulty} ·{" "}
                    {question.engine ?? question.type} ·{" "}
                    {question.mastery_state.replaceAll("_", " ")} ·{" "}
                    {question.estimated_minutes} min
                  </span>
                </li>
              ))}
            </ul>
          </section>
        );
      })}
    </div>
  );
}

export function Tracks() {
  const { track } = useParams();
  if (track) {
    return <TrackDetailView track={track} />;
  }
  return <TrackList />;
}
