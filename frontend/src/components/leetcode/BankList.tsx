import { Link } from "react-router-dom";

import type { LeetCodeSummary } from "../../api/types";

export function BankList({ items }: { items: LeetCodeSummary[] }) {
  return (
    <ul className="space-y-3">
      {items.map((item) => (
        <li key={item.slug}>
          <Link
            to={`/leetcode/${item.slug}`}
            data-testid={`leetcode-row-${item.slug}`}
            className="block rounded-xl border border-white/10 bg-panel p-4 transition hover:border-gold"
          >
            <div className="flex flex-wrap items-center gap-2">
              <span className="text-xs tabular-nums text-muted">
                {item.frontend_id ?? "—"}
              </span>
              <span className="font-medium text-parchment">{item.title}</span>
              <span className="rounded-full border border-white/10 px-2 py-0.5 text-xs text-muted">
                {item.difficulty}
              </span>
              {item.paid_only ? (
                <span className="rounded-full border border-gold/40 bg-gold/10 px-2 py-0.5 text-xs text-gold">
                  Premium
                </span>
              ) : null}
            </div>
            <div className="mt-2 flex flex-wrap gap-1.5">
              {item.tags.map((tag) => (
                <span
                  key={tag.slug}
                  className="rounded-full border border-white/10 px-2 py-0.5 text-xs text-muted"
                >
                  {tag.name}
                </span>
              ))}
            </div>
            <div className="mt-2 flex flex-wrap gap-3 text-xs text-muted">
              <span>
                {item.ac_rate !== null ? `${item.ac_rate.toFixed(1)}%` : "—"}
              </span>
              <span>{item.user_status ?? "—"}</span>
              <span>{item.has_statement ? "Statement" : "Metadata only"}</span>
            </div>
          </Link>
        </li>
      ))}
    </ul>
  );
}
