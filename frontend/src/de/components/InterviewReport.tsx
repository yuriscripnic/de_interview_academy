import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

export function InterviewReport({
  report,
  verdict,
}: {
  report: string;
  verdict?: string | null;
}) {
  return (
    <section className="rounded-xl border border-white/10 bg-panel p-4">
      <h2 className="text-sm font-semibold uppercase tracking-wide text-muted">
        Interview report
      </h2>
      {verdict ? (
        <p
          data-testid="interview-verdict"
          className="mt-2 text-sm font-semibold text-gold"
        >
          Verdict: {verdict.replaceAll("_", " ")}
        </p>
      ) : null}
      <div className="mt-2 space-y-3 text-sm leading-relaxed text-parchment">
        <ReactMarkdown remarkPlugins={[remarkGfm]}>{report}</ReactMarkdown>
      </div>
    </section>
  );
}
