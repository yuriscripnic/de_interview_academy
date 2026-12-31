import { Route, Routes } from "react-router-dom";

import { AppShell } from "./components/AppShell";
import { Interview as DeInterview } from "./de/pages/Interview";
import { Question as DeQuestion } from "./de/pages/Question";
import { Quiz as DeQuiz } from "./de/pages/Quiz";
import { Study as DeStudy } from "./de/pages/Study";
import { Tracks as DeTracks } from "./de/pages/Tracks";
import { Interview as DsaInterview } from "./dsa/pages/Interview";
import { Patterns as DsaPatterns } from "./dsa/pages/Patterns";
import { Playground as DsaPlayground } from "./dsa/pages/Playground";
import { Problem as DsaProblem } from "./dsa/pages/Problem";
import { Quiz as DsaQuiz } from "./dsa/pages/Quiz";
import { Dashboard } from "./pages/Dashboard";
import { LeetCodeBank } from "./pages/LeetCodeBank";
import { NotFound } from "./pages/NotFound";

export default function App() {
  return (
    <Routes>
      <Route element={<AppShell />}>
        <Route index element={<Dashboard />} />
        <Route path="dsa">
          <Route path="patterns" element={<DsaPatterns />} />
          <Route path="problems/:slug" element={<DsaProblem />} />
          <Route path="quiz" element={<DsaQuiz />} />
          <Route path="interview" element={<DsaInterview />} />
          <Route path="interview/:id" element={<DsaInterview />} />
          <Route path="playground" element={<DsaPlayground />} />
          <Route path="playground/:project" element={<DsaPlayground />} />
          <Route
            path="playground/:project/stages/:stage"
            element={<DsaPlayground />}
          />
        </Route>
        <Route path="de">
          <Route path="tracks" element={<DeTracks />} />
          <Route path="tracks/:track" element={<DeTracks />} />
          <Route path="questions/:slug" element={<DeQuestion />} />
          <Route path="study/:slug" element={<DeStudy />} />
          <Route path="quiz" element={<DeQuiz />} />
          <Route path="quiz/:bank" element={<DeQuiz />} />
          <Route path="interview" element={<DeInterview />} />
          <Route path="interview/:sessionId" element={<DeInterview />} />
        </Route>
        <Route path="leetcode" element={<LeetCodeBank />} />
        <Route path="leetcode/:slug" element={<LeetCodeBank />} />
        <Route path="*" element={<NotFound />} />
      </Route>
    </Routes>
  );
}
