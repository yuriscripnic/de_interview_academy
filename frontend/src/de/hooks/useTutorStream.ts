import { useTutorStream as useSharedTutorStream } from "../../hooks/useTutorStream";

export type {
  TutorChatMessage,
  TutorSendOptions,
} from "../../hooks/useTutorStream";

export function useTutorStream(questionSlug: string) {
  const url = `/api/de/questions/${questionSlug}/messages`;
  return useSharedTutorStream({
    chatUrl: url,
    clearUrl: url,
    buildBody: (message, code, options) => ({
      message,
      code,
      mode: options.mode ?? "chat",
      attempt_id: options.attemptId ?? null,
    }),
  });
}
