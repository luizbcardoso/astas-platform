import AxeBuilder from "@axe-core/playwright";
import { expect, horizontalOverflow, prepare, settled, test, type Theme } from "./fixtures";

const WIDTHS = [240, 360, 768, 1280];
const THEMES: Theme[] = ["light", "dark"];
const LANGUAGES = ["pt-BR", "en"] as const;
const WCAG = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"];

for (const width of WIDTHS) {
  for (const theme of THEMES) {
    for (const language of LANGUAGES) {
      test(`home ${width}px ${theme} ${language}`, async ({ page }) => {
        await page.setViewportSize({ width, height: width < 768 ? 780 : 900 });
        await prepare(page, theme);
        await page.goto(`/dashboard/ppgnano?lang=${language}`);
        await expect(page.locator("main h1")).toBeVisible();
        await settled(page);
        await expect(page.locator("html")).toHaveAttribute("lang", language);
        expect(await page.locator("html").getAttribute("class")).toContain(theme === "dark" ? "dark" : "");
        if (theme === "light") expect(await page.locator("html").getAttribute("class") ?? "").not.toContain("dark");

        expect(await horizontalOverflow(page), "horizontal overflow in px").toBeLessThanOrEqual(0);
        const footerRows = await page.evaluate(() => {
          const boxes = [...document.querySelectorAll("[data-footer-item]")].map((el) => el.getBoundingClientRect());
          return boxes.length === 2 && boxes[0].bottom > boxes[1].top && boxes[1].bottom > boxes[0].top ? 1 : 2;
        });
        expect(footerRows, "footer stays on one row").toBe(1);

        const axe = await new AxeBuilder({ page }).withTags(WCAG).analyze();
        expect(axe.violations.map((v) => `${v.id}: ${v.nodes.map((n) => n.target.join(" ")).join(", ")}`)).toEqual([]);

        const name = `test-results/screens/home-${width}-${theme}-${language}`;
        if (width < 768) {
          await page.screenshot({ path: `${name}-top.png` });
          await page.evaluate(() => window.scrollTo(0, document.documentElement.scrollHeight));
          await page.screenshot({ path: `${name}-end.png` });
        } else {
          await page.screenshot({ path: `${name}.png`, fullPage: true });
        }
      });
    }
  }
}

test("programs list and 404 pass axe at 360 px", async ({ page }) => {
  await page.setViewportSize({ width: 360, height: 780 });
  await prepare(page, "light");
  for (const path of ["/dashboard", "/dashboard/ppgxyz", "/nada"]) {
    await page.goto(path);
    await expect(page.locator("main h1")).toBeVisible();
    await settled(page);
    expect(await horizontalOverflow(page)).toBeLessThanOrEqual(0);
    const axe = await new AxeBuilder({ page }).withTags(WCAG).analyze();
    expect(axe.violations.map((v) => v.id), path).toEqual([]);
    await page.screenshot({ path: `test-results/screens/${path === "/dashboard" ? "programs" : "not-found"}-360-light-pt-BR.png`, fullPage: true });
  }
});

test("phone targets are at least 44 x 44 px", async ({ page }) => {
  await page.setViewportSize({ width: 360, height: 780 });
  await prepare(page, "light");
  await page.goto("/dashboard/ppgnano");
  await expect(page.locator("main h1")).toBeVisible();
  const small = await page.evaluate(() =>
    [...document.querySelectorAll<HTMLElement>("a, button")]
      .filter((element) => element.offsetParent !== null && !element.classList.contains("sr-only"))
      .map((element) => ({ name: element.innerText.trim() || element.getAttribute("aria-label"), box: element.getBoundingClientRect() }))
      .filter(({ box }) => box.width < 44 || box.height < 44)
      .map(({ name, box }) => `${name} ${Math.round(box.width)}x${Math.round(box.height)}`),
  );
  expect(small).toEqual([]);
});
