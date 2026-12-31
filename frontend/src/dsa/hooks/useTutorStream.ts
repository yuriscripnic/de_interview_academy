import { useTutorStream as useSharedTutorStream } from "../../hooks/useTutorStream";

export type {
  TutorChatMessage,
  TutorSendOptions,
} from "../../hooks/useTutorStream";

export function useTutorStream(problemSlug: string) {
  return useSharedTutorStream({
    chatUrl: "/api/dsa/tutor/chat",
    clearUrl: `/api/dsa/tutor/${problemSlug}/messages`,
    buildBody: (message, code, options) => ({
      problem_slug: problemSlug,
      message,
      code,
      mode: options.mode ?? "chat",
      attempt_id: options.attemptId ?? null,
    }),
  });
}
