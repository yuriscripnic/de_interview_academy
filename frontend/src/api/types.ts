// Shared API types for DE Interview Academy (DSA + DE).

export interface CaseResult {
  name: string;
  visible: boolean;
  passed: boolean;
  duration_ms: number;
  error_type: string | null;
  error_message: string | null;
  expected: unknown;
  actual: unknown;
  traceback?: string | null;
  stdout?: string | null;
  stderr?: string | null;
}

export interface Hint {
  level: number;
  text: string;
}

export interface InterviewMessage {
  id: number;
  role: "user" | "assistant";
  content: string;
  created_at: string;
}

export interface LeetCodeDetail extends LeetCodeSummary {
  statement_markdown: string | null;
  example_testcases: string | null;
  fetched_at: string;
}

export interface LeetCodeFilters {
  q?: string;
  difficulty?: string;
  tag?: string;
  plan?: string;
  status?: string;
  has_statement?: boolean;
  limit?: number;
  offset?: number;
}

export interface LeetCodeList {
  total: number;
  items: LeetCodeSummary[];
  attribution: string;
}

export interface LeetCodeSummary {
  slug: string;
  frontend_id: number | null;
  title: string;
  difficulty: string;
  tags: LeetCodeTag[];
  ac_rate: number | null;
  paid_only: boolean;
  study_plans: string[];
  user_status: string | null;
  has_statement: boolean;
  source_url: string;
}

export interface LeetCodeTag {
  name: string;
  slug: string;
}

export interface Profile {
  total_xp: number;
  level: number;
  xp_into_level: number;
  xp_for_next: number;
  current_streak: number;
  longest_streak: number;
  solved_count: number;
  mastered_count: number;
}

export interface RunError {
  type: string;
  message: string;
  traceback?: string | null;
}

export interface RunSummary {
  total: number;
  passed: number;
  failed: number;
  duration_ms: number;
}

export interface Config {
  tutor_enabled: boolean;
  tutor_provider: string;
  tutor_model: string;
  app_version: string;
}

export interface DashboardData {
  profile: Profile;
  patterns: PatternSummary[];
  recent_attempts: DsaRecentAttempt[];
  continue_problem: string | null;
  weakest_pattern: string | null;
}

export interface Example {
  args: unknown[];
  expected: unknown;
}

export type InterviewDifficulty = "senior" | "senior_plus" | "staff";

export interface InterviewProblem {
  slug: string;
  title: string;
  difficulty: string;
  estimated_minutes: number;
  function_name: string;
  parameters: { name: string; type: string }[];
  return_type: string;
  statement: string;
  examples: { args: unknown[]; expected: unknown }[];
  starter_code: string;
}

export interface DsaInterviewSession {
  id: number;
  difficulty: InterviewDifficulty;
  time_limit_s: number;
  started_at: string;
  finished_at: string | null;
  status: string;
  problem: InterviewProblem;
  messages: InterviewMessage[];
  report: string | null;
  verdict: string | null;
}

export interface InterviewSessionSummary {
  id: number;
  problem_title: string;
  difficulty: InterviewDifficulty;
  status: string;
  started_at: string;
  finished_at: string | null;
  verdict: string | null;
}

export interface LastAttempt {
  id: number;
  mode: "run" | "submit";
  status: string;
  passed: number;
  total: number;
  created_at: string;
  code: string;
}

export interface Parameter {
  name: string;
  type: string;
}

export interface PatternSummary {
  slug: string;
  title: string;
  description: string;
  notes: string[];
  recognition_signals: string[];
  use_when: string[];
  avoid_when: string[];
  typical_complexity: string;
  common_mistakes: string[];
  order: number;
  total_problems: number;
  mastered: number;
  solved_with_hints: number;
  in_progress: number;
  average_hint_level: number;
}

export interface PlaygroundApproachResult extends PlaygroundComparisonApproach {
  status: "ok" | "error" | "timeout";
  runs: number;
  median_ms: number;
  median_events: number;
  median_visited: number;
  median_memory_kb: number;
  result: unknown;
  truncated: boolean;
}

export interface PlaygroundComparisonApproach {
  id: string;
  title: string;
  time_complexity: string;
  space_complexity: string;
}

export interface PlaygroundComparisonResult {
  dataset_id: string;
  dataset_title: string;
  dataset_args: unknown[];
  approaches: PlaygroundApproachResult[];
  note: string;
}

export interface PlaygroundGraph {
  nodes: string[];
  edges: string[][];
  weights?: Record<string, Record<string, number>>;
}

export interface PlaygroundListItem {
  id: string;
  label: string;
}

export interface PlaygroundProgress {
  projects_started: number;
  projects_completed: number;
  stages_completed: number;
  stages_total: number;
  independent_completions: number;
  experiments_executed: number;
  comparisons_performed: number;
  hints_used: number;
  reference_views: number;
  total_attempts: number;
  projects: PlaygroundProgressProject[];
}

