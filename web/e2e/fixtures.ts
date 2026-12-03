/** Hand-written public API answers for the layout tests (D80). Not real data. */
import { test as base, expect, type Page } from "@playwright/test";
import { dashboardAnswer } from "./api-fixtures";

const PROGRAM = {
  slug: "ppgnano",
  acronym: "PPGNano",
  name: { pt: "Programa de Pós-Graduação em Nanociências", en: "Graduate Program in Nanosciences" },
  is_validated: true,
  logo: {
    on_light: "brand/programs/ppgnano-horizontal-on-light.svg",
    on_dark: "brand/programs/ppgnano-horizontal-on-dark.svg",
    vertical_on_light: "brand/programs/ppgnano-vertical-on-light.svg",
    vertical_on_dark: "brand/programs/ppgnano-vertical-on-dark.svg",
  },
  version: 1,
  description: null,
  founded_on: null,
  published_at: "2026-12-01T00:00:00+00:00",
  survey_url: "https://forms.example/astas",
};

export async function mockApi(page: Page) {
  await page.route("**/api/public/programs", (route) =>
    route.fulfill({ json: [{ slug: PROGRAM.slug, acronym: PROGRAM.acronym, name: PROGRAM.name, is_validated: true, logo: PROGRAM.logo, version: 1 }] }),
  );
  await page.route("**/api/public/programs/*", (route) =>
    route.request().url().endsWith("/ppgnano")
      ? route.fulfill({ json: PROGRAM })
      : route.fulfill({ status: 404, json: { detail: "program_not_found" } }),
  );
  await page.route("**/api/public/programs/ppgnano/**", (route) => {
    const url = new URL(route.request().url());
    const answer = dashboardAnswer(url.pathname.replace("/api/public/programs/ppgnano/", ""), url.searchParams);
    return answer ? route.fulfill({ json: answer }) : route.fulfill({ status: 404, json: { detail: "not_found" } });
  });
}

export type Theme = "light" | "dark";

export async function prepare(page: Page, theme: Theme) {
  await page.addInitScript((value) => {
    if (!localStorage.getItem("fuse-ui-theme")) localStorage.setItem("fuse-ui-theme", value);
  }, theme);
  await page.emulateMedia({ colorScheme: theme });
  await mockApi(page);
}

/** Fails the test on any console error or uncaught exception. */
export const test = base.extend<{ consoleErrors: string[] }>({
  consoleErrors: [
    async ({ page }, use) => {
      const errors: string[] = [];
      page.on("console", (message) => {
        const url = message.location().url;
        const expected = (url.includes("/api/public/programs/") && message.text().includes("404"))
          || (url.includes("/api/admin/") && message.text().includes("401"));
        if (message.type() === "error" && !expected) errors.push(message.text());
      });
      page.on("pageerror", (error) => errors.push(error.message));
      await use(errors);
      expect(errors, "console errors").toEqual([]);
    },
    { auto: true },
  ],
});

export { expect };

export async function horizontalOverflow(page: Page) {
  return page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
}

/** Entrance animations start at opacity 0; checks and screenshots wait until they end. */
export async function settled(page: Page) {
  await page.waitForFunction(() => document.getAnimations().every((animation) => animation.playState !== "running"));
}
