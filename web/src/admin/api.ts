/** Admin API: session cookie, JSON, errors as codes that the screens translate (NFR10). */
export class AdminError extends Error {
  constructor(public status: number, public code: string, public extra: Record<string, unknown> = {}) {
    super(code);
  }
}

async function call<T>(method: string, path: string, body?: unknown): Promise<T> {
  const response = await fetch(`/api/admin${path}`, {
    method,
    credentials: "same-origin",
    headers: { Accept: "application/json", ...(body !== undefined ? { "Content-Type": "application/json" } : {}) },
    body: body !== undefined ? JSON.stringify(body) : undefined,
  });
  if (response.status === 204) return undefined as T;
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    const detail = typeof data.detail === "string" ? data.detail : response.status === 422 ? "invalid_input" : "error";
    throw new AdminError(response.status, detail, data);
  }
  return data as T;
}

/** Job results and review details are free-form JSON written by the worker; the screens read known keys. */
// eslint-disable-next-line @typescript-eslint/no-explicit-any
type Json = Record<string, any>;

export interface Me { id: number; email: string }
export interface AdminProgram {
  id: number; collection: string; slug: string; acronym: string; name: Record<string, string>;
  process_enabled: boolean; publish_enabled: boolean; survey_url: string | null; papers: number; pdfs_on_disk: number;
}
export interface Job {
  id: number; kind: string; status: "queued" | "running" | "done" | "failed" | "cancelled"; progress: number;
  error: string | null; created_at: string; started_at: string | null; finished_at: string | null;
  params: Record<string, unknown>; result: Json; log?: string;
}
export interface HarvestStatus {
  records: number; deleted: number; per_collection: Record<string, number>;
  last_harvest: Job | null; web_check: Job | null; running: Job[];
}
export interface CleaningStatus {
  last_clean: Job | null; running: Job[]; review_open: number;
  summary: { records?: number; people?: number; duplicate_pairs?: number; unique?: number;
    by_collection?: Record<string, { harvested: number; pairs: number; unique: number }>; files?: Record<string, number> };
}
export type SectionCounts = Record<"found" | "omitted" | "out_of_range" | "missing", number>;
export interface TextsStatus {
  works: number; text_status: Record<string, number>; sections: Record<string, SectionCounts>;
  abstract_en: Record<string, number>; embeddings: Record<string, number>;
  attention: { handle: string; title: string; issues: string[]; file: string | null;
    sections: Record<string, { status: string; pages: [number, number]; chars: number; method: string }> }[];
  last_extract: Job | null; last_tokens: Job | null; last_embed: Job | null; running: Job[];
}
export interface ReviewItem {
  id: number; kind: string; status: string; detail: Json; handle: string | null; title: string | null;
  resolution: { note: string } | null; created_at: string;
}

export const admin = {
  setupRequired: () => call<{ required: boolean }>("GET", "/setup"),
  setup: (code: string, email: string, password: string) => call<Me>("POST", "/setup", { code, email, password }),
  login: (email: string, password: string) => call<Me>("POST", "/login", { email, password }),
  logout: () => call<void>("POST", "/logout"),
  me: () => call<Me>("GET", "/me"),
  programs: () => call<AdminProgram[]>("GET", "/programs"),
  texts: () => call<TextsStatus>("GET", "/texts"),
  changeProgram: (id: number, change: Partial<AdminProgram>) => call<unknown>("PATCH", `/programs/${id}`, change),
  testOai: () => call<{ ok: boolean; url: string; repositoryName?: string; granularity?: string; error?: string }>(
    "POST", "/programs/test-oai"),
  harvest: () => call<HarvestStatus>("GET", "/harvest"),
  cleaning: () => call<CleaningStatus>("GET", "/cleaning"),
  startJob: (kind: string, mode?: string) => call<{ id: number }>("POST", "/jobs", { kind, ...(mode ? { mode } : {}) }),
  job: (id: number) => call<Job>("GET", `/jobs/${id}`),
  cancelJob: (id: number) => call<unknown>("POST", `/jobs/${id}/cancel`),
  review: (status: string, kind?: string) =>
    call<{ kinds: Record<string, number>; items: ReviewItem[] }>("GET", `/review?status=${status}${kind ? `&kind=${kind}` : ""}`),
  decide: (id: number, status: string, note = "") => call<unknown>("POST", `/review/${id}`, { status, note }),
};
