import {
  useMutation,
  useQuery,
  useQueryClient,
} from "@tanstack/react-query";

import * as api from "../../api/client";
import type {
  Config,
  DashboardData,
  Hint,
  InterviewDifficulty,
  DsaInterviewSession,
  InterviewSessionSummary,
  LeetCodeDetail,
  LeetCodeFilters,
  LeetCodeList,
  PatternSummary,
  ProblemDetail,
  ProblemSummary,
  Profile,
  QuizQuestion,
  DsaRunResponse,
} from "../../api/types";

export function useConfig() {
  return useQuery({
    queryKey: ["config"],
    queryFn: () => api.apiGet<Config>("/api/config"),
  });
}

export function useProfile() {
  return useQuery({
    queryKey: ["profile"],
    queryFn: () => api.apiGet<Profile>("/api/dsa/profile"),
  });
}

export function useDashboard() {
  return useQuery({
    queryKey: ["dashboard"],
    queryFn: () => api.apiGet<DashboardData>("/api/dsa/dashboard"),
  });
}

export function usePatterns() {
  return useQuery({
    queryKey: ["patterns"],
    queryFn: () => api.apiGet<PatternSummary[]>("/api/dsa/patterns"),
  });
}

export function useProblems(pattern?: string) {
  const suffix = pattern ? `?pattern=${encodeURIComponent(pattern)}` : "";
  return useQuery({
    queryKey: ["problems", pattern ?? "all"],
    queryFn: () => api.apiGet<ProblemSummary[]>(`/api/dsa/problems${suffix}`),
  });
}

export function useProblem(slug: string) {
  return useQuery({
    queryKey: ["problem", slug],
    queryFn: () => api.apiGet<ProblemDetail>(`/api/dsa/problems/${slug}`),
    enabled: Boolean(slug),
  });
}

export function useQuiz() {
  return useQuery({
    queryKey: ["quiz"],
    queryFn: () => api.apiGet<QuizQuestion[]>("/api/dsa/quiz"),
  });
}

export function useRevealHint(slug: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (level: number) =>
      api.apiPost<Hint>(`/api/dsa/problems/${slug}/hints/${level}`, {}),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["problem", slug] });
      queryClient.invalidateQueries({ queryKey: ["dashboard"] });
      queryClient.invalidateQueries({ queryKey: ["profile"] });
    },
  });
}

export function useRunProblem(slug: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ code, mode }: { code: string; mode: "run" | "submit" }) =>
      api.apiPost<DsaRunResponse>(`/api/dsa/problems/${slug}/run`, { code, mode }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["problem", slug] });
      queryClient.invalidateQueries({ queryKey: ["dashboard"] });
      queryClient.invalidateQueries({ queryKey: ["profile"] });
      queryClient.invalidateQueries({ queryKey: ["patterns"] });
    },
  });
}

export function useSaveProblemCode(slug: string) {
  return useMutation({
    mutationFn: (code: string) =>
      api.apiPut<void>(`/api/dsa/problems/${slug}/code`, { code }),
  });
}

export function useAddMistake(slug: string) {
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
      api.apiPost(`/api/dsa/problems/${slug}/mistakes`, {
        attempt_id: attemptId,
        type,
        note,
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["problem", slug] });
    },
  });
}

export function useInterviewSessions() {
  return useQuery({
    queryKey: ["interview-sessions"],
    queryFn: () =>
      api.apiGet<InterviewSessionSummary[]>("/api/dsa/interview/sessions"),
  });
}

export function useInterviewSession(id: number | null) {
  return useQuery({
    queryKey: ["interview-session", id],
    queryFn: () =>
      api.apiGet<DsaInterviewSession>(`/api/dsa/interview/sessions/${id}`),
    enabled: id !== null,
  });
}

export function useCreateInterviewSession() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (difficulty: InterviewDifficulty) =>
      api.apiPost<DsaInterviewSession>("/api/dsa/interview/sessions", {
        difficulty,
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["interview-sessions"] });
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
