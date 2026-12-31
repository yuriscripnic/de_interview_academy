import { cleanup, render, screen } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { afterEach, expect, test } from "vitest";

import { installMatchMedia } from "../test/media";
import { AppShell } from "./AppShell";

afterEach(() => {
  cleanup();
  delete (window as { matchMedia?: unknown }).matchMedia;
});

function renderShell(path = "/") {
  return render(
    <MemoryRouter initialEntries={[path]}>
      <Routes>
        <Route element={<AppShell />}>
          <Route index element={<p>Dashboard content</p>} />
          <Route path="dsa/patterns" element={<p>Patterns content</p>} />
          <Route path="de/tracks" element={<p>Tracks content</p>} />
        </Route>
      </Routes>
    </MemoryRouter>,
  );
}

test("desktop layout shows unified primary navigation", () => {
  renderShell();
  expect(screen.getByText("DE Interview Academy")).toBeInTheDocument();
  expect(screen.getByText("Dashboard content")).toBeInTheDocument();
  const navs = screen.getAllByRole("navigation", { name: "Primary" });
  expect(navs).toHaveLength(1);
  for (const label of ["Dashboard", "DSA", "DE", "Bank"]) {
    expect(screen.getByRole("link", { name: label })).toHaveAttribute(
      "href",
      expect.any(String),
    );
  }
});

test("DSA section shows DSA sub-navigation", () => {
  renderShell("/dsa/patterns");
  expect(screen.getByText("Patterns content")).toBeInTheDocument();
  const nav = screen.getByRole("navigation", { name: "DSA sections" });
  for (const label of ["Patterns", "Quiz", "Interview", "Playground"]) {
    expect(nav).toHaveTextContent(label);
  }
});

test("DE section shows DE sub-navigation", () => {
  renderShell("/de/tracks");
  expect(screen.getByText("Tracks content")).toBeInTheDocument();
  const nav = screen.getByRole("navigation", { name: "DE sections" });
  for (const label of ["Tracks", "Quiz", "Interview"]) {
    expect(nav).toHaveTextContent(label);
  }
  expect(nav).not.toHaveTextContent("Playground");
});

test("phone layout moves primary navigation to a bottom bar", () => {
  installMatchMedia((query) => query.includes("max-width: 767px"));
  renderShell();
  const nav = screen.getByRole("navigation", { name: "Primary" });
  expect(nav.className).toContain("fixed");
  for (const label of ["Dashboard", "DSA", "DE", "Bank"]) {
    expect(screen.getByRole("link", { name: label })).toHaveAttribute(
      "href",
      expect.any(String),
    );
  }
});
