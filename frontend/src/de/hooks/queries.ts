import {
  useMutation,
  useQuery,
  useQueryClient,
} from "@tanstack/react-query";

import * as api from "../../api/client";
import type {
  Approach,
  ConceptReveal,
  ConceptReview,
  Dashboard,
  Hint,
  InterviewReport,
  DeInterviewSession,
  InterviewStart,
  LeetCodeDetail,
  LeetCodeFilters,
  LeetCodeList,
  Meta,
  Profile,
  QuestionDetail,
  QuizBank,
  QuizBankSummary,
  DeRunResponse,
  TrackDetail,
  TrackSummary,
} from "../../api/types";

export function useMeta() {
  return useQuery({
    queryKey: ["meta"],
    queryFn: () => api.apiGet<Meta>("/api/meta"),
  });
}

export function useProfile() {
  return useQuery({
    queryKey: ["profile"],
    queryFn: () => api.apiGet<Profile>("/api/de/profile"),
  });
}

export function useDashboard() {
  return useQuery({
    queryKey: ["dashboard"],
    queryFn: () => api.apiGet<Dashboard>("/api/de/dashboard"),
  });
}

export function useTracks() {
  return useQuery({
    queryKey: ["tracks"],
    queryFn: () => api.apiGet<TrackSummary[]>("/api/de/tracks"),
  });
}

export function useTrack(track: string) {
  return useQuery({
    queryKey: ["track", track],
    queryFn: () => api.apiGet<TrackDetail>(`/api/de/tracks/${track}`),
    enabled: Boolean(track),
  });
}

export function useQuestion(slug: string) {
  return useQuery({
    queryKey: ["question", slug],
    queryFn: () => api.apiGet<QuestionDetail>(`/api/de/questions/${slug}`),
    enabled: Boolean(slug),
  });
}

export function useRunQuestion(slug: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ code, mode }: { code: string; mode: "run" | "submit" }) =>
      api.apiPost<DeRunResponse>(`/api/de/questions/${slug}/run`, { code, mode }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["question", slug] });
      queryClient.invalidateQueries({ queryKey: ["dashboard"] });
      queryClient.invalidateQueries({ queryKey: ["profile"] });
      queryClient.invalidateQueries({ queryKey: ["tracks"] });
    },
  });
}

export function useSaveQuestionCode(slug: string) {
  return useMutation({
    mutationFn: (code: string) =>
      api.apiPut<void>(`/api/de/questions/${slug}/code`, { code }),
  });
}

export function useRevealHint(slug: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (level: number) =>
      api.apiPost<Hint>(`/api/de/questions/${slug}/hints/${level}`, {}),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["question", slug] });
      queryClient.invalidateQueries({ queryKey: ["dashboard"] });
      queryClient.invalidateQueries({ queryKey: ["profile"] });
    },
  });
}

export function useClassifyMistake(slug: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({
      attemptId,
      type,
      note,
    }: {
      attemptId: number;
      type: string;
      note?: string;
    }) =>
      api.apiPost(`/api/de/questions/${slug}/mistakes`, {
        attempt_id: attemptId,
        type,
        note,
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["question", slug] });
    },
  });
}

export function useApproach(slug: string, enabled = true) {
  return useQuery({
    queryKey: ["approach", slug],
    queryFn: () => api.apiGet<Approach>(`/api/de/questions/${slug}/approach`),
    enabled: Boolean(slug) && enabled,
  });
}

export function useRevealConcept(slug: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: () =>
      api.apiPost<ConceptReveal>(`/api/de/questions/${slug}/concept/reveal`, {}),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["question", slug] });
      queryClient.invalidateQueries({ queryKey: ["dashboard"] });
      queryClient.invalidateQueries({ queryKey: ["profile"] });
    },
  });
}

export function useRateConcept(slug: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (rating: "got-it" | "needs-review") =>
      api.apiPost<ConceptReview>(`/api/de/questions/${slug}/concept/rate`, {
        rating,
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["question", slug] });
      queryClient.invalidateQueries({ queryKey: ["dashboard"] });
      queryClient.invalidateQueries({ queryKey: ["profile"] });
    },
  });
}

export function useQuizBanks() {
  return useQuery({
    queryKey: ["quiz-banks"],
    queryFn: () => api.apiGet<QuizBankSummary[]>("/api/de/quizzes"),
  });
}

export function useQuizBank(slug: string) {
  return useQuery({
    queryKey: ["quiz-bank", slug],
    queryFn: () => api.apiGet<QuizBank>(`/api/de/quizzes/${slug}`),
    enabled: Boolean(slug),
  });
}

export interface InterviewStartRequest {
  track?: string;
  difficulty?: string;
  time_limit_s?: number;
}

export function useStartInterview() {
  return useMutation({
    mutationFn: (request: InterviewStartRequest) =>
      api.apiPost<InterviewStart>("/api/de/interview/sessions", request),
  });
}

export function useInterviewSession(id: number | null) {
  return useQuery({
    queryKey: ["interview-session", id],
    queryFn: () => api.apiGet<DeInterviewSession>(`/api/de/interview/sessions/${id}`),
    enabled: id !== null,
  });
}

export function useFinishInterview(sessionId: number | null) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (code: string) =>
      api.apiPost<InterviewReport>(
        `/api/de/interview/sessions/${sessionId}/finish`,
        { code },
      ),
    onSuccess: () => {
      queryClient.invalidateQueries({
        queryKey: ["interview-session", sessionId],
      });
    },
  });
}

export function useLeetCodeQuestions(filters: LeetCodeFilters) {
  const params = new URLSearchParams();
  if (filters.q) params.set("q", filters.q);
  if (filters.difficulty) params.set("difficulty", filters.difficulty);
  if (filters.tag) params.set("tag", filters.tag);
  if (filters.plan) params.set("plan", filters.plan);
  if (filters.status) params.set("status", filters.status);
  if (filters.has_statement !== undefined) {
    params.set("has_statement", String(filters.has_statement));
  }
  if (filters.limit !== undefined) params.set("limit", String(filters.limit));
  if (filters.offset !== undefined) params.set("offset", String(filters.offset));
  const query = params.toString();
  const path = `/api/leetcode/questions${query ? `?${query}` : ""}`;
  return useQuery({
    queryKey: ["leetcode-questions", path],
    queryFn: () => api.apiGet<LeetCodeList>(path),
  });
}

export function useLeetCodeQuestion(slug: string) {
  return useQuery({
    queryKey: ["leetcode-question", slug],
    queryFn: () => api.apiGet<LeetCodeDetail>(`/api/leetcode/questions/${slug}`),
    enabled: Boolean(slug),
  });
}
