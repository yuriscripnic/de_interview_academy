import { fireEvent, screen, waitFor } from "@testing-library/react";
import { Route, Routes } from "react-router-dom";
import { afterEach, expect, test, vi } from "vitest";

import * as api from "../../api/client";
import { renderWithQuery } from "../../test/utils";
import { Study } from "./Study";

afterEach(() => {
  vi.restoreAllMocks();
});

const REVIEW = {
  question_slug: "idempotency",
  reveal_count: 1,
  first_revealed_at: "2026-12-28T10:00:00Z",
  last_revealed_at: "2026-12-28T10:00:00Z",
  rating: null,
};

test("reveals the answer and persists a self-rating", async () => {
  vi.spyOn(api, "apiGet").mockImplementation(async (path: string) => {
    if (path === "/api/meta") {
      return { app_version: "0.1.0", tutor_enabled: false, tutor_provider: "none", tutor_model: "test" };
    }
    if (path === "/api/de/questions/idempotency") {
      return {
        slug: "idempotency",
        title: "Idempotency",
        track: "python",
        topic: "basics",
        type: "conceptual",
        difficulty: "intermediate",
        estimated_minutes: 4,
        tags: ["delivery"],
        source: null,
        statement: "Explain idempotency.",
        engine: null,
        function_name: null,
        parameters: [],
        return_type: null,
        time_complexity: null,
        space_complexity: null,
        starter_code: null,
        hints_revealed: [],
        progress: {
          question_slug: "idempotency",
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
  const post = vi.spyOn(api, "apiPost").mockImplementation(
    async (path: string, body: unknown) => {
      if (path === "/api/de/questions/idempotency/concept/reveal") {
        return { answer: "Duplicates are safe.", review: REVIEW };
      }
      if (path === "/api/de/questions/idempotency/concept/rate") {
        return { ...REVIEW, rating: (body as { rating: string }).rating };
      }
      throw new Error(`unexpected path ${path}`);
    },
  );
  renderWithQuery(
    <Routes>
      <Route path="/de/study/:slug" element={<Study />} />
    </Routes>,
    "/de/study/idempotency",
  );
  expect(await screen.findByText("Explain idempotency.")).toBeInTheDocument();
  expect(screen.queryByText("Duplicates are safe.")).toBeNull();
  fireEvent.click(screen.getByRole("button", { name: /reveal model answer/i }));
  expect(await screen.findByText("Duplicates are safe.")).toBeInTheDocument();
  fireEvent.click(screen.getByRole("button", { name: "Got it" }));
  await waitFor(() =>
    expect(post).toHaveBeenCalledWith(
      "/api/de/questions/idempotency/concept/rate",
      { rating: "got-it" },
    ),
  );
  expect(await screen.findByTestId("persisted-rating")).toHaveTextContent(
    "Got it",
  );
  expect(screen.queryByRole("button", { name: /run visible tests/i })).toBeNull();
});
