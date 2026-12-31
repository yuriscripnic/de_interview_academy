import { fireEvent, screen } from "@testing-library/react";
import { Route, Routes } from "react-router-dom";
import { expect, test, vi } from "vitest";

import * as api from "../../api/client";
import type { LastAttempt, ProblemDetail } from "../../api/types";
import { renderWithQuery } from "../../test/utils";
import { Problem } from "./Problem";

vi.mock("../../components/CodeEditor", () => ({
  CodeEditor: ({ value }: { value: string }) => (
    <div data-testid="code-editor-value">{value}</div>
  ),
}));

const STARTER =
  "def pair_sum_indices(nums, target):\n    raise NotImplementedError\n";

function detail(overrides: Partial<ProblemDetail> = {}): ProblemDetail {
  return {
    slug: "pair-sum-indices",
    title: "Pair Sum Indices",
    pattern: "arrays-hash-maps",
    difficulty: "beginner",
    estimated_minutes: 20,
    function_name: "pair_sum_indices",
    parameters: [
      { name: "nums", type: "list[int]" },
      { name: "target", type: "int" },
    ],
    return_type: "list[int]",
    time_complexity: "O(n)",
    space_complexity: "O(n)",
    tags: [],
    statement: "# Pair Sum Indices",
    examples: [],
    starter_code: STARTER,
    hints: [],
    reference_revealed: false,
    reference_code: null,
    mastery_state: "unseen",
    max_hint_level: 0,
    last_attempt: null,
    ...overrides,
  };
}

function attempt(overrides: Partial<LastAttempt> = {}): LastAttempt {
  return {
    id: 3,
    mode: "submit",
    status: "passed",
    passed: 7,
    total: 7,
    created_at: "2026-12-10T06:32:48.715031Z",
    code: "def pair_sum_indices(nums, target):\n    return [0, 1]\n",
    ...overrides,
  };
}

function mockDetail(body: ProblemDetail) {
  vi.spyOn(api, "apiGet").mockImplementation(async (path: string) => {
    if (path === "/api/config") {
      return {
        tutor_enabled: false,
        tutor_provider: "none",
        tutor_model: "test",
        app_version: "0.1.0",
      };
    }
    if (path === "/api/dsa/problems/pair-sum-indices") {
      return body;
    }
    throw new Error(`unexpected path ${path}`);
  });
}

function renderProblem() {
  return renderWithQuery(
    <Routes>
      <Route path="/dsa/problems/:slug" element={<Problem />} />
    </Routes>,
    "/dsa/problems/pair-sum-indices",
  );
}

test("restores the last attempt code and says so", async () => {
  mockDetail(detail({ last_attempt: attempt() }));
  renderProblem();

  expect(await screen.findByTestId("code-editor-value")).toHaveTextContent(
    "return [0, 1]",
  );
  const notice = screen.getByTestId("restore-notice");
  expect(notice).toHaveTextContent(/restored your last submission/i);
  expect(notice).toHaveTextContent("passed 7/7");
});

test("uses starter code when there is no last attempt", async () => {
  mockDetail(detail());
  renderProblem();

  expect(await screen.findByTestId("code-editor-value")).toHaveTextContent(
    "raise NotImplementedError",
  );
  expect(screen.queryByTestId("restore-notice")).not.toBeInTheDocument();
});

test("falls back to starter code when the last attempt is empty", async () => {
  mockDetail(detail({ last_attempt: attempt({ code: "   \n" }) }));
  renderProblem();

  expect(await screen.findByTestId("code-editor-value")).toHaveTextContent(
    "raise NotImplementedError",
  );
  expect(screen.queryByTestId("restore-notice")).not.toBeInTheDocument();
});

test("Use starter code replaces the restored code", async () => {
  mockDetail(detail({ last_attempt: attempt() }));
  renderProblem();

  await screen.findByTestId("restore-notice");
  fireEvent.click(screen.getByRole("button", { name: /use starter code/i }));

  expect(screen.getByTestId("code-editor-value")).toHaveTextContent(
    "raise NotImplementedError",
  );
  expect(screen.queryByTestId("restore-notice")).not.toBeInTheDocument();
});

test("restores an auto-saved draft before the last attempt", async () => {
  mockDetail(
    detail({
      draft_code: "def pair_sum_indices(nums, target):\n    return [1, 2]\n",
      last_attempt: attempt(),
    }),
  );
  renderProblem();

  expect(await screen.findByTestId("code-editor-value")).toHaveTextContent(
    "return [1, 2]",
  );
  const notice = screen.getByTestId("restore-notice");
  expect(notice).toHaveTextContent(/auto-saved code/i);
});

test("back button returns to patterns when there is no history", async () => {
  mockDetail(detail());
  renderWithQuery(
    <Routes>
      <Route path="/dsa/problems/:slug" element={<Problem />} />
      <Route path="/dsa/patterns" element={<div>Patterns page</div>} />
    </Routes>,
    "/dsa/problems/pair-sum-indices",
  );

  fireEvent.click(await screen.findByTestId("back-button"));
  expect(await screen.findByText("Patterns page")).toBeInTheDocument();
});
