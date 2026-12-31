import { fireEvent, screen, within } from "@testing-library/react";
import { Route, Routes } from "react-router-dom";
import { afterEach, expect, test, vi } from "vitest";

import * as api from "../../api/client";
import { renderWithQuery } from "../../test/utils";
import { Quiz } from "./Quiz";

afterEach(() => {
  vi.restoreAllMocks();
});

const BANK = {
  slug: "demo-bank",
  title: "Demo Bank",
  track: "python",
  description: "Demo questions.",
  items: [
    {
      id: "q1",
      prompt: "Which is true?",
      options: [
        { text: "Alpha", correct: true },
        { text: "Beta", correct: false },
      ],
      explanation: "Alpha is right.",
      multi: false,
      community_recall: true,
      source: {
        name: "databricks-certification-practice",
        ref: "file:1",
        url: "https://example.com/ref",
        attribution: "Community-recalled practice question.",
      },
    },
    {
      id: "q2",
      prompt: "Select both.",
      options: [
        { text: "Gamma", correct: true },
        { text: "Delta", correct: false },
        { text: "Epsilon", correct: true },
      ],
      explanation: "Gamma and Epsilon.",
      multi: true,
      community_recall: false,
      source: null,
    },
  ],
};

function mockApi() {
  vi.spyOn(api, "apiGet").mockImplementation(async (path: string) => {
    if (path === "/api/de/quizzes") {
      return [
        {
          slug: "demo-bank",
          title: "Demo Bank",
          track: "python",
          description: "Demo questions.",
          item_count: 2,
        },
      ];
    }
    if (path === "/api/de/quizzes/demo-bank") return BANK;
    throw new Error(`unexpected path ${path}`);
  });
}

function renderQuiz(path: string) {
  return renderWithQuery(
    <Routes>
      <Route path="/de/quiz" element={<Quiz />} />
      <Route path="/de/quiz/:bank" element={<Quiz />} />
    </Routes>,
    path,
  );
}

test("lists quiz banks with links", async () => {
  mockApi();
  renderQuiz("/de/quiz");
  expect(await screen.findByText("Demo Bank")).toBeInTheDocument();
  expect(screen.getByRole("link", { name: /Demo Bank/ })).toHaveAttribute(
    "href",
    "/de/quiz/demo-bank",
  );
});

test("single answer shows explanation and highlights; multi requires check answer", async () => {
  mockApi();
  renderQuiz("/de/quiz/demo-bank");
  const q1 = await screen.findByTestId("quiz-item-q1");
  expect(within(q1).getByText("Community recall")).toBeInTheDocument();
  expect(within(q1).getByRole("link", { name: /source/i })).toHaveAttribute(
    "href",
    "https://example.com/ref",
  );
  fireEvent.click(within(q1).getByRole("button", { name: /Beta/ }));
  expect(within(q1).getByText("Alpha is right.")).toBeInTheDocument();
  expect(within(q1).getAllByText(/Incorrect/).length).toBeGreaterThan(0);
  expect(within(q1).getAllByText(/^Correct$/).length).toBeGreaterThan(0);

  const q2 = screen.getByTestId("quiz-item-q2");
  expect(within(q2).queryByText("Gamma and Epsilon.")).toBeNull();
  fireEvent.click(within(q2).getByRole("checkbox", { name: /Gamma/ }));
  fireEvent.click(within(q2).getByRole("checkbox", { name: /Epsilon/ }));
  expect(within(q2).queryByText("Gamma and Epsilon.")).toBeNull();
  fireEvent.click(within(q2).getByRole("button", { name: /check answer/i }));
  expect(within(q2).getByText("Gamma and Epsilon.")).toBeInTheDocument();
  expect(within(q2).getAllByText(/^Correct$/).length).toBeGreaterThan(0);
});

test("renders markdown in option text and explanations", async () => {
  vi.spyOn(api, "apiGet").mockImplementation(async (path: string) => {
    if (path === "/api/de/quizzes/demo-bank") {
      return {
        slug: "demo-bank",
        title: "Demo Bank",
        track: "concepts",
        description: "Markdown quiz",
        items: [
          {
            id: "md",
            prompt: "Pick the **best** answer",
            options: [
              { text: "Run `OPTIMIZE` with **care**", correct: true },
              { text: "Other", correct: false },
            ],
            explanation: "Use `OPTIMIZE`:\n\n- first reason\n- second reason",
            multi: false,
            community_recall: false,
            source: null,
          },
        ],
      };
    }
    throw new Error(`unexpected path ${path}`);
  });
  renderQuiz("/de/quiz/demo-bank");
  const item = await screen.findByTestId("quiz-item-md");
  fireEvent.click(within(item).getByRole("button", { name: /Run/ }));
  expect(within(item).queryByText(/`OPTIMIZE`/)).toBeNull();
  const codeNodes = within(item).getAllByText("OPTIMIZE");
  expect(codeNodes.length).toBeGreaterThan(0);
  expect(codeNodes.every((node) => node.tagName === "CODE")).toBe(true);
  expect(within(item).getByText("care").tagName).toBe("STRONG");
  expect(within(item).getByText("first reason")).toBeInTheDocument();
  expect(within(item).getByText("second reason")).toBeInTheDocument();
});
