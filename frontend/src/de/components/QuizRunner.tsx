import { useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

import type { QuizItem } from "../../api/types";

function InlineMarkdown({ text }: { text: string }) {
  return (
    <ReactMarkdown
      remarkPlugins={[remarkGfm]}
      components={{
        p: ({ children }) => <span>{children}</span>,
        ul: ({ children }) => <span>{children}</span>,
        ol: ({ children }) => <span>{children}</span>,
        li: ({ children }) => <span>{children}</span>,
        pre: ({ children }) => <span>{children}</span>,
      }}
    >
      {text}
    </ReactMarkdown>
  );
}

function sameSet(left: number[], right: number[]): boolean {
  if (left.length !== right.length) {
    return false;
  }
  const sortedLeft = [...left].sort((a, b) => a - b);
  const sortedRight = [...right].sort((a, b) => a - b);
  return sortedLeft.every((value, index) => value === sortedRight[index]);
}

export function QuizRunner({ items }: { items: QuizItem[] }) {
  const [selected, setSelected] = useState<Record<string, number[]>>({});
  const [checked, setChecked] = useState<Record<string, boolean>>({});

  const choose = (item: QuizItem, index: number) => {
    if (checked[item.id]) {
      return;
    }
    setSelected((previous) => {
      const current = previous[item.id] ?? [];
      if (!item.multi) {
        return { ...previous, [item.id]: [index] };
      }
      return {
        ...previous,
        [item.id]: current.includes(index)
          ? current.filter((value) => value !== index)
          : [...current, index],
      };
    });
    if (!item.multi) {
      setChecked((previous) => ({ ...previous, [item.id]: true }));
    }
  };

  return (
    <div className="space-y-4">
      {items.map((item) => {
        const selectedIndices = selected[item.id] ?? [];
        const isChecked = checked[item.id] ?? false;
        const correctIndices = item.options
          .map((option, index) => (option.correct ? index : -1))
          .filter((index) => index >= 0);
        const isCorrect = isChecked && sameSet(selectedIndices, correctIndices);
        return (
          <article
            key={item.id}
            data-testid={`quiz-item-${item.id}`}
            className="space-y-3 rounded-xl border border-white/10 bg-panel p-5"
          >
            <div className="flex flex-wrap items-center gap-2 text-xs">
              {item.community_recall ? (
                <span className="rounded-full border border-gold/40 bg-gold/10 px-2 py-0.5 text-gold">
                  Community recall
                </span>
              ) : null}
              {item.multi ? (
                <span className="rounded-full border border-white/10 px-2 py-0.5 text-muted">
                  Select all that apply
                </span>
              ) : null}
            </div>
            <div className="font-medium text-parchment">
              <ReactMarkdown remarkPlugins={[remarkGfm]}>
                {item.prompt}
              </ReactMarkdown>
            </div>
            <div className="grid gap-2">
              {item.options.map((option, index) => {
                const isSelected = selectedIndices.includes(index);
                const tone = !isChecked
                  ? "border-white/10 hover:border-gold/60"
                  : option.correct
                    ? "border-emerald/60 bg-emerald/10"
                    : isSelected
                      ? "border-rose/60 bg-rose/10"
                      : "border-white/10 opacity-60";
                if (item.multi) {
                  return (
                    <label
                      key={index}
                      className={`touch-target-y flex items-start justify-between gap-3 rounded-lg border px-4 py-3 text-left text-sm transition ${tone}`}
                    >
                      <span className="flex items-start gap-2">
                        <input
                          type="checkbox"
                          checked={isSelected}
                          disabled={isChecked}
                          onChange={() => choose(item, index)}
                        />
                        <span className="min-w-0 break-words">
                          <InlineMarkdown text={option.text} />
                        </span>
                      </span>
                      {isChecked && option.correct ? (
                        <span className="shrink-0 text-xs font-medium text-emerald">
                          Correct
                        </span>
                      ) : null}
                      {isChecked && isSelected && !option.correct ? (
                        <span className="shrink-0 text-xs font-medium text-rose">
                          Incorrect
                        </span>
                      ) : null}
                    </label>
                  );
                }
                return (
                  <button
                    key={index}
                    type="button"
                    aria-pressed={isSelected}
                    onClick={() => choose(item, index)}
                    className={`touch-target-y flex items-start justify-between gap-3 rounded-lg border px-4 py-3 text-left text-sm transition ${tone}`}
                  >
                    <span className="min-w-0 break-words">
                      <InlineMarkdown text={option.text} />
                    </span>
                    {isChecked && option.correct ? (
                      <span className="shrink-0 text-xs font-medium text-emerald">
                        Correct
                      </span>
                    ) : null}
                    {isChecked && isSelected && !option.correct ? (
                      <span className="shrink-0 text-xs font-medium text-rose">
                        Incorrect
                      </span>
                    ) : null}
                  </button>
                );
              })}
            </div>
            {item.multi && !isChecked ? (
              <button
                type="button"
                disabled={selectedIndices.length === 0}
                onClick={() =>
                  setChecked((previous) => ({ ...previous, [item.id]: true }))
                }
                className="touch-target-y rounded-lg bg-gold px-3 py-2 text-sm font-semibold text-ink disabled:opacity-40"
              >
                Check answer
              </button>
            ) : null}
            {item.source ? (
              <div className="space-y-1 text-xs text-muted">
                <p>
                  Source: {item.source.name} ({item.source.ref})
                </p>
                {item.source.attribution ? (
                  <p>{item.source.attribution}</p>
                ) : null}
                {item.source.url ? (
                  <a
                    href={item.source.url}
                    target="_blank"
                    rel="noreferrer"
                    className="text-emerald hover:underline"
                  >
                    Source link
                  </a>
                ) : null}
              </div>
            ) : null}
            {isChecked ? (
              <div
                data-testid={`quiz-result-${item.id}`}
                className="space-y-1 text-sm"
              >
                <p
                  className={
                    isCorrect ? "font-medium text-emerald" : "font-medium text-rose"
                  }
                >
                  {isCorrect ? "Correct" : "Incorrect"}
                </p>
                <div className="text-muted">
                  <ReactMarkdown remarkPlugins={[remarkGfm]}>
                    {item.explanation}
                  </ReactMarkdown>
                </div>
              </div>
            ) : null}
          </article>
        );
      })}
    </div>
  );
}

