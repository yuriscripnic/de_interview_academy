import { Link, Outlet, useLocation } from "react-router-dom";

import { useMediaQuery } from "../hooks/useMediaQuery";

interface NavItem {
  to: string;
  label: string;
  match: string;
}

const PRIMARY_NAV: NavItem[] = [
  { to: "/", label: "Dashboard", match: "/" },
  { to: "/dsa/patterns", label: "DSA", match: "/dsa" },
  { to: "/de/tracks", label: "DE", match: "/de" },
  { to: "/leetcode", label: "Bank", match: "/leetcode" },
];

const SECTION_NAV: Record<"dsa" | "de", NavItem[]> = {
  dsa: [
    { to: "/dsa/patterns", label: "Patterns", match: "/dsa/patterns" },
    { to: "/dsa/quiz", label: "Quiz", match: "/dsa/quiz" },
    { to: "/dsa/interview", label: "Interview", match: "/dsa/interview" },
    { to: "/dsa/playground", label: "Playground", match: "/dsa/playground" },
  ],
  de: [
    { to: "/de/tracks", label: "Tracks", match: "/de/tracks" },
    { to: "/de/quiz", label: "Quiz", match: "/de/quiz" },
    { to: "/de/interview", label: "Interview", match: "/de/interview" },
  ],
};

function isActive(item: NavItem, pathname: string): boolean {
  if (item.match === "/") {
    return pathname === "/";
  }
  return pathname === item.match || pathname.startsWith(`${item.match}/`);
}

export function AppShell() {
  const isPhone = useMediaQuery("(max-width: 767px)");
  const location = useLocation();
  const section = location.pathname.startsWith("/dsa")
    ? "dsa"
    : location.pathname.startsWith("/de")
      ? "de"
      : null;
  const sectionItems = section ? SECTION_NAV[section] : [];

  return (
    <div className="flex min-h-screen flex-col bg-ink text-parchment">
      <header className="safe-top border-b border-white/10 bg-panel/80 backdrop-blur">
        <div
          className={`mx-auto flex max-w-6xl items-center justify-between px-4 py-3 md:px-6 md:py-4 ${
            isPhone ? "" : "gap-4"
          }`}
        >
          <Link to="/" className="text-lg font-semibold tracking-wide text-gold">
            DE Interview Academy
          </Link>
          {isPhone ? null : (
            <nav aria-label="Primary" className="flex gap-5 text-sm text-muted">
              {PRIMARY_NAV.map((item) => (
                <Link
                  key={item.to}
                  to={item.to}
                  className={isActive(item, location.pathname) ? "text-gold" : "hover:text-parchment"}
                >
                  {item.label}
                </Link>
              ))}
            </nav>
          )}
        </div>
        {section ? (
          <nav
            aria-label={`${section.toUpperCase()} sections`}
            className="mx-auto flex max-w-6xl gap-4 overflow-x-auto border-t border-white/5 px-4 py-2 text-sm text-muted md:px-6"
          >
            {sectionItems.map((item) => (
              <Link
                key={item.to}
                to={item.to}
                className={isActive(item, location.pathname) ? "text-gold" : "hover:text-parchment"}
              >
                {item.label}
              </Link>
            ))}
          </nav>
        ) : null}
      </header>
      <main
        className={`mx-auto w-full max-w-6xl flex-1 px-4 pt-4 md:px-6 md:pt-8 ${
          isPhone ? "pb-24" : "pb-4 md:pb-8"
        }`}
      >
        <Outlet />
      </main>
      {isPhone ? (
        <nav
          aria-label="Primary"
          className="fixed inset-x-0 bottom-0 z-40 border-t border-white/10 bg-panel/95 backdrop-blur md:hidden"
        >
          <div className="safe-bottom grid grid-cols-4">
            {PRIMARY_NAV.map((item) => (
              <Link
                key={item.to}
                to={item.to}
                className={`touch-target-y flex min-h-14 items-center justify-center px-1 text-center text-xs ${
                  isActive(item, location.pathname) ? "text-gold" : "text-muted"
                }`}
              >
                {item.label}
              </Link>
            ))}
          </div>
        </nav>
      ) : null}
    </div>
  );
}
