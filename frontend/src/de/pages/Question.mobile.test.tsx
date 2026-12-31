import { cleanup, fireEvent, screen } from "@testing-library/react";
import { Route, Routes } from "react-router-dom";
import { afterEach, expect, test, vi } from "vitest";

import * as api from "../../api/client";
import { installMatchMedia } from "../../test/media";
import { renderWithQuery } from "../../test/utils";
import { Question } from "./Question";

vi.mock("../../components/CodeEditor", () => ({
  CodeEditor: ({ value }: { value: string }) => (
    <div data-testid="code-editor-value">{value}</div>
  ),
}));

afterEach(() => {
  cleanup();
  delete (window as { matchMedia?: unknown }).matchMedia;
  vi.restoreAllMocks();
});

test("mobile workspace exposes statement, code, results, and tutor tabs", async () => {
  installMatchMedia((query) => query.includes("max-width: 767px"));
  vi.spyOn(api, "apiGet").mockImplementation(async (path: string) => {
    if (path === "/api/meta") {
      return { app_version: "0.1.0", tutor_enabled: false, tutor_provider: "none", tutor_model: "test" };
    }
    if (path === "/api/de/questions/sum-two") {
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
        statement: "Return the sum.",
        engine: "python",
        function_name: "add",
        parameters: [],
        return_type: "int",
        time_complexity: null,
        space_complexity: null,
        starter_code: "def add(a, b): pass\n",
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
      };
    }
    throw new Error(`unexpected path ${path}`);
  });
  renderWithQuery(
    <Routes>
      <Route path="/de/questions/:slug" element={<Question />} />
    </Routes>,
    "/de/questions/sum-two",
  );
  expect(await screen.findByRole("tablist", { name: "Question workspace" })).toBeInTheDocument();
  for (const id of ["problem", "code", "results", "tutor"]) {
    expect(screen.getByTestId(`view-tab-${id}`)).toBeInTheDocument();
  }
  fireEvent.click(screen.getByTestId("view-tab-code"));
  expect(screen.getByTestId("view-tab-code")).toHaveAttribute("aria-selected", "true");
  expect(screen.getByTestId("code-editor-value")).toHaveTextContent("def add");
});
