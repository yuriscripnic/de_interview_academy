import { useEffect, useState } from "react";
import { Link, useLocation, useNavigate, useParams } from "react-router-dom";

import type { DeRunResponse } from "../../api/types";
import { ApproachPanel } from "../components/ApproachPanel";
import { CodeEditor } from "../../components/CodeEditor";
import { EmptyState } from "../../components/EmptyState";
import { HintLadder } from "../../components/HintLadder";
import { ProblemStatement } from "../../components/ProblemStatement";
import { ResultsPanel } from "../../components/ResultsPanel";
import { RunControls } from "../../components/RunControls";
import { TutorPanel } from "../components/TutorPanel";
import { ViewTabs } from "../../components/ViewTabs";
import { WorkspaceLayout } from "../../components/WorkspaceLayout";
import { useDeviceLayout } from "../../hooks/useDeviceLayout";
import { usePeriodicSave } from "../../hooks/usePeriodicSave";
import {
  useClassifyMistake,
  useMeta,
  useQuestion,
  useRevealHint,
  useRunQuestion,
  useSaveQuestionCode,
} from "../hooks/queries";

type QuestionTab = "problem" | "code" | "results" | "tutor";

const QUESTION_TABS: ReadonlyArray<{ id: QuestionTab; label: string }> = [
  { id: "problem", label: "Problem" },
  { id: "code", label: "Code" },
  { id: "results", label: "Results" },
  { id: "tutor", label: "Tutor" },
];

