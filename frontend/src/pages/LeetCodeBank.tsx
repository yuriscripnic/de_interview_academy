import { useState } from "react";
import { useParams } from "react-router-dom";

import type { LeetCodeFilters } from "../api/types";
import { EmptyState } from "../components/EmptyState.tsx";
import { BankDetail } from "../components/leetcode/BankDetail.tsx";
import { BankFilters } from "../components/leetcode/BankFilters.tsx";
import { BankList } from "../components/leetcode/BankList.tsx";
import { useLeetCodeQuestions } from "../dsa/hooks/queries.ts";

const PAGE_SIZE = 100;

function BankListView() {
  const [filters, setFilters] = useState<LeetCodeFilters>({});
  const query = useLeetCodeQuestions(filters);
  const hasFilters = Boolean(
    filters.q ||
      filters.difficulty ||
      filters.tag ||
      filters.plan ||
      filters.status ||
      filters.has_statement !== undefined,
  );

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-2xl font-semibold">LeetCode Bank</h1>
        <p className="mt-2 text-sm text-muted">
          Database and Pandas questions fetched for personal local study, with
          your solved status and study-plan membership. Entries are a catalog
          and statement bank, not auto-graded questions.
        </p>
      </div>
      <BankFilters filters={filters} onChange={setFilters} />
      {query.isLoading ? (
        <p className="text-muted">Loading LeetCode questions…</p>
      ) : query.isError || !query.data ? (
        <EmptyState
          title="LeetCode Bank unavailable"
          body="The bank could not be loaded. Try again shortly."
        />
      ) : query.data.items.length === 0 ? (
        hasFilters ? (
          <EmptyState
            title="No matching questions"
            body="No LeetCode questions match these filters."
          />
        ) : (
          <EmptyState
            title="No LeetCode questions fetched yet"
            body="Run `make fetch-leetcode` (with cookies) or `make import-leetcode` (from scrap_data/leetcode/catalog.json)."
          />
        )
      ) : (
        <>
          <p className="text-xs text-muted">{query.data.attribution}</p>
          {query.data.items.length > 0 ? (
            <div className="flex flex-wrap items-center justify-between gap-2 text-sm text-muted">
              <p data-testid="leetcode-count">
                Showing{" "}
                {(filters.offset ?? 0) + 1}–{(filters.offset ?? 0) + query.data.items.length}{" "}
                of {query.data.total}
              </p>
              <div className="flex gap-2">
                {(filters.offset ?? 0) > 0 ? (
                  <button
                    type="button"
                    onClick={() =>
                      setFilters({
                        ...filters,
                        offset: Math.max(0, (filters.offset ?? 0) - PAGE_SIZE),
                      })
                    }
                    className="touch-target-y rounded-lg border border-white/15 px-3 py-1.5 text-xs hover:border-gold hover:text-gold"
                  >
                    Previous
                  </button>
                ) : null}
                {(filters.offset ?? 0) + query.data.items.length <
                query.data.total ? (
                  <button
                    type="button"
                    onClick={() =>
                      setFilters({
                        ...filters,
                        offset: (filters.offset ?? 0) + PAGE_SIZE,
                      })
                    }
                    className="touch-target-y rounded-lg border border-white/15 px-3 py-1.5 text-xs hover:border-gold hover:text-gold"
                  >
                    Next
                  </button>
                ) : null}
              </div>
            </div>
          ) : null}
          <BankList items={query.data.items} />
        </>
      )}
    </div>
  );
}

export function LeetCodeBank() {
  const { slug } = useParams();
  if (slug) {
    return <BankDetail slug={slug} />;
  }
  return <BankListView />;
}
