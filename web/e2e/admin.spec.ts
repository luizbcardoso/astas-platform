/** Admin end-to-end (E3-10) on a mocked admin API with hand-written state (D80): no real account is created. */
import AxeBuilder from "@axe-core/playwright";
import type { Page } from "@playwright/test";
import { expect, horizontalOverflow, prepare, settled, test } from "./fixtures";

type Row = { id: number; status: string; [key: string]: unknown };
interface State { signedIn: boolean; setup: boolean; process: boolean; jobs: Record<number, Row>; review: Row[] }

async function mockAdmin(page: Page, state: State) {
  const program = () => ({ id: 1, collection: "280", slug: "ppgnano", acronym: "PPGNano",
    name: { pt: "Programa de Pós-Graduação em Nanociências" }, process_enabled: state.process, publish_enabled: false,
    survey_url: null, papers: 3, pdfs_on_disk: 2 });
  await page.route("**/api/admin/**", async (route) => {
    const request = route.request();
    const path = new URL(request.url()).pathname.replace("/api/admin", "");
    const json = (body: unknown, status = 200) => route.fulfill({ status, json: body });
    if (path === "/setup" && request.method() === "GET") return json({ required: state.setup });
    if (path === "/setup" || path === "/login") {
      const body = request.postDataJSON();
      if (body.password !== "correct horse battery") return json({ detail: "invalid_credentials" }, 401);
      state.signedIn = true;
      state.setup = false;
      return json({ id: 1, email: body.email });
    }
    if (!state.signedIn) return json({ detail: "not_authenticated" }, 401);
    if (path === "/me") return json({ id: 1, email: "admin@example.org" });
    if (path === "/logout") { state.signedIn = false; return route.fulfill({ status: 204 }); }
    if (path === "/programs") return json([program()]);
    if (path === "/programs/1") { state.process = request.postDataJSON().process_enabled ?? state.process; return json({ id: 1 }); }
    if (path === "/programs/test-oai") return json({ ok: true, url: "http://tede.example/oai", repositoryName: "UFN" });
    if (path === "/jobs" && request.method() === "POST") {
      const id = 7;
      state.jobs[id] = { id, kind: request.postDataJSON().kind, status: "running", progress: 0.5, error: null, created_at: "", started_at: new Date().toISOString(), finished_at: null, params: {}, result: {}, log: "harvest.page 1\n" };
      return json({ id }, 201);
    }
    if (path.startsWith("/jobs/")) {
      const job = state.jobs[Number(path.split("/")[2])];
      if (path.endsWith("/cancel")) { job.status = "cancelled"; return json({ id: job.id, status: "cancelled" }); }
      job.status = "done"; job.progress = 1; job.finished_at = new Date().toISOString();
      return json(job);
    }
    if (path === "/harvest") return json({ records: 3, deleted: 0, per_collection: { "280": 3 }, running: [],
      last_harvest: { id: 2, kind: "harvest", status: "done", finished_at: new Date().toISOString(), result: { mode: "full", new: 3, changed: 0, unchanged: 0, deleted: 0, received: 3, complete_list_size: 3 } },
      web_check: { id: 3, kind: "web_check", status: "done", result: { collections: { "280": { oai: 3, web: 3 } } } } });
    if (path === "/cleaning") return json({ running: [], review_open: state.review.filter((r) => r.status === "open").length,
      last_clean: { id: 4, kind: "clean", status: "done", finished_at: new Date().toISOString(), result: {} },
      summary: { records: 3, people: 4, duplicate_pairs: 1, unique: 2, by_collection: { "280": { harvested: 3, pairs: 1, unique: 2 } }, files: { files: 2, kept: 2, embargoed: 0 } } });
    if (path === "/texts") return json({ works: 3, text_status: { full: 2, partial_only: 1 }, abstract_en: { metadata: 3 },
      sections: { resumo: { found: 3, omitted: 0, out_of_range: 0, missing: 0 }, abstract: { found: 3, omitted: 0, out_of_range: 0, missing: 0 },
        introduction: { found: 3, omitted: 0, out_of_range: 0, missing: 0 }, conclusion: { found: 2, omitted: 1, out_of_range: 0, missing: 0 } },
      embeddings: { A: 3, B: 3 }, running: [], last_extract: null, last_embed: { id: 9, kind: "embed", status: "done", result: { neighbours: { probe: "UFN-BDTD/919", B: [["UFN-BDTD/1319", 0.08]] } } },
      last_tokens: { id: 8, kind: "tokens", status: "done", result: { context: { median: 4100, p95: 6900, max: 9800 }, s1: { budget: 12288, over_budget: [], over_window: [] } } },
      attention: [{ handle: "UFN-BDTD/1447", title: "Uma dissertação parcial", issues: ["text_partial_only", "conclusion_omitted"], file: "x_VersaoParcial.pdf",
        sections: { introduction: { status: "found", pages: [10, 14], chars: 2524, method: "toc" } } }] });
    if (path.startsWith("/review/")) {
      const item = state.review.find((r) => r.id === Number(path.split("/")[2]));
      if (!item) return json({ detail: "review_item_not_found" }, 404);
      item.status = request.postDataJSON().status;
      return json({ id: item.id, status: item.status });
    }
    if (path === "/review") {
      const status = new URL(request.url()).searchParams.get("status");
      const items = state.review.filter((r) => r.status === status);
      return json({ kinds: Object.fromEntries(items.map((r) => [r.kind, 1])), items });
    }
    return json({ detail: "not_found" }, 404);
  });
}