export function Question() {
  const { slug: routeSlug } = useParams();
  const slug = routeSlug ?? "";
  const navigate = useNavigate();
  const location = useLocation();
  const question = useQuestion(slug);
  const meta = useMeta();
  const revealHint = useRevealHint(slug);
  const runQuestion = useRunQuestion(slug);
  const saveCode = useSaveQuestionCode(slug);
  const classifyMistake = useClassifyMistake(slug);
  const layout = useDeviceLayout();
  const isCompact = layout === "phone" || layout === "tablet-portrait";
  const isTabletLandscape = layout === "tablet-landscape";
  const isWide = layout === "desktop" || layout === "tablet-landscape";

  const [code, setCode] = useState("");
  const [initialized, setInitialized] = useState(false);
  const [restored, setRestored] = useState(false);
  const [restoredDraft, setRestoredDraft] = useState(false);
  const [elapsed, setElapsed] = useState(0);
  const [result, setResult] = useState<DeRunResponse | null>(null);
  const [runError, setRunError] = useState<string | null>(null);
  const [debrief, setDebrief] = useState<{
    attemptId: number;
    nonce: number;
  } | null>(null);
  const [referenceCode, setReferenceCode] = useState<string | null>(null);
  const [tab, setTab] = useState<QuestionTab>("problem");
  const [editorFocused, setEditorFocused] = useState(false);

  useEffect(() => {
    setInitialized(false);
    setCode("");
    setRestored(false);
    setRestoredDraft(false);
    setResult(null);
    setRunError(null);
    setElapsed(0);
    setDebrief(null);
    setReferenceCode(null);
    setTab("problem");
    setEditorFocused(false);
  }, [slug]);

  useEffect(() => {
    if (question.data && !initialized) {
      const draft = question.data.draft_code;
      const hasDraft = Boolean(draft && draft.trim());
      const last = question.data.last_code;
      const hasLast = Boolean(last && last.trim());
      if (hasDraft && draft) {
        setCode(draft);
        setRestoredDraft(true);
        setRestored(false);
      } else {
        setCode(hasLast && last ? last : (question.data.starter_code ?? ""));
        setRestored(hasLast);
        setRestoredDraft(false);
      }
      setInitialized(true);
    }
  }, [question.data, initialized]);

  usePeriodicSave({
    value: code,
    ready: initialized,
    resetKey: slug,
    onSave: (next) => saveCode.mutateAsync(next),
  });

  useEffect(() => {
    const timer = window.setInterval(() => setElapsed((value) => value + 1), 1000);
    return () => window.clearInterval(timer);
  }, [slug]);

  if (question.isLoading) {
    return <p className="text-muted">Loading question…</p>;
  }
  if (question.isError || !question.data) {
    return (
      <EmptyState
        title="Question unavailable"
        body="This question could not be loaded. Return to the tracks page."
      />
    );
  }

  const data = question.data;
  if (data.type !== "coding") {
    return (
      <EmptyState
        title="Conceptual question"
        body="This question is answered in the study view."
      />
    );
  }

  const language = data.engine === "sql" ? "sql" : "python";

  const execute = async (mode: "run" | "submit") => {
    setRunError(null);
    setRestored(false);
    setRestoredDraft(false);
    try {
      const response = await runQuestion.mutateAsync({ code, mode });
      setResult(response);
    } catch (error) {
      setRunError(error instanceof Error ? error.message : "Execution failed.");
    }
  };

  const reveal = async (level: number) => {
    try {
      const hint = await revealHint.mutateAsync(level);
      if (level === 5) {
        setReferenceCode(hint.text);
      }
    } catch {
      // The question detail refresh shows the current hint state.
    }
  };

  const resultsKey = result ? result.attempt_id : null;
  const resultsNode = result ? (
    <ResultsPanel
      status={result.status}
      cases={result.cases}
      summary={result.summary}
      mistakeType={result.mistake_type}
      error={result.error}
      stdout={result.stdout}
      stderr={result.stderr}
      renderTables={language === "sql"}
      onClassify={(type) =>
        classifyMistake.mutate({ attemptId: result.attempt_id, type })
      }
      onDebrief={() =>
        setDebrief({ attemptId: result.attempt_id, nonce: Date.now() })
      }
    />
  ) : null;

  const goBack = () => {
    if (location.key !== "default") {
      navigate(-1);
    } else {
      navigate(`/de/tracks/${data.track}`);
    }
  };

  const header = (
    <div className="space-y-2">
      <button
        type="button"
        data-testid="back-button"
        onClick={goBack}
        className="text-sm text-muted hover:text-gold"
      >
        ← Back
      </button>
      <div className="flex items-center justify-between gap-4">
        <h1 className="text-xl font-semibold">{data.title}</h1>
        <span className="text-sm tabular-nums text-muted">
          {Math.floor(elapsed / 60)}:{String(elapsed % 60).padStart(2, "0")}
        </span>
      </div>
    </div>
  );

  const problemPanel = (
    <>
      <ProblemStatement
        statement={data.statement}
        meta={{
          title: data.title,
          difficulty: data.difficulty,
          estimated_minutes: data.estimated_minutes,
          engine: data.engine,
          function_name: data.function_name,
        }}
      />
      <HintLadder
        hints={data.hints_revealed}
        referenceRevealed={data.progress.max_hint_level >= 5}
        referenceCode={referenceCode}
        onReveal={(level) => void reveal(level)}
        onRevealReference={() => void reveal(5)}
      />
      <ApproachPanel slug={slug} available={data.approach_available} />
    </>
  );

  const restoreNotice =
    restoredDraft || restored ? (
      <div
        data-testid="restore-notice"
        className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-white/10 bg-panel px-3 py-2 text-xs text-muted"
      >
        <span>
          {restoredDraft
            ? "Restored your auto-saved code."
            : "Restored your last attempt code."}
        </span>
        <button
          type="button"
          className="text-gold hover:underline"
          onClick={() => {
            setCode(data.starter_code ?? "");
            setRestored(false);
            setRestoredDraft(false);
          }}
        >
          Use starter code
        </button>
      </div>
    ) : null;

  const editor = (
    <CodeEditor
      value={code}
      onChange={setCode}
      title={data.title}
      focused={editorFocused}
      onFocusedChange={setEditorFocused}
      onRun={() => void execute("run")}
      onSubmit={() => void execute("submit")}
      pending={runQuestion.isPending}
      results={resultsNode}
      resultsKey={resultsKey}
      language={language}
    />
  );

  const runControls = (
    <RunControls
      pending={runQuestion.isPending}
      onRun={() => void execute("run")}
      onSubmit={() => void execute("submit")}
    />
  );

  const disclaimer = (
    <p className="text-xs text-muted">
      Submissions run in a separate process with CPU, memory, and time limits.
      This contains accidents, not malicious code.
    </p>
  );

  const tutorPanel = (
    <TutorPanel
      questionSlug={slug}
      code={code}
      enabled={meta.data?.tutor_enabled ?? false}
      debrief={debrief}
    />
  );

  if (isCompact) {
    return (
      <div className="space-y-4">
        {header}
        <ViewTabs
          ariaLabel="Question workspace"
          tabs={QUESTION_TABS}
          active={tab}
          onChange={setTab}
        />
        <div hidden={tab !== "problem"} className="space-y-4">
          {problemPanel}
        </div>
        <div hidden={tab !== "code"} className="space-y-4">
          {restoreNotice}
          {editor}
          {runControls}
          {disclaimer}
          {runError ? <p className="text-sm text-rose">{runError}</p> : null}
        </div>
        <div hidden={tab !== "results"} className="space-y-4">
          {editorFocused ? (
            <p className="text-sm text-muted">Results are shown in the editor.</p>
          ) : result ? (
            resultsNode
          ) : (
            <p className="text-sm text-muted">Run the code to see results.</p>
          )}
        </div>
        <div hidden={tab !== "tutor"} className="space-y-4">
          {tutorPanel}
        </div>
      </div>
    );
  }

  if (isWide && isTabletLandscape) {
    return (
      <div className="space-y-4">
        {header}
        <div className="grid gap-4 lg:grid-cols-[minmax(0,22rem)_minmax(0,1fr)]">
          <div className="space-y-4">{problemPanel}</div>
          <div className="min-w-0 space-y-4">
            {restoreNotice}
            {editor}
            {runControls}
            {disclaimer}
            {runError ? <p className="text-sm text-rose">{runError}</p> : null}
            {!editorFocused && result ? resultsNode : null}
            {tutorPanel}
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      {header}
      <div className="text-xs text-muted">
        <Link to={`/de/tracks/${data.track}`} className="hover:text-gold">
          {data.track}
        </Link>{" "}
        / {data.topic}
      </div>
      <WorkspaceLayout
        left={problemPanel}
        center={
          <>
            {restoreNotice}
            {editor}
            {runControls}
            {disclaimer}
            {runError ? <p className="text-sm text-rose">{runError}</p> : null}
            {resultsNode}
          </>
        }
        right={tutorPanel}
      />
    </div>
  );
}
