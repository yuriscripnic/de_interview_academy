import { useInterviewStream as useSharedInterviewStream } from "../../hooks/useInterviewStream";

export function useInterviewStream(sessionId: number | null) {
  return useSharedInterviewStream(sessionId, {
    basePath: "/api/de/interview",
    finishMode: "json",
  });
}
