import { fireEvent, screen, within } from "@testing-library/react";
import { Route, Routes } from "react-router-dom";
import { expect, test, vi } from "vitest";

import * as api from "../../api/client";
import { renderWithQuery } from "../../test/utils";
import { Tracks } from "./Tracks";

function mockApi() {
  vi.spyOn(api, "apiGet").mockImplementation(async (path: string) => {
    if (path === "/api/de/tracks") {
      return [
        {
          slug: "python",
          title: "Python",
          description: "Data-heavy Python",
          order: 1,
          topics: [
            { slug: "basics", title: "Basics", description: "Core basics", question_count: 2 },
          ],
          total_questions: 2,
          mastered: 0,
          solved_with_hints: 0,
          in_progress: 0,
        },
      ];
    }
    if (path === "/api/de/tracks/python") {
      return {
        slug: "python",
        title: "Python",
        description: "Data-heavy Python",
        order: 1,
        topics: [
          { slug: "basics", title: "Basics", description: "Core basics", question_count: 2 },
        ],
        questions: [
          {
            slug: "sum-two",
            title: "Sum Two",
            type: "coding",
            engine: "python",
            difficulty: "beginner",
            topic: "basics",
            estimated_minutes: 5,
            mastery_state: "unseen",
            has_source: false,
          },
          {
            slug: "idempotency",
            title: "Idempotency",
            type: "conceptual",
            engine: null,
            difficulty: "intermediate",
            topic: "basics",
            estimated_minutes: 4,
            mastery_state: "unseen",
            has_source: false,
          },
        ],
      };
    }
    throw new Error(`unexpected path ${path}`);
  });
}

function renderTracks(path: string) {
  return renderWithQuery(
    <Routes>
      <Route path="/de/tracks" element={<Tracks />} />
      <Route path="/de/tracks/:track" element={<Tracks />} />
    </Routes>,
    path,
  );
}

test("renders tracks and clicking a track shows coding and conceptual links", async () => {
  mockApi();
  renderTracks("/de/tracks");
  const card = await screen.findByTestId("track-card-python");
  expect(within(card).getByText("Python")).toBeInTheDocument();
  fireEvent.click(card);
  expect(await screen.findByText("Sum Two")).toBeInTheDocument();
  expect(screen.getByRole("link", { name: /Sum Two/ })).toHaveAttribute(
    "href",
    "/de/questions/sum-two",
  );
  expect(screen.getByRole("link", { name: /Idempotency/ })).toHaveAttribute(
    "href",
    "/de/study/idempotency",
  );
  expect(screen.getByText("Core basics")).toBeInTheDocument();
});
