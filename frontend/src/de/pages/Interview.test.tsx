import { fireEvent, screen, waitFor } from "@testing-library/react";
import { Route, Routes } from "react-router-dom";
import { afterEach, expect, test, vi } from "vitest";

import * as api from "../../api/client";
import { renderWithQuery } from "../../test/utils";
import { Interview } from "./Interview";

vi.mock("../../components/CodeEditor", () => ({
  CodeEditor: ({ value }: { value: string }) => (
    <div data-testid="code-editor-value">{value}</div>
  ),
}));

afterEach(() => {
  vi.restoreAllMocks();
});

const QUESTION = {
  slug: "sum-two",
  title: "Sum Two",
  statement: "Return the sum.",
  engine: "python",
  starter_code: "def add(a, b):\n    pass\n",
  difficulty: "beginner",
};

const SESSION = {
  session_id: 1,
  question: QUESTION,
  track: "python",
  difficulty: "beginner",
  time_limit_s: 2700,
  started_at: new Date().toISOString(),
  finished_at: null,
  status: "active",
  messages: [
    {
      id: 1,
      role: "assistant",
      content: "Walk me through your approach.",
      created_at: new Date().toISOString(),
    },
  ],
  report: null,
  verdict: null,
};

function mockApi() {
  vi.spyOn(api, "apiGet").mockImplementation(async (path: string) => {
    if (path === "/api/meta") {
      return { app_version: "0.1.0", tutor_enabled: false, tutor_provider: "none", tutor_model: "test" };
    }
    if (path === "/api/de/interview/sessions/1") return SESSION;
    throw new Error(`unexpected path ${path}`);
  });
  const post = vi.spyOn(api, "apiPost").mockImplementation(
    async (path: string, body: unknown) => {
      if (path === "/api/de/interview/sessions") {
        return {
          session_id: 1,
          question: QUESTION,
          track: (body as { track: string }).track,
          difficulty: (body as { difficulty: string }).difficulty,
          time_limit_s: (body as { time_limit_s: number }).time_limit_s,
          started_at: new Date().toISOString(),
          status: "active",
        };
      }
      if (path === "/api/de/interview/sessions/1/finish") {
        return { report: "Verdict: Solid\n\nClear approach.", verdict: "solid", status: "finished" };
      }
      throw new Error(`unexpected path ${path}`);
    },
  );
  return post;
}

test("starts an interview, shows workspace without hints, and finishes with a report", async () => {
  const post = mockApi();
  renderWithQuery(
    <Routes>
      <Route path="/de/interview" element={<Interview />} />
      <Route path="/de/interview/:sessionId" element={<Interview />} />
    </Routes>,
    "/de/interview",
  );
  expect(await screen.findByRole("button", { name: /start interview/i })).toBeInTheDocument();
  fireEvent.change(screen.getByLabelText("Track"), { target: { value: "python" } });
  fireEvent.change(screen.getByLabelText("Difficulty"), { target: { value: "beginner" } });
  fireEvent.click(screen.getByRole("button", { name: /start interview/i }));
  expect((await screen.findAllByText("Sum Two")).length).toBeGreaterThan(0);
  expect(post).toHaveBeenCalledWith("/api/de/interview/sessions", {
    track: "python",
    difficulty: "beginner",
    time_limit_s: 2700,
  });
  expect(screen.queryByText(/Hint 1/)).toBeNull();
  expect(screen.queryByRole("button", { name: /approach notes/i })).toBeNull();
  expect(screen.getByTestId("interview-timer")).toBeInTheDocument();

  fireEvent.click(screen.getByRole("button", { name: /finish interview/i }));
  expect(await screen.findByText(/Verdict: Solid/)).toBeInTheDocument();
  await waitFor(() =>
    expect(post).toHaveBeenCalledWith("/api/de/interview/sessions/1/finish", {
      code: "def add(a, b):\n    pass\n",
    }),
  );
});
