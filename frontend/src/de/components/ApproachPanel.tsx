import { useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

import { useApproach } from "../hooks/queries";

interface ApproachPanelProps {
  slug: string;
  available: boolean;
}

export function ApproachPanel({ slug, available }: ApproachPanelProps) {
  const [open, setOpen] = useState(false);
  const query = useApproach(slug, available && open);
  if (!available) {
    return null;
  }
  return (
    <section className="space-y-2 rounded-xl border border-white/10 bg-panel p-4">
      <button
        type="button"
        onClick={() => setOpen((value) => !value)}
        className="touch-target-y w-full rounded-lg border border-white/15 px-3 py-2 text-sm hover:border-gold hover:text-gold"
      >
        {open ? "Hide approach notes" : "Approach notes"}
      </button>
      {open ? (
        query.isLoading ? (
          <p className="text-sm text-muted">Loading approach notes…</p>
        ) : query.isError ? (
          <p className="text-sm text-rose">Could not load approach notes.</p>
        ) : (
          <div
            data-testid="approach-notes"
            className="space-y-2 text-sm leading-relaxed text-parchment"
          >
            <ReactMarkdown remarkPlugins={[remarkGfm]}>
              {query.data?.approach ?? ""}
            </ReactMarkdown>
          </div>
        )
      ) : null}
    </section>
  );
}