export interface PlaygroundProgressProject {
  slug: string;
  title: string;
  stages_total: number;
  stages_completed: number;
  started: boolean;
  completed: boolean;
}

export interface PlaygroundProjectDetail extends PlaygroundProjectSummary {
  objectives: string[];
  prerequisites: string[];
  overview: string;
  stages: PlaygroundStageSummary[];
}

export interface PlaygroundProjectSummary {
  slug: string;
  title: string;
  domain: string;
  short_description: string;
  difficulty: string;
  estimated_minutes: number;
  related_patterns: string[];
  algorithms: string[];
  stages_total: number;
  stages_completed: number;
  started: boolean;
  completed: boolean;
  resume_stage_slug: string | null;
}

export interface PlaygroundRunResponse {
  status: string;
  cases: CaseResult[];
  summary: RunSummary;
  error: RunError | null;
  progress: PlaygroundStageProgress;
  stdout?: string;
  stderr?: string;
}

export interface PlaygroundScenario {
  id: string;
  title: string;
  description: string;
  args: unknown[];
}

export interface PlaygroundStageDetail {
  project_slug: string;
  project_title: string;
  slug: string;
  title: string;
  order: number;
  objective: string;
  statement: string;
  constraints: string[];
  exploration_questions: string[];
  completion_criteria: string[];
  function_name: string;
  parameters: Parameter[];
  return_type: string;
  time_complexity: string;
  space_complexity: string;
  visualization:
    | "graph"
    | "tree"
    | "heap"
    | "list"
    | "stack"
    | "queue"
    | "dp_table"
    | "backtracking"
    | null;
  starter_code: string;
  examples: Example[];
  hints: Hint[];
  reference_revealed: boolean;
  reference_code: string | null;
  progress: PlaygroundStageProgress;
  last_code: string | null;
  scenarios: PlaygroundScenario[];
  comparison: PlaygroundComparisonApproach[];
  prev_stage_slug: string | null;
  next_stage_slug: string | null;
}

export interface PlaygroundStageProgress {
  completed: boolean;
  completed_at: string | null;
  independent_completed: boolean;
  max_hint_level: number;
  reference_revealed: boolean;
}

export interface PlaygroundStageSummary {
  slug: string;
  title: string;
  order: number;
  progress: PlaygroundStageProgress;
}

export interface PlaygroundTraceResponse {
  status: "ok" | "error" | "timeout";
  result: unknown;
  error: RunError | null;
  events: TraceEvent[];
  truncated: boolean;
  event_limit: number;
  visualization: PlaygroundVisualization | null;
  progress: PlaygroundStageProgress;
}

export interface PlaygroundTree {
  nodes: [id: string, label: string][];
  edges: PlaygroundTreeEdge[];
}

export type PlaygroundTreeEdge = [parent: string, child: string, label?: string];

export interface PlaygroundVisualization {
  type: string;
  graph: PlaygroundGraph | null;
  tree: PlaygroundTree | null;
  items: PlaygroundListItem[] | null;
}

export interface ProblemDetail {
  slug: string;
  title: string;
  pattern: string;
  difficulty: string;
  estimated_minutes: number;
  function_name: string;
  parameters: Parameter[];
  return_type: string;
  time_complexity: string;
  space_complexity: string;
  tags: string[];
  statement: string;
  examples: Example[];
  starter_code: string;
  hints: Hint[];
  reference_revealed: boolean;
  reference_code: string | null;
  mastery_state: string;
  max_hint_level: number;
  last_attempt: LastAttempt | null;
  draft_code?: string | null;
}

export interface ProblemSummary {
  slug: string;
  title: string;
  pattern: string;
  difficulty: string;
  estimated_minutes: number;
  mastery_state: string;
}

export interface DsaProgress {
  problem_slug: string;
  mastery_state: string;
  best_solve_hint_level: number | null;
  max_hint_level: number;
  solve_count: number;
  first_solved_at: string | null;
}

export interface DsaQuizOption {
  kind: QuizOptionKind;
  text: string;
}

export type QuizOptionKind = "wrong" | "brute" | "interview";

export interface QuizQuestion {
  id: string;
  pattern: string;
  prompt: string;
  options: DsaQuizOption[];
  explanation: string;
}

export interface DsaRecentAttempt {
  id: number;
  problem_slug: string;
  problem_title: string;
  mode: string;
  status: string;
  passed: number;
  total: number;
  created_at: string;
}

export interface DsaRunResponse {
  attempt_id: number;
  status: string;
  cases: CaseResult[];
  summary: RunSummary;
  xp_awarded: number;
  mistake_type: string | null;
  profile: Profile;
  progress: DsaProgress;
  error: RunError | null;
  stdout?: string;
  stderr?: string;
}

