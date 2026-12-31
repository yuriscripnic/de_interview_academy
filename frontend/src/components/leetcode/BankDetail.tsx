import { Link } from "react-router-dom";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

import { useLeetCodeQuestion } from "../../dsa/hooks/queries";
import { EmptyState } from "../EmptyState";

const ATTRIBUTION =
  "Fetched from LeetCode for personal study use; not original content.";

export function BankDetail({ slug }: { slug: string }) {
  const query = useLeetCodeQuestion(slug);
  if (query.isLoading) {
    return <p className="text-muted">Loading LeetCode question…</p>;
  }
  if (query.isError || !query.data) {
    return (
      <EmptyState
        title="Question unavailable"
        body="This LeetCode question could not be loaded."
      />
    );
  }
  const data = query.data;
  const outbound = `https://leetcode.com/problems/${data.slug}/`;
  return (
    <div className="space-y-4">
      <Link to="/leetcode" className="text-sm text-muted hover:text-gold">
        ← LeetCode Bank
      </Link>
      <div className="flex flex-wrap items-baseline gap-3">
        <span className="text-sm tabular-nums text-muted">
          {data.frontend_id ?? "—"}
        </span>
        <h1 className="text-2xl font-semibold">{data.title}</h1>
        <span className="rounded-full border border-white/10 px-2 py-0.5 text-xs text-muted">
          {data.difficulty}
        </span>
        {data.paid_only ? (
          <span className="rounded-full border border-gold/40 bg-gold/10 px-2 py-0.5 text-xs text-gold">
            Premium
          </span>
        ) : null}
      </div>
      <div className="flex flex-wrap gap-1.5">
        {data.tags.map((tag) => (
          <span
            key={tag.slug}
            className="rounded-full border border-white/10 px-2 py-0.5 text-xs text-muted"
          >
            {tag.name}
          </span>
        ))}
        {data.study_plans.map((plan) => (
          <span
            key={plan}
            className="rounded-full border border-emerald/30 bg-emerald/10 px-2 py-0.5 text-xs text-emerald"
          >
            {plan}
          </span>
        ))}
      </div>
      <div className="flex flex-wrap items-center gap-3 text-xs text-muted">
        <span>
          Acceptance:{" "}
          {data.ac_rate !== null ? `${data.ac_rate.toFixed(1)}%` : "—"}
        </span>
        <span>Status: {data.user_status ?? "—"}</span>
        <a
          href={outbound}
          target="_blank"
          rel="noreferrer"
          className="text-emerald hover:underline"
        >
          Open on LeetCode
        </a>
      </div>
      <p className="text-xs text-muted">{ATTRIBUTION}</p>
      {data.statement_markdown ? (
        <section
          data-testid="leetcode-statement"
          className="space-y-3 rounded-xl border border-white/10 bg-panel p-5 text-sm leading-relaxed text-parchment"
        >
          <ReactMarkdown remarkPlugins={[remarkGfm]}>
            {data.statement_markdown}
          </ReactMarkdown>
        </section>
      ) : (
        <p data-testid="no-statement" className="text-sm text-muted">
          No statement fetched (premium or not fetched). Open on LeetCode.
        </p>
      )}
      {data.example_testcases ? (
        <section className="space-y-2">
          <h2 className="text-sm font-semibold uppercase tracking-wide text-muted">
            Example testcases
          </h2>
          <pre
            data-testid="leetcode-examples"
            className="overflow-x-auto rounded-lg border border-white/10 bg-ink p-3 text-xs text-parchment"
          >
            {data.example_testcases}
          </pre>
        </section>
      ) : null}
    </div>
  );
}
