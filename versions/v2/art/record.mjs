// Records one scripted lap of a Hairline figure into frames-<name>.json.
// The figure is interactive (hairline answers a real pointer); GitHub shows
// README images as plain <img>, so we drive the pointer on a fixed timeline,
// sample the drawing, and scripts/build.py turns the frames into an SVG.
//
//   node art/record.mjs yard        (needs playwright-core from %LOCALAPPDATA%\hairline-look and Chrome)
import { createRequire } from "node:module";
import { writeFileSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const cache = process.env.HAIRLINE_LOOK_CACHE || join(process.env.LOCALAPPDATA || "", "hairline-look");
const { chromium } = createRequire(join(cache, "package.json"))("playwright-core");

// Per figure: [ms from start, viewBox point or null to leave], and the lap length.
// The points sit over parts of the rest pose (bay tops, bearings on the sea).
const LAPS = {
  // crane picks bay 2, then bay 5, then goes home to bay 3
  yard: { script: [[1000, [178, 149]], [4600, [245, 200]], [8600, null]], length: 11800 },
};
const name = process.argv[2] || "yard";
const { script: SCRIPT, length: LENGTH } = LAPS[name];
const FPS = 30;

const browser = await chromium.launch({ channel: "chrome" }).catch(() => chromium.launch());
const page = await browser.newPage({ viewport: { width: 900, height: 900 } });
await page.goto(pathToFileURL(join(here, `hairline-${name}.html`)).href + "?theme=light");
await page.waitForTimeout(1500);

const box = await page.evaluate(() => {
  const r = document.querySelector("[data-hairline] svg, svg").getBoundingClientRect();
  return { x: r.left, y: r.top, w: r.width, h: r.height };
});
const toPage = ([vx, vy]) => [box.x + (vx / 400) * box.w, box.y + (vy / 320) * box.h];

// Start sampling inside the page, then play the script with the real mouse.
await page.evaluate(({ LENGTH, FPS }) => {
  const svg = document.querySelector("[data-hairline] svg, svg");
  svg.querySelectorAll("*").forEach((el, k) => el.setAttribute("data-k", k));
  const frames = [], t0 = performance.now();
  let last = -1;
  const snap = () => [...svg.querySelectorAll("*")].map((el) => [
    +el.getAttribute("data-k"), +(el.parentElement.getAttribute("data-k") ?? -1), el.tagName,
    el.getAttribute("d") || "", el.getAttribute("class") || "", el.getAttribute("cx") || "", el.getAttribute("cy") || "",
    el.getAttribute("r") || "",
  ]);
  const loop = (now) => {
    const t = now - t0;
    const slot = Math.floor(t / (1000 / FPS));
    if (slot !== last && t <= LENGTH) { last = slot; frames.push([slot * (1000 / FPS), snap(), document.getElementById("read")?.textContent || "rest"]); }
    if (t <= LENGTH) requestAnimationFrame(loop); else window.__frames = frames;
  };
  requestAnimationFrame(loop);
}, { LENGTH, FPS });

const start = Date.now();
await page.mouse.move(box.x + box.w + 60, box.y + box.h + 60);
for (const [at, target] of SCRIPT) {
  await page.waitForTimeout(Math.max(0, at - (Date.now() - start)));
  if (target) { const [x, y] = toPage(target); await page.mouse.move(x, y, { steps: 1 }); }
  else await page.mouse.move(box.x + box.w + 60, box.y + box.h + 60, { steps: 1 });
}
await page.waitForFunction(() => window.__frames, null, { timeout: LENGTH + 5000 });
const frames = await page.evaluate(() => window.__frames);
await browser.close();

writeFileSync(join(here, `frames-${name}.json`), JSON.stringify({ length: LENGTH, frames }));
console.log(`${name}: recorded ${frames.length} frames over ${LENGTH} ms`);
