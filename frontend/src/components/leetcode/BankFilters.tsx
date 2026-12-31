import type { LeetCodeFilters } from "../../api/types";

const DIFFICULTIES = ["any", "easy", "medium", "hard"] as const;
const STATUSES = ["any", "ac", "notac", "todo"] as const;
const DEFAULT_PLANS = ["top-sql-50", "introduction-to-pandas"] as const;

interface BankFiltersProps {
  filters: LeetCodeFilters;
  onChange: (next: LeetCodeFilters) => void;
  planOptions?: readonly string[];
}

const CONTROL_CLASS =
  "w-full rounded-lg border border-white/10 bg-ink px-3 py-2 text-sm outline-none focus:border-gold";

export function BankFilters({
  filters,
  onChange,
  planOptions = DEFAULT_PLANS,
}: BankFiltersProps) {
  const update = (patch: Partial<LeetCodeFilters>) =>
    onChange({ ...filters, ...patch, offset: undefined });

  return (
    <section className="grid gap-3 rounded-xl border border-white/10 bg-panel p-4 md:grid-cols-5">
      <label className="block text-sm">
        <span className="mb-1 block text-xs uppercase tracking-wide text-muted">
          Search
        </span>
        <input
          aria-label="Search"
          placeholder="Search titles or slugs"
          value={filters.q ?? ""}
          onChange={(event) => update({ q: event.target.value || undefined })}
          className={CONTROL_CLASS}
        />
      </label>
      <label className="block text-sm">
        <span className="mb-1 block text-xs uppercase tracking-wide text-muted">
          Difficulty
        </span>
        <select
          aria-label="Difficulty"
          value={filters.difficulty ?? "any"}
          onChange={(event) =>
            update({
              difficulty:
                event.target.value === "any" ? undefined : event.target.value,
            })
          }
          className={CONTROL_CLASS}
        >
          {DIFFICULTIES.map((value) => (
            <option key={value} value={value}>
              {value}
            </option>
          ))}
        </select>
      </label>
      <label className="block text-sm">
        <span className="mb-1 block text-xs uppercase tracking-wide text-muted">
          Status
        </span>
        <select
          aria-label="Status"
          value={filters.status ?? "any"}
          onChange={(event) =>
            update({
              status:
                event.target.value === "any" ? undefined : event.target.value,
            })
          }
          className={CONTROL_CLASS}
        >
          {STATUSES.map((value) => (
            <option key={value} value={value}>
              {value}
            </option>
          ))}
        </select>
      </label>
      <label className="block text-sm">
        <span className="mb-1 block text-xs uppercase tracking-wide text-muted">
          Study plan
        </span>
        <select
          aria-label="Study plan"
          value={filters.plan ?? "any"}
          onChange={(event) =>
            update({
              plan: event.target.value === "any" ? undefined : event.target.value,
            })
          }
          className={CONTROL_CLASS}
        >
          <option value="any">any</option>
          {planOptions.map((value) => (
            <option key={value} value={value}>
              {value}
            </option>
          ))}
        </select>
      </label>
      <label className="block text-sm">
        <span className="mb-1 block text-xs uppercase tracking-wide text-muted">
          Tag
        </span>
        <input
          aria-label="Tag"
          placeholder="Tag slug"
          value={filters.tag ?? ""}
          onChange={(event) => update({ tag: event.target.value || undefined })}
          className={CONTROL_CLASS}
        />
      </label>
    </section>
  );
}
