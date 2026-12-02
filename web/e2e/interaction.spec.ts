import { expect, prepare, test } from "./fixtures";

const focusVisible = () => {
  const element = document.activeElement as HTMLElement | null;
  if (!element || element === document.body) return { name: "body", visible: false };
  const style = getComputedStyle(element);
  const outline = style.outlineStyle !== "none" && parseFloat(style.outlineWidth) > 0;
  const ring = style.boxShadow !== "none";
  const name = (element.getAttribute("aria-label") || element.innerText || element.tagName).trim().split("\n")[0];
  return { name, visible: outline || ring };
};

for (const width of [360, 1280]) {
  test(`keyboard order and visible focus at ${width}px`, async ({ page }) => {
    await page.setViewportSize({ width, height: 900 });
    await prepare(page, "light");
    await page.goto("/dashboard/ppgnano");
    await expect(page.locator("main h1")).toBeVisible();

    const order: string[] = [];
    for (let step = 0; step < 40; step++) {
      await page.keyboard.press("Tab");
      const focused = await page.evaluate(focusVisible);
      if (focused.name === "body") break;
      expect(focused.visible, `focus ring on "${focused.name}"`).toBe(true);
      order.push(focused.name);
    }
    expect(order[0]).toBe("Pular para o conteúdo");
    expect(order.length).toBeGreaterThanOrEqual(8);
    test.info().annotations.push({ type: "tab order", description: order.join(" → ") });

    await page.goto("/dashboard/ppgnano");
    await expect(page.locator("main h1")).toBeVisible();
    await page.keyboard.press("Tab");
    await expect(page.getByRole("link", { name: "Pular para o conteúdo" })).toBeFocused();
    await page.keyboard.press("Enter");
    await expect(page).toHaveURL(/#conteudo$/);
    await expect(page.locator("main")).toBeFocused();
  });
}

test("route change moves focus to the heading, updates the title and keeps ?lang", async ({ page }) => {
  await page.setViewportSize({ width: 1280, height: 900 });
  await prepare(page, "light");
  await page.goto("/dashboard/ppgnano?lang=en");
  await expect(page).toHaveTitle("Home · PPGNano · ASTAS");
  await page.getByRole("link", { name: "Topics", exact: true }).click();
  await expect(page).toHaveURL(/\/dashboard\/ppgnano\/topicos\?lang=en$/);
  await expect(page.locator("main h1")).toBeFocused();
  await expect(page).toHaveTitle("Topics · PPGNano · ASTAS");
});

test("language and theme switches are remembered", async ({ page }) => {
  await page.setViewportSize({ width: 1280, height: 900 });
  await prepare(page, "light");
  await page.goto("/dashboard/ppgnano");
  await page.getByRole("button", { name: "English" }).click();
  await expect(page.locator("html")).toHaveAttribute("lang", "en");
  await page.getByRole("button", { name: "Use dark theme" }).click();
  await expect(page.locator("html")).toHaveClass(/dark/);
  await page.goto("/dashboard/ppgnano/mundo");
  await expect(page.locator("main h1")).toHaveText("The program in world literature");
  await expect(page.locator("html")).toHaveClass(/dark/);
});

test("phone: bottom bar navigates and the More sheet holds language, theme and method", async ({ page }) => {
  await page.setViewportSize({ width: 360, height: 780 });
  await prepare(page, "light");
  await page.goto("/dashboard/ppgnano");
  const bar = page.getByRole("navigation", { name: "Seções do painel" });
  await bar.getByRole("link", { name: "Trabalhos" }).click();
  await expect(page.locator("main h1")).toHaveText("Trabalhos");
  await expect(bar.getByRole("link", { name: "Trabalhos" })).toHaveAttribute("aria-current", "page");
  await page.getByRole("button", { name: "Mais" }).click();
  const sheet = page.getByRole("dialog");
  await expect(sheet.getByRole("link", { name: "Como foi feito" })).toBeVisible();
  await expect(sheet.getByRole("button", { name: "English" })).toBeVisible();
  await page.keyboard.press("Escape");
  await expect(sheet).toBeHidden();
  const space = await page.evaluate(() => ({
    bar: document.querySelector("nav.fixed")!.getBoundingClientRect().height,
    padding: parseFloat(getComputedStyle(document.querySelector("main")!.parentElement!).paddingBottom),
  }));
  expect(space.padding, "content padding covers the bottom bar").toBeGreaterThanOrEqual(space.bar);
});

test("nothing depends on hover: no element is hidden until hovered", async ({ page }) => {
  for (const width of [360, 1280]) {
    await page.setViewportSize({ width, height: 900 });
    await prepare(page, "light");
    await page.goto("/dashboard/ppgnano");
    await expect(page.locator("main h1")).toBeVisible();
    const revealing = await page.evaluate(() => {
      const found: string[] = [];
      const visit = (rules: CSSRuleList) => {
        for (const rule of rules) {
          if (rule instanceof CSSStyleRule && rule.selectorText.includes(":hover")) {
            const base = rule.selectorText.replace(/:hover/g, "").replace(/::?(after|before)/g, "");
            let elements: Element[] = [];
            try {
              elements = [...document.querySelectorAll(base)];
            } catch {
              continue;
            }
            for (const element of elements) {
              const style = getComputedStyle(element);
              if (style.display === "none" || style.visibility === "hidden" || parseFloat(style.opacity) < 0.1) {
                found.push(`${rule.selectorText} on ${element.tagName.toLowerCase()}`);
              }
            }
          }
          if ("cssRules" in rule && (rule as CSSGroupingRule).cssRules) visit((rule as CSSGroupingRule).cssRules);
        }
      };
      for (const sheet of document.styleSheets) visit(sheet.cssRules);
      return found;
    });
    expect(revealing, `${width}px`).toEqual([]);
  }
});

test("prefers-reduced-motion ends every animation and content starts visible", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await prepare(page, "light");
  await page.goto("/dashboard/ppgnano");
  await expect(page.locator("main h1")).toBeVisible();
  const report = await page.evaluate(() => {
    const animated = [...document.querySelectorAll<HTMLElement>("*")].filter((e) => getComputedStyle(e).animationName !== "none");
    return {
      animated: animated.length,
      slow: animated.filter((e) => parseFloat(getComputedStyle(e).animationDuration) * 1000 > 0.01).map((e) => e.className),
      hidden: [...document.querySelectorAll<HTMLElement>("main *")].filter((e) => getComputedStyle(e).display === "none").length,
    };
  });
  test.info().annotations.push({ type: "animated elements", description: String(report.animated) });
  expect(report.slow).toEqual([]);
  expect(report.hidden).toBe(0);
});
