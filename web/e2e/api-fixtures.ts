/** Hand-written dashboard answers for the e2e tests (D80): three topics and three works, not real data. */
const label = (pt: string, en: string) => ({ pt, en });
const periods = (a: number, b: number, c: number) => [
  { period: "2008–2014", works: a, share: a / 10 },
  { period: "2015–2020", works: b, share: b / 10 },
  { period: "2021–2026", works: c, share: c / 10 },
];

export const TOPICS = [
  { code: "T01", label: label("Nanocápsulas para a pele", "Nanocapsules for skin"), terms: ["skin", "nanocapsule"], works: 2, doctorate: 1, area: "life_sciences", periods: periods(1, 1, 0) },
  { code: "T02", label: label("Grafeno e moléculas", "Graphene and molecules"), terms: ["graphene", "molecule"], works: 1, doctorate: 0, area: "physical_sciences", periods: periods(0, 0, 1) },
  { code: "T03", label: label("Genes no câncer", "Genes in cancer"), terms: ["gene", "cancer"], works: 0, doctorate: 0, area: "health_sciences", periods: periods(0, 0, 0) },
];

const card = (id: number, title: string, year: number, degree: string, topic: number) => ({
  id, title, title_en: `${title} (en)`, year, degree, author: `Autora ${id}`,
  topic: { code: TOPICS[topic].code, label: TOPICS[topic].label },
});
export const WORKS = [card(1, "Hidrogel com nanocápsulas", 2012, "master", 0), card(2, "Nanocápsulas e radiação solar", 2018, "doctorate", 0), card(3, "Grafeno funcionalizado", 2024, "master", 1)];

export const OVERVIEW = {
  stats: { works: 3, master: 2, doctorate: 1, first_year: 2012, last_year: 2024, advisors: 2, without_year: 0 },
  per_year: Array.from({ length: 13 }, (_, i) => ({ year: 2012 + i, master: [0, 12].includes(i) ? 1 : 0, doctorate: i === 6 ? 1 : 0 })),
  periods: ["2008–2014", "2015–2020", "2021–2026"],
  topics: TOPICS,
  grew: [{ code: "T02", label: TOPICS[1].label, area: "physical_sciences", first: 0, last: 1 }],
  shrank: [{ code: "T01", label: TOPICS[0].label, area: "life_sciences", first: 1, last: 0 }],
};

export const WORK = {
  ...WORKS[0], defended_on: null, abstract_pt: "Resumo escrito à mão para o teste.", abstract_en: "Hand-written abstract for the test.",
  keywords_pt: ["hidrogel", "pele"], keywords_en: ["hydrogel", "skin"], access: "open", source_url: "https://tede.example/1",
  ai: { title_en: true, keywords_en: false }, authors: ["Autora 1"], advisors: ["Orientadora A"], co_advisors: [], committee: ["Banca B"],
  topics: [{ code: "T01", label: TOPICS[0].label, primary: true }],
  openalex: ["Life Sciences", "Pharmacology", "Pharmaceutical Science", "Drug delivery"],
  similar: [{ ...WORKS[1], similarity: 0.71 }],
};

export const WORLD = {
  classified: 3,
  domains: [{ name: "Life Sciences", area: "life_sciences", works: 2 }, { name: "Physical Sciences", area: "physical_sciences", works: 1 }],
  fields: [{ name: "Pharmacology", area: "life_sciences", works: 2 }, { name: "Materials Science", area: "physical_sciences", works: 1 }],
  subfields: [{ name: "Pharmaceutical Science", works: 2 }, { name: "Materials Chemistry", works: 1 }],
  topics: [{ code: "T01", works: 2, subfields: [{ name: "Pharmaceutical Science", works: 2 }] }, { code: "T02", works: 1, subfields: [{ name: "Materials Chemistry", works: 1 }] }],
};

/** Answers `/api/public/programs/ppgnano/<path>` like the API does, or `undefined` for a 404. */
export function dashboardAnswer(path: string, query: URLSearchParams): unknown {
  if (path === "overview") return OVERVIEW;
  if (path === "topics") return { periods: OVERVIEW.periods, topics: TOPICS };
  if (path === "world") return WORLD;
  if (path === "works") {
    const term = (query.get("q") ?? "").toLowerCase();
    const items = WORKS.filter((work) => (!term || work.title.toLowerCase().includes(term)) && (!query.get("topic") || work.topic.code === query.get("topic")));
    return { total: items.length, page: 1, page_size: 10, items, topics: term ? [{ code: items[0]?.topic.code ?? "T01", label: TOPICS[0].label, works: items.length }].filter(() => items.length) : [] };
  }
  const topic = path.match(/^topics\/(T\d+)$/);
  if (topic) {
    const found = TOPICS.find((item) => item.code === topic[1]);
    const items = WORKS.filter((work) => work.topic.code === topic[1]);
    return found && { ...found, openalex: [{ path: WORK.openalex, works: items.length }], total: items.length, page: 1, page_size: 10, items };
  }
  if (path === "works/1") return WORK;
  return undefined;
}
