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

export class NotFound extends Error {}

async function get<T>(path: string): Promise<T> {
  const response = await fetch(`/api/public${path}`, { headers: { Accept: "application/json" } });
  if (response.status === 404) throw new NotFound(path);
  if (!response.ok) throw new Error(`${response.status} ${path}`);
  return (await response.json()) as T;
}

export const api = {
  programs: () => get<ProgramSummary[]>("/programs"),
  program: (slug: string) => get<Program>(`/programs/${encodeURIComponent(slug)}`),
};
