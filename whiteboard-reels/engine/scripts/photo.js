#!/usr/bin/env node
// Photo post for a reel: node photo.js <project>  ->  <project>/out/<name>-photo.png (1080x1350, 4:5).
// Reads <project>/photo.json: {brand, title, stat: {value, pct, text, color}, points: [{head, body, color}],
// takeaway, footer, sources}; brand is an optional page name for the header (none by default). Prints WARN for text that spills off the card, crowds the takeaway, or is not English.
const fs = require("fs");
const path = require("path");
const puppeteer = require("puppeteer-core");

const project = path.resolve(process.argv[2] || ".");
const cfgPath = path.join(project, "photo.json");
if (!fs.existsSync(cfgPath)) { console.error(`missing ${cfgPath}`); process.exit(1); }
const photo = JSON.parse(fs.readFileSync(cfgPath, "utf8"));
const reel = fs.existsSync(path.join(project, "config.json")) ? JSON.parse(fs.readFileSync(path.join(project, "config.json"), "utf8")) : {};
const name = reel.name || path.basename(project);

function findChrome() {
  const c = [process.env.CHROME_PATH,
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/usr/bin/google-chrome", "/usr/bin/google-chrome-stable", "/usr/bin/chromium", "/usr/bin/chromium-browser",
    "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe"].filter(Boolean);
  const hit = c.find(p => fs.existsSync(p));
  if (!hit) { console.error("Chrome not found. Set CHROME_PATH=/path/to/chrome"); process.exit(1); }
  return hit;
}

(async () => {
  const browser = await puppeteer.launch({
    executablePath: findChrome(), headless: "new",
    args: ["--no-first-run", "--hide-scrollbars", "--force-device-scale-factor=1", "--allow-file-access-from-files"],
  });
  const page = await browser.newPage();
  const errors = [];
  page.on("pageerror", e => errors.push(e.message));
  await page.setViewport({ width: 1080, height: 1350 });
  await page.goto("file://" + path.join(__dirname, "photo.html"), { waitUntil: "load" });
  await page.evaluate(() => document.fonts.load("700 40px Caveat"));
  const warn = await page.evaluate(cfg => window.build(cfg), photo);
  await page.evaluate(() => document.fonts.ready);
  fs.mkdirSync(path.join(project, "out"), { recursive: true });
  const file = path.join(project, "out", `${name}-photo.png`);
  await (await page.$("#post")).screenshot({ path: file });
  await browser.close();
  errors.forEach(e => console.log("WARN page error:", e));
  warn.forEach(w => console.log("WARN", w));
  console.log("photo", file);
  process.exit(errors.length || warn.length ? 2 : 0);
})();
