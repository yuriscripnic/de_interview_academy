import { Link, useParams } from "react-router-dom";

import { EmptyState } from "../../components/EmptyState";
import { QuizRunner } from "../components/QuizRunner";
import { useQuizBank, useQuizBanks } from "../hooks/queries";

function QuizBankList() {
  const banks = useQuizBanks();
  if (banks.isLoading) {
    return <p className="text-muted">Loading quiz banks…</p>;
  }
  if (banks.isError || !banks.data) {
    return (
      <EmptyState
        title="Quiz banks unavailable"
        body="The quiz banks could not be loaded. Try again shortly."
      />
    );
  }
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold">Quiz banks</h1>
        <p className="mt-2 text-sm text-muted">
          Databricks certification practice and authored concept questions.
          Grading happens in your browser; no XP is awarded.
        </p>
      </div>
      {banks.data.length === 0 ? (
        <EmptyState
          title="No quiz banks yet"
          body="Add a bank under content/quizzes to see it here."
        />
      ) : (
        <ul className="space-y-3">
          {banks.data.map((bank) => (
            <li key={bank.slug}>
              <Link
                to={`/de/quiz/${bank.slug}`}
                className="block rounded-xl border border-white/10 bg-panel p-5 hover:border-gold"
              >
                <div className="flex items-baseline justify-between gap-3">
                  <h2 className="text-lg font-semibold">{bank.title}</h2>
                  <span className="text-sm text-muted">
                    {bank.item_count} questions
                  </span>
                </div>
                <p className="mt-1 text-sm text-muted">{bank.description}</p>
              </Link>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

function QuizBankView({ bank }: { bank: string }) {
  const query = useQuizBank(bank);
  if (query.isLoading) {
    return <p className="text-muted">Loading quiz…</p>;
  }
  if (query.isError || !query.data) {
    return (
      <EmptyState
        title="Quiz unavailable"
        body="This quiz bank could not be loaded."
      />
    );
  }
  const data = query.data;
  return (
    <div className="space-y-6">
      <div className="space-y-2">
        <Link to="/de/quiz" className="text-sm text-muted hover:text-gold">
          ← All quiz banks
        </Link>
        <h1 className="text-2xl font-semibold">{data.title}</h1>
        <p className="text-sm text-muted">{data.description}</p>
      </div>
      <QuizRunner items={data.items} />
    </div>
  );
}

export function Quiz() {
  const { bank } = useParams();
  if (bank) {
    return <QuizBankView bank={bank} />;
  }
  return <QuizBankList />;
}