export interface TraceEvent {
  step: number;
  type: string;
  ids: string[];
  changes: Record<string, unknown>;
  state: Record<string, unknown>;
  explanation: string;
}

export interface Approach {
  approach: string;
}

export interface ConceptReveal {
  answer: string;
  review: ConceptReview;
}

export interface ConceptReview {
  question_slug: string;
  reveal_count: number;
  first_revealed_at: string | null;
  last_revealed_at: string | null;
  rating: "got-it" | "needs-review" | null;
}

export interface ConceptReviews {
  total: number;
  got_it: number;
  needs_review: number;
}

export interface ContinueQuestion {
  slug: string;
  title: string;
  track: string;
  type: "coding" | "conceptual";
  last_attempt_at: string;
}

export interface Dashboard {
  profile: Profile;
  tracks: TrackSummary[];
  continue_question: ContinueQuestion | null;
  recent_activity: DeRecentAttempt[];
  concept_reviews: ConceptReviews;
}

export interface InterviewQuestion {
  slug: string;
  title: string;
  statement: string;
  engine: "python" | "sql" | "pyspark" | null;
  starter_code: string | null;
  difficulty: string;
}

export interface InterviewReport {
  report: string;
  verdict: string;
  status: string;
}

export interface DeInterviewSession {
  session_id: number;
  question: InterviewQuestion;
  track: string;
  difficulty: string;
  time_limit_s: number;
  started_at: string;
  finished_at: string | null;
  status: string;
  messages: InterviewMessage[];
  report: string | null;
  verdict: string | null;
}

export interface InterviewStart {
  session_id: number;
  question: InterviewQuestion;
  track: string;
  difficulty: string;
  time_limit_s: number;
  started_at: string;
  status: string;
}

export interface Meta {
  app_version: string;
  tutor_enabled: boolean;
  tutor_provider: string;
  tutor_model: string;
}

export interface ParameterSpec {
  name: string;
  type: string;
}

export interface DeProgress {
  question_slug: string;
  mastery_state: string;
  best_solve_hint_level: number | null;
  max_hint_level: number;
  solve_count: number;
  first_solved_at: string | null;
  last_pass_at: string | null;
}

export interface QuestionDetail {
  slug: string;
  title: string;
  track: string;
  topic: string;
  type: "coding" | "conceptual";
  difficulty: string;
  estimated_minutes: number;
  tags: string[];
  source: SourceRef | null;
  statement: string;
  engine: "python" | "sql" | "pyspark" | null;
  function_name: string | null;
  parameters: ParameterSpec[];
  return_type: string | null;
  time_complexity: string | null;
  space_complexity: string | null;
  starter_code: string | null;
  hints_revealed: Hint[];
  progress: DeProgress;
  approach_available: boolean;
  last_code: string | null;
  draft_code?: string | null;
  concept_review: ConceptReview | null;
}

export interface QuestionSummary {
  slug: string;
  title: string;
  type: "coding" | "conceptual";
  engine: "python" | "sql" | "pyspark" | null;
  difficulty: string;
  topic: string;
  estimated_minutes: number;
  mastery_state: string;
  has_source: boolean;
}

export interface QuizBank {
  slug: string;
  title: string;
  track: string;
  description: string;
  items: QuizItem[];
}

export interface QuizBankSummary {
  slug: string;
  title: string;
  track: string;
  description: string;
  item_count: number;
}

export interface QuizItem {
  id: string;
  prompt: string;
  options: DeQuizOption[];
  explanation: string;
  multi: boolean;
  community_recall: boolean;
  source: SourceRef | null;
}

export interface DeQuizOption {
  text: string;
  correct: boolean;
}

export interface DeRecentAttempt {
  id: number;
  question_slug: string;
  question_title: string;
  mode: string;
  status: string;
  passed: number;
  total: number;
  created_at: string;
}

export interface DeRunResponse {
  attempt_id: number;
  status: string;
  cases: CaseResult[];
  summary: RunSummary;
  xp_awarded: number;
  mistake_type: string | null;
  profile: Profile;
  progress: DeProgress;
  error: RunError | null;
  stdout?: string;
  stderr?: string;
}

export interface SourceRef {
  name: string;
  ref: string;
  url: string | null;
  attribution: string | null;
}

export interface TopicSummary {
  slug: string;
  title: string;
  description: string;
  question_count: number;
}

export interface TrackDetail {
  slug: string;
  title: string;
  description: string;
  order: number;
  topics: TopicSummary[];
  questions: QuestionSummary[];
}

export interface TrackSummary {
  slug: string;
  title: string;
  description: string;
  order: number;
  topics: TopicSummary[];
  total_questions: number;
  mastered: number;
  solved_with_hints: number;
  in_progress: number;
}
