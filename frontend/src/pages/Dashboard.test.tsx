import { screen } from "@testing-library/react";
import { expect, test, vi } from "vitest";

import * as api from "../api/client";
import { renderWithQuery } from "../test/utils";
import { Dashboard } from "./Dashboard";

const DSA_DASHBOARD = {
  profile: {
    total_xp: 250,
    level: 2,
    xp_into_level: 0,
    xp_for_next: 750,
    current_streak: 3,
    longest_streak: 5,
    solved_count: 2,
    mastered_count: 1,
  },
  patterns: [
    {
      slug: "arrays-hash-maps",
      title: "Arrays & Hash Maps",
      description: "Hash maps",
      notes: [],
      recognition_signals: [],
      use_when: [],
      avoid_when: [],
      typical_complexity: "O(n)",
      common_mistakes: [],
      order: 1,
      total_problems: 8,
      mastered: 1,
      solved_with_hints: 0,
      in_progress: 1,
      average_hint_level: 0.5,
    },
  ],
  recent_attempts: [
    {
      id: 1,
      problem_slug: "pair-sum-indices",
      problem_title: "Pair Sum Indices",
      mode: "run",
      status: "failed",
      passed: 0,
      total: 2,
      created_at: "2026-12-28T06:32:48Z",
    },
  ],
  continue_problem: "pair-sum-indices",
  weakest_pattern: null,
};

const DE_DASHBOARD = {
  profile: {
    total_xp: 500,
    level: 3,
    xp_into_level: 0,
    xp_for_next: 1500,
    current_streak: 4,
    longest_streak: 6,
    solved_count: 3,
    mastered_count: 2,
  },
  tracks: [
    {
      slug: "python",
      title: "Python",
      description: "Data-heavy Python",
      order: 1,
      topics: [{ slug: "basics", title: "Basics", description: "Basics", question_count: 2 }],
      total_questions: 2,
      mastered: 1,
      solved_with_hints: 0,
      in_progress: 1,
    },
  ],
  continue_question: {
    slug: "sum-two",
    title: "Sum Two",
    track: "python",
    type: "coding",
    last_attempt_at: "2026-12-29T06:32:48Z",
  },
  recent_activity: [
    {
      id: 2,
      question_slug: "sum-two",
      question_title: "Sum Two",
      mode: "run",
      status: "passed",
      passed: 2,
      total: 2,
      created_at: "2026-12-29T06:32:48Z",
    },
  ],
  concept_reviews: { total: 2, got_it: 1, needs_review: 1 },
};

test("renders both DSA and DE sections with combined recent activity", async () => {
  vi.spyOn(api, "apiGet").mockImplementation(async (path: string) => {
    if (path === "/api/dsa/dashboard") return DSA_DASHBOARD;
    if (path === "/api/de/dashboard") return DE_DASHBOARD;
    throw new Error(`unexpected path ${path}`);
  });
  renderWithQuery(<Dashboard />);

  const dsa = await screen.findByTestId("dsa-section");
  expect(dsa).toHaveTextContent("DSA Academy");
  expect(dsa).toHaveTextContent("Arrays & Hash Maps");
  expect(dsa).toHaveTextContent("3-day streak");
  const de = screen.getByTestId("de-section");
  expect(de).toHaveTextContent("DE Academy");
  expect(de).toHaveTextContent("Python");
  expect(de).toHaveTextContent(/1 got it/);
  expect(de).toHaveTextContent(/1 needs review/);
  const recent = screen.getByTestId("combined-recent-activity");
  expect(recent).toHaveTextContent("Sum Two");
  expect(recent).toHaveTextContent("Pair Sum Indices");
  expect(screen.getByRole("link", { name: "Sum Two" })).toHaveAttribute(
    "href",
    "/de/questions/sum-two",
  );
});
