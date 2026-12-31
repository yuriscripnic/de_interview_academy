import { fireEvent, screen } from "@testing-library/react";
import { Route, Routes } from "react-router-dom";
import { afterEach, expect, test, vi } from "vitest";

import * as api from "../../api/client";
import { renderWithQuery } from "../../test/utils";
import { Question } from "./Question";

vi.mock("../../components/CodeEditor", () => ({
  CodeEditor: ({
    value,
    language,
  }: {
    value: string;
    language?: string;
  }) => (
    <div data-testid="code-editor">
      <div data-testid="code-editor-value">{value}</div>
      <div data-testid="code-editor-language">{language ?? "python"}</div>
    </div>
  ),
}));

afterEach(() => {
  vi.restoreAllMocks();
});

function detail(overrides: Record<string, unknown> = {}) {
  return {
    slug: "sum-two",
    title: "Sum Two",
    track: "python",
    topic: "basics",
    type: "coding",
    difficulty: "beginner",
    estimated_minutes: 5,
    tags: [],
    source: null,
    statement: "Return the sum of two integers.",
    engine: "python",
    function_name: "add",
    parameters: [
      { name: "a", type: "int" },
      { name: "b", type: "int" },
    ],
    return_type: "int",
    time_complexity: "O(1)",
    space_complexity: "O(1)",
    starter_code: "def add(a, b):\n    raise NotImplementedError\n",
    hints_revealed: [],
    progress: {
      question_slug: "sum-two",
      mastery_state: "unseen",
      best_solve_hint_level: null,
      max_hint_level: 0,
      solve_count: 0,
      first_solved_at: null,
      last_pass_at: null,
    },
    approach_available: false,
    last_code: null,
    concept_review: null,
    ...overrides,
  };
}

const RUN_RESPONSE = {
  attempt_id: 12,
  status: "failed",
  cases: [
    {
      name: "v1",
      visible: true,
      passed: false,
      duration_ms: 2,
      error_type: null,
      error_message: null,
      expected: 3,
      actual: 99,
      traceback: null,
    },
  ],
  summary: { total: 1, passed: 0, failed: 1, duration_ms: 2 },
  xp_awarded: 0,
  mistake_type: "implementation",
  profile: {
    total_xp: 0,
    level: 1,
    xp_into_level: 0,
    xp_for_next: 250,
    current_streak: 1,
    longest_streak: 1,
    solved_count: 0,
    mastered_count: 0,
  },
  progress: {
    question_slug: "sum-two",
    mastery_state: "in_progress",
    best_solve_hint_level: null,
    max_hint_level: 0,
    solve_count: 0,
    first_solved_at: null,
    last_pass_at: null,
  },
  error: null,
};

function renderQuestion(slug: string) {
  return renderWithQuery(
    <Routes>
      <Route path="/de/questions/:slug" element={<Question />} />
    </Routes>,
    `/de/questions/${slug}`,
  );
}

test("renders coding question, runs visible tests, hides approach when locked", async () => {
  const get = vi.spyOn(api, "apiGet").mockImplementation(async (path: string) => {
    if (path === "/api/meta") {
      return { app_version: "0.1.0", tutor_enabled: false, tutor_provider: "none", tutor_model: "test" };
    }
    if (path === "/api/de/questions/sum-two") return detail();
    throw new Error(`unexpected path ${path}`);
  });
  const post = vi.spyOn(api, "apiPost").mockResolvedValue(RUN_RESPONSE);
  renderQuestion("sum-two");
  expect((await screen.findAllByText("Sum Two")).length).toBeGreaterThan(0);
  expect(screen.getByText("Return the sum of two integers.")).toBeInTheDocument();
  expect(screen.getByTestId("code-editor-language")).toHaveTextContent("python");
  expect(screen.queryByRole("button", { name: /approach notes/i })).toBeNull();
  fireEvent.click(screen.getByRole("button", { name: /run visible tests/i }));
  expect(await screen.findByText(/Actual: 99/)).toBeInTheDocument();
  expect(post).toHaveBeenCalledWith("/api/de/questions/sum-two/run", {
    code: "def add(a, b):\n    raise NotImplementedError\n",
    mode: "run",
  });
  expect(get).toHaveBeenCalledWith("/api/de/questions/sum-two");
});

test("sql question renders tables in results", async () => {
  vi.spyOn(api, "apiGet").mockImplementation(async (path: string) => {
    if (path === "/api/meta") {
      return { app_version: "0.1.0", tutor_enabled: false, tutor_provider: "none", tutor_model: "test" };
    }
    if (path === "/api/de/questions/sql-count") {
      return detail({
        slug: "sql-count",
        title: "SQL Count",
        engine: "sql",
        function_name: null,
        parameters: [],
        return_type: null,
        statement: "Count the rows.",
        starter_code: "-- query\n",
        approach_available: true,
      });
    }
    throw new Error(`unexpected path ${path}`);
  });
  vi.spyOn(api, "apiPost").mockResolvedValue({
    ...RUN_RESPONSE,
    cases: [
      {
        name: "sql-visible",
        visible: true,
        passed: false,
        duration_ms: 1,
        error_type: null,
        error_message: null,
        expected: [[1, "a"], [2, "b"]],
        actual: [[1, "a"], [3, "c"]],
        traceback: null,
      },
    ],
  });
  renderQuestion("sql-count");
  expect(await screen.findByTestId("code-editor-language")).toHaveTextContent("sql");
  expect(screen.getByRole("button", { name: /approach notes/i })).toBeInTheDocument();
  fireEvent.click(screen.getByRole("button", { name: /run visible tests/i }));
  expect((await screen.findAllByRole("table")).length).toBeGreaterThan(0);
  expect(screen.getByText("b")).toBeInTheDocument();
  expect(screen.getByText("c")).toBeInTheDocument();
});

test("restores an auto-saved draft before the last attempt", async () => {
  vi.spyOn(api, "apiGet").mockImplementation(async (path: string) => {
    if (path === "/api/meta") {
      return { app_version: "0.1.0", tutor_enabled: false, tutor_provider: "none", tutor_model: "test" };
    }
    if (path === "/api/de/questions/sum-two") {
      return detail({
        draft_code: "def add(a, b):\n    return 42\n",
        last_code: "def add(a, b):\n    return 1\n",
      });
    }
    throw new Error(`unexpected path ${path}`);
  });
  renderQuestion("sum-two");

  expect(await screen.findByTestId("code-editor-value")).toHaveTextContent(
    "return 42",
  );
  expect(screen.getByTestId("restore-notice")).toHaveTextContent(/auto-saved code/i);
});

test("back button returns to the track when there is no history", async () => {
  vi.spyOn(api, "apiGet").mockImplementation(async (path: string) => {
    if (path === "/api/meta") {
      return { app_version: "0.1.0", tutor_enabled: false, tutor_provider: "none", tutor_model: "test" };
    }
    if (path === "/api/de/questions/sum-two") return detail();
    throw new Error(`unexpected path ${path}`);
  });
  renderWithQuery(
    <Routes>
      <Route path="/de/questions/:slug" element={<Question />} />
      <Route path="/de/tracks/:track" element={<div>Track page</div>} />
    </Routes>,
    "/de/questions/sum-two",
  );

  fireEvent.click(await screen.findByTestId("back-button"));
  expect(await screen.findByText("Track page")).toBeInTheDocument();
});