const fresh = (): State => ({ signedIn: false, setup: true, process: true, jobs: {}, review: [
  { id: 11, kind: "program_mismatch", status: "open", handle: "UFN-BDTD/763", title: "Um trabalho de teste",
    detail: { program_name: "Mestrado em Ciências da Saúde e da Vida", collection: "450" }, resolution: null, created_at: "" },
] });

async function axe(page: Page, name: string) {
  await settled(page);
  expect(await horizontalOverflow(page)).toBeLessThanOrEqual(0);
  const result = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"]).analyze();
  expect(result.violations.map((v) => `${v.id}: ${v.nodes.map((n) => n.target.join(" ")).join(", ")}`)).toEqual([]);
  await page.screenshot({ path: `test-results/screens/admin-${name}-${page.viewportSize()?.width}.png`, fullPage: true });
}

for (const width of [360, 1280]) {
  test(`admin at ${width}px: setup, programs, harvest job and review`, async ({ page }) => {
    await page.setViewportSize({ width, height: 900 });
    await prepare(page, "light");
    const state = fresh();
    await mockAdmin(page, state);

    await page.goto("/admin/coleta");
    await expect(page).toHaveURL(/\/admin\/entrar\?next=/);
    await expect(page.getByRole("heading", { name: "Criar a conta de administração" })).toBeVisible();
    await axe(page, "setup");
    await page.getByLabel("Código de uso único").fill("123");
    await page.getByLabel("E-mail").fill("admin@example.org");
    await page.getByLabel("Senha").fill("errada-errada");
    await page.getByRole("button", { name: "Criar conta" }).click();
    await expect(page.getByRole("alert")).toHaveText("E-mail ou senha incorretos.");
    await page.getByLabel("Senha").fill("correct horse battery");
    await page.getByRole("button", { name: "Criar conta" }).click();

    await expect(page.locator("main h1")).toHaveText("Coleta");
    await axe(page, "harvest");
    await page.getByRole("button", { name: "Atualizar" }).click();
    await expect(page.getByText("Concluído")).toBeVisible();

    await page.goto("/admin/programas");
    await expect(page.locator("main h1")).toHaveText("Programas");
    await axe(page, "programs");
    await page.getByRole("switch").first().click();
    await expect(page.getByText("Salvo.")).toBeVisible();
    expect(state.process).toBe(false);
    await page.getByRole("button", { name: "Testar conexão" }).click();
    await expect(page.getByRole("status").first()).toContainText("Conectado: UFN");

    await page.goto("/admin/limpeza");
    await expect(page.locator("main h1")).toHaveText("Limpeza e revisão");
    await axe(page, "cleaning");
    await expect(page.getByText("Um trabalho de teste")).toBeVisible();
    await page.getByLabel("Nota").fill("a coleção decide");
    await page.getByRole("button", { name: "Descartar" }).click();
    await expect(page.getByText("Nada nesta lista.")).toBeVisible();
    expect(state.review[0].status).toBe("dismissed");
  });
}

for (const width of [360, 1280]) {
  test(`admin Textos at ${width}px: sections, context tokens and works to look at`, async ({ page }) => {
    await page.setViewportSize({ width, height: 900 });
    await prepare(page, "light");
    const state = { ...fresh(), signedIn: true, setup: false };
    await mockAdmin(page, state);

    await page.goto("/admin/textos");
    await expect(page.locator("main h1")).toHaveText("Textos");
    await expect(page.getByText("Uma dissertação parcial")).toBeVisible();
    await expect(page.getByText("Conclusão em branco")).toBeVisible();
    await expect(page.getByText("Vizinhos de UFN-BDTD/919 (entrada B): UFN-BDTD/1319 (0.08)")).toBeVisible();
    await axe(page, "texts");
    await page.getByRole("button", { name: "Extrair textos" }).click();
    await expect(page.getByText("Concluído")).toBeVisible();
  });
}
