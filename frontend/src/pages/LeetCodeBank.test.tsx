import { fireEvent, screen, waitFor } from "@testing-library/react";
import { Route, Routes } from "react-router-dom";
import { afterEach, expect, test, vi } from "vitest";

import * as api from "../api/client";
import { renderWithQuery } from "../test/utils";
import { LeetCodeBank } from "./LeetCodeBank";

afterEach(() => {
  vi.restoreAllMocks();
});

const ITEM = {
  slug: "combine-two-tables",
  frontend_id: 175,
  title: "Combine Two Tables",
  difficulty: "easy",
  tags: [
    { name: "Database", slug: "database" },
    { name: "Pandas", slug: "pandas" },
  ],
  ac_rate: 76.4,
  paid_only: false,
  study_plans: ["top-sql-50"],
  user_status: "ac",
  has_statement: true,
  source_url: "https://leetcode.com/problems/combine-two-tables/",
};

function renderBank(path: string) {
  return renderWithQuery(
    <Routes>
      <Route path="/leetcode" element={<LeetCodeBank />} />
      <Route path="/leetcode/:slug" element={<LeetCodeBank />} />
    </Routes>,
    path,
  );
}

test("renders list rows with metadata", async () => {
  vi.spyOn(api, "apiGet").mockResolvedValue({
    total: 1,
    items: [ITEM],
    attribution: "Fetched from LeetCode for personal study use; not original content.",
  });
  renderBank("/leetcode");
  const row = await screen.findByTestId("leetcode-row-combine-two-tables");
  expect(row).toHaveTextContent("175");
  expect(row).toHaveTextContent("Combine Two Tables");
  expect(row).toHaveTextContent("easy");
  expect(row).toHaveTextContent("Database");
  expect(row).toHaveTextContent("76.4%");
  expect(row).toHaveTextContent("ac");
  expect(row).toHaveTextContent("Statement");
  expect(screen.getByRole("link", { name: /Combine Two Tables/ })).toHaveAttribute(
    "href",
    "/leetcode/combine-two-tables",
  );
});

test("changing filters refetches with query params", async () => {
  const get = vi.spyOn(api, "apiGet").mockResolvedValue({
    total: 0,
    items: [],
    attribution: "attribution",
  });
  renderBank("/leetcode");
  await waitFor(() =>
    expect(get).toHaveBeenCalledWith("/api/leetcode/questions"),
  );
  fireEvent.change(screen.getByLabelText("Difficulty"), {
    target: { value: "medium" },
  });
  await waitFor(() =>
    expect(get).toHaveBeenCalledWith(
      "/api/leetcode/questions?difficulty=medium",
    ),
  );
  fireEvent.change(screen.getByLabelText("Difficulty"), {
    target: { value: "any" },
  });
  fireEvent.change(screen.getByLabelText("Status"), {
    target: { value: "todo" },
  });
  await waitFor(() =>
    expect(get).toHaveBeenCalledWith("/api/leetcode/questions?status=todo"),
  );
  fireEvent.change(screen.getByLabelText("Status"), { target: { value: "any" } });
  fireEvent.change(screen.getByLabelText("Study plan"), {
    target: { value: "top-sql-50" },
  });
  await waitFor(() =>
    expect(get).toHaveBeenCalledWith("/api/leetcode/questions?plan=top-sql-50"),
  );
});

test("detail renders statement markdown, examples, attribution and outbound link", async () => {
  vi.spyOn(api, "apiGet").mockResolvedValue({
    ...ITEM,
    statement_markdown: "## Problem\n\nSelect names from the Person table.",
    example_testcases: "Person table:\n+----+",
    fetched_at: "2026-12-28T10:00:00Z",
  });
  renderBank("/leetcode/combine-two-tables");
  expect(await screen.findByText("Select names from the Person table.")).toBeInTheDocument();
  expect(screen.getByRole("heading", { name: "Problem" })).toBeInTheDocument();
  expect(screen.getByTestId("leetcode-examples")).toHaveTextContent("Person table:");
  expect(
    screen.getByText(/Fetched from LeetCode for personal study use/),
  ).toBeInTheDocument();
  const outbound = screen.getByRole("link", { name: /Open on LeetCode/i });
  expect(outbound).toHaveAttribute(
    "href",
    "https://leetcode.com/problems/combine-two-tables/",
  );
  expect(screen.getByRole("link", { name: /LeetCode Bank/ })).toHaveAttribute(
    "href",
    "/leetcode",
  );
});

test("premium detail without statement shows notice and outbound link", async () => {
  vi.spyOn(api, "apiGet").mockResolvedValue({
    ...ITEM,
    slug: "premium-problem",
    title: "Premium Problem",
    paid_only: true,
    has_statement: false,
    statement_markdown: null,
    example_testcases: null,
    fetched_at: "2026-12-28T10:00:00Z",
  });
  renderBank("/leetcode/premium-problem");
  expect(
    await screen.findByText(
      "No statement fetched (premium or not fetched). Open on LeetCode.",
    ),
  ).toBeInTheDocument();
  expect(screen.getByRole("link", { name: /Open on LeetCode/i })).toHaveAttribute(
    "href",
    "https://leetcode.com/problems/premium-problem/",
  );
  expect(screen.queryByTestId("leetcode-statement")).toBeNull();
});

test("empty bank shows the fetch hint", async () => {
  vi.spyOn(api, "apiGet").mockResolvedValue({
    total: 0,
    items: [],
    attribution: "attribution",
  });
  renderBank("/leetcode");
  expect(
    await screen.findByText(/No LeetCode questions fetched yet/),
  ).toBeInTheDocument();
  expect(screen.getByText(/make import-leetcode/)).toBeInTheDocument();
});

test("shows the total and pages through results beyond the first 100", async () => {
  const makeItems = (start: number, count: number) =>
    Array.from({ length: count }, (_, index) => ({
      ...ITEM,
      slug: `problem-${start + index}`,
      frontend_id: start + index + 1,
      title: `Problem ${start + index}`,
    }));
  const get = vi.spyOn(api, "apiGet").mockImplementation(async (path: string) => {
    if (path === "/api/leetcode/questions") {
      return { total: 250, items: makeItems(0, 100), attribution: "attribution" };
    }
    if (path === "/api/leetcode/questions?offset=100") {
      return { total: 250, items: makeItems(100, 100), attribution: "attribution" };
    }
    throw new Error(`unexpected path ${path}`);
  });
  renderBank("/leetcode");
  expect(await screen.findByTestId("leetcode-count")).toHaveTextContent(
    "Showing 1–100 of 250",
  );
  fireEvent.click(screen.getByRole("button", { name: /next/i }));
  await waitFor(() =>
    expect(get).toHaveBeenCalledWith("/api/leetcode/questions?offset=100"),
  );
  expect(await screen.findByTestId("leetcode-count")).toHaveTextContent(
    "Showing 101–200 of 250",
  );
  fireEvent.click(screen.getByRole("button", { name: /previous/i }));
  await waitFor(() =>
    expect(get).toHaveBeenCalledWith("/api/leetcode/questions?offset=0"),
  );
});
