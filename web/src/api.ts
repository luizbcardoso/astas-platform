export interface ProgramLogo {
  on_light?: string;
  on_dark?: string;
  vertical_on_light?: string;
  vertical_on_dark?: string;
}

export interface ProgramSummary {
  slug: string;
  acronym: string;
  name: Record<string, string>;
  is_validated: boolean;
  logo: ProgramLogo | null;
  version: number;
}

export interface Program extends ProgramSummary {
  description: Record<string, string> | null;
  founded_on: string | null;
  published_at: string;
  survey_url?: string | null;
}

export type Localized = Record<string, string>;
export type Area = "physical_sciences" | "life_sciences" | "health_sciences" | "social_sciences" | "multidisciplinary";
export type Degree = "master" | "doctorate";

export interface PeriodShare {
  period: string;
  works: number;
  share: number;
}

export interface TopicSummary {
  code: string;
  label: Localized;
  terms: string[];
  works: number;
  doctorate: number;
  area: Area | null;
  periods: PeriodShare[];
}

export interface TopicChange {
  code: string;
  label: Localized;
  area: Area | null;
  first: number;
  last: number;
}

export interface Overview {
  stats: { works: number; master: number; doctorate: number; first_year: number | null; last_year: number | null; advisors: number; without_year: number };
  per_year: { year: number; master: number; doctorate: number }[];
  periods: string[];
  topics: TopicSummary[];
  grew: TopicChange[];
  shrank: TopicChange[];
}

export interface WorkCard {
  id: number;
  title: string;
  title_en: string | null;
  year: number | null;
  degree: Degree;
  author: string;
  topic: { code: string; label: Localized } | null;
}

export interface Page<T> {
  total: number;
  page: number;
  page_size: number;
  items: T[];
}

export interface TopicDetail extends TopicSummary, Page<WorkCard> {
  openalex: { path: string[]; works: number }[];
}

export interface WorkSearch extends Page<WorkCard> {
  topics: { code: string; label: Localized; works: number }[];
}

export interface WorkDetail {
  id: number;
  title: string;
  title_en: string | null;
  degree: Degree;
  year: number | null;
  defended_on: string | null;
  abstract_pt: string | null;
  abstract_en: string | null;
  keywords_pt: string[];
  keywords_en: string[];
  access: "open" | "embargoed" | null;
  source_url: string | null;
  ai: { title_en?: boolean; keywords_en?: boolean };
  authors: string[];
  advisors: string[];
  co_advisors: string[];
  committee: string[];
  topics: { code: string; label: Localized; primary: boolean }[];
  openalex: string[];
  similar: (WorkCard & { similarity: number })[];
}

export interface World {
  classified: number;
  domains: { name: string; area: Area | null; works: number }[];
  fields: { name: string; area: Area | null; works: number }[];
  subfields: { name: string; works: number }[];
  topics: { code: string; works: number; subfields: { name: string; works: number }[] }[];
}

export class NotFound extends Error {}

async function get<T>(path: string): Promise<T> {
  const response = await fetch(`/api/public${path}`, { headers: { Accept: "application/json" } });
  if (response.status === 404) throw new NotFound(path);
  if (!response.ok) throw new Error(`${response.status} ${path}`);
  return (await response.json()) as T;
}

function query(params: Record<string, string | number | undefined>): string {
  const entries = Object.entries(params).filter(([, value]) => value !== undefined && value !== "");
  return entries.length ? `?${new URLSearchParams(entries.map(([key, value]) => [key, String(value)]))}` : "";
}

const base = (slug: string) => `/programs/${encodeURIComponent(slug)}`;

export const api = {
  programs: () => get<ProgramSummary[]>("/programs"),
  program: (slug: string) => get<Program>(base(slug)),
  overview: (slug: string) => get<Overview>(`${base(slug)}/overview`),
  topics: (slug: string) => get<{ periods: string[]; topics: TopicSummary[] }>(`${base(slug)}/topics`),
  topic: (slug: string, code: string, page = 1) =>
    get<TopicDetail>(`${base(slug)}/topics/${encodeURIComponent(code)}${query({ page })}`),
  works: (slug: string, params: Record<string, string | number | undefined>) =>
    get<WorkSearch>(`${base(slug)}/works${query(params)}`),
  work: (slug: string, id: string) => get<WorkDetail>(`${base(slug)}/works/${encodeURIComponent(id)}`),
  world: (slug: string) => get<World>(`${base(slug)}/world`),
};
