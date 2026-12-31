import { useQuery } from "@tanstack/react-query";

import * as api from "../api/client";
import type { LeetCodeDetail, LeetCodeFilters, LeetCodeList } from "../api/types";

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
