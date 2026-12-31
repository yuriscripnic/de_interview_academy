import type { CaseResult, RunError, RunSummary } from "../api/types";
import { MistakePicker } from "./MistakePicker";

interface ResultsPanelProps {
  status: string;
  cases: CaseResult[];
  summary: RunSummary;
  mistakeType?: string | null;
  onClassify?: (type: string) => void;
  onDebrief?: () => void;
  error?: RunError | null;
  renderTables?: boolean;
  stdout?: string;
  stderr?: string;
}

function isTableValue(value: unknown): value is unknown[][] {
  return Array.isArray(value) && value.every((row) => Array.isArray(row));
}

function formatCell(value: unknown): string {
  if (value === null || value === undefined) {
    return "NULL";
  }
  if (typeof value === "object") {
    return JSON.stringify(value);
  }
  return String(value);
}

function TableValue({
  label,
  value,
}: {
  label: string;
  value: unknown[][];
}) {
  return (
    <div>
      <p>{label}:</p>
      <div className="overflow-x-auto">
        <table className="mt-1 border-collapse text-xs">
          <tbody>
            {value.map((row, rowIndex) => (
              <tr key={rowIndex}>
                {row.map((cell, cellIndex) => (
                  <td
                    key={cellIndex}
                    className="border border-white/10 px-2 py-1"
                  >
                    {formatCell(cell)}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

export function ResultsPanel({
  status,
  cases,
  summary,
  mistakeType,
  onClassify,
  onDebrief,
  error,
  renderTables = false,
  stdout,
  stderr,
}: ResultsPanelProps) {
  return (
    <section className="min-w-0 space-y-3 rounded-xl border border-white/10 bg-panel p-4">
      <div className="flex flex-wrap items-center justify-between gap-2 text-sm">
        <span className={status === "passed" ? "text-emerald" : "text-rose"}>
          {status}
        </span>
        <span className="text-muted">
          {summary.passed}/{summary.total} passed · {summary.duration_ms} ms
        </span>
      </div>
      {error ? (
        <div className="max-h-64 overflow-y-auto rounded-lg border border-rose/40 bg-rose/10 px-3 py-2 text-sm">
          <p className="font-medium text-rose">{error.type}</p>
          <p className="mt-1 whitespace-pre-wrap break-words text-muted">
            {error.message}
          </p>
          {error.traceback ? (
            <pre
              data-testid="error-traceback"
              className="mt-2 max-h-48 overflow-auto whitespace-pre-wrap break-words font-mono text-xs text-muted"
            >
              {error.traceback}
            </pre>
          ) : null}
        </div>
      ) : null}
      {onDebrief ? (
        <button
          type="button"
          onClick={onDebrief}
          className="touch-target-y rounded-lg border border-white/15 px-3 py-2 text-sm hover:border-gold hover:text-gold"
        >
          Debrief with mentor
        </button>
      ) : null}
      {stdout || stderr ? (
        <div
          data-testid="run-output"
          className="space-y-1 rounded-lg border border-white/10 bg-ink px-3 py-2 text-xs"
        >
          <p className="text-[10px] uppercase tracking-wide text-muted">
            Program output
          </p>
          {stdout ? (
            <pre className="max-h-48 overflow-auto whitespace-pre-wrap break-words font-mono text-parchment">
              {stdout}
            </pre>
          ) : null}
          {stderr ? (
            <pre className="max-h-48 overflow-auto whitespace-pre-wrap break-words font-mono text-rose/80">
              {stderr}
            </pre>
          ) : null}
        </div>
      ) : null}
      <ul className="space-y-2">
        {cases.map((testCase) => (
          <li
            key={testCase.name}
            data-testid={`case-${testCase.name}`}
            className="min-w-0 rounded-lg border border-white/5 px-3 py-2 text-sm"
          >
            <div className="flex flex-wrap items-center justify-between gap-2">
              <span className="min-w-0 break-words">{testCase.name}</span>
              <span className={testCase.passed ? "text-emerald" : "text-rose"}>
                {testCase.passed ? "pass" : "fail"}
              </span>
              <span className="text-muted">{testCase.duration_ms} ms</span>
            </div>
            {testCase.visible ? (
              <div className="mt-1 max-h-64 space-y-1 overflow-y-auto text-xs text-muted">
                {renderTables &&
                (isTableValue(testCase.expected) ||
                  isTableValue(testCase.actual)) ? (
                  <div className="space-y-2">
                    {isTableValue(testCase.expected) ? (
                      <TableValue
                        label="Expected"
                        value={testCase.expected}
                      />
                    ) : (
                      <p className="break-words whitespace-pre-wrap">
                        Expected: {JSON.stringify(testCase.expected)}
                      </p>
                    )}
                    {isTableValue(testCase.actual) ? (
                      <TableValue label="Actual" value={testCase.actual} />
                    ) : (
                      <p className="break-words whitespace-pre-wrap">
                        Actual: {JSON.stringify(testCase.actual)}
                      </p>
                    )}
                  </div>
                ) : (
                  <>
                    <p className="break-words whitespace-pre-wrap">
                      Expected: {JSON.stringify(testCase.expected)}
                    </p>
                    <p className="break-words whitespace-pre-wrap">
                      Actual: {JSON.stringify(testCase.actual)}
                    </p>
                  </>
                )}
                {testCase.error_type ? (
                  <p className="break-words whitespace-pre-wrap text-rose">
                    {testCase.error_type}: {testCase.error_message}
                  </p>
                ) : null}
                {testCase.traceback ? (
                  <pre
                    data-testid={`case-traceback-${testCase.name}`}
                    className="max-h-48 overflow-auto whitespace-pre-wrap break-words font-mono text-xs text-muted"
                  >
                    {testCase.traceback}
                  </pre>
                ) : null}
                {testCase.stdout ? (
                  <div data-testid={`case-stdout-${testCase.name}`}>
                    <p className="text-[10px] uppercase tracking-wide text-muted">
                      Output
                    </p>
                    <pre className="max-h-40 overflow-auto whitespace-pre-wrap break-words font-mono text-parchment">
                      {testCase.stdout}
                    </pre>
                  </div>
                ) : null}
                {testCase.stderr ? (
                  <div data-testid={`case-stderr-${testCase.name}`}>
                    <p className="text-[10px] uppercase tracking-wide text-muted">
                      stderr
                    </p>
                    <pre className="max-h-40 overflow-auto whitespace-pre-wrap break-words font-mono text-rose/80">
                      {testCase.stderr}
                    </pre>
                  </div>
                ) : null}
              </div>
            ) : (
              <p className="mt-1 text-xs text-muted">
                hidden {testCase.error_type ? `· ${testCase.error_type}` : "test"}
              </p>
            )}
          </li>
        ))}
      </ul>
      {onClassify && status !== "passed" ? (
        <MistakePicker selected={mistakeType ?? null} onSelect={onClassify} />
      ) : null}
    </section>
  );
}
