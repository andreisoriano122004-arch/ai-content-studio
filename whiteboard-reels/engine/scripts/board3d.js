#!/usr/bin/env node
// Renders the 3D whiteboard plate used by engine.html for config "paper": "whiteboard".
//   node board3d.js [width] [height]   ->  ../assets/boards/whiteboard-<width>x<height>.png  (default 1080x1920)
// The board is modelled and lit in three.js (board3d.html) and supersampled 2x, then scaled down with ffmpeg.
const fs = require("fs");
const http = require("http");
const path = require("path");
const { execFileSync } = require("child_process");
const puppeteer = require("puppeteer-core");

const W = +process.argv[2] || 1080, H = +process.argv[3] || 1920;
const outDir = path.join(__dirname, "..", "assets", "boards");
const out = path.join(outDir, `whiteboard-${W}x${H}.png`);
const TYPES = { ".html": "text/html", ".js": "text/javascript" };

function findChrome() {
  const c = [process.env.CHROME_PATH, "/usr/bin/google-chrome", "/usr/bin/google-chrome-stable", "/usr/bin/chromium", "/usr/bin/chromium-browser",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe"].filter(Boolean);
  const hit = c.find(p => fs.existsSync(p));
  if (!hit) { console.error("Chrome not found. Set CHROME_PATH=/path/to/chrome"); process.exit(1); }
  return hit;
}

(async () => {
  // ES modules do not load from file://, so serve this folder on a local port for the render.
  const server = http.createServer((req, res) => {
    if (req.url === "/favicon.ico") { res.writeHead(204); return res.end(); }
    const p = path.join(__dirname, decodeURIComponent(req.url.split("?")[0]));
    if (!p.startsWith(__dirname) || !fs.existsSync(p)) { res.writeHead(404); return res.end(); }
    res.writeHead(200, { "Content-Type": TYPES[path.extname(p)] || "application/octet-stream" });
    fs.createReadStream(p).pipe(res);
  }).listen(0, "127.0.0.1");
  await new Promise(r => server.on("listening", r));
  const browser = await puppeteer.launch({ executablePath: findChrome(), headless: "new",
    args: ["--no-first-run", "--hide-scrollbars", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
  const page = await browser.newPage();
  const errors = [];
  page.on("pageerror", e => errors.push(e.message));
  page.on("console", m => { if (m.type() === "error") errors.push(m.text()); });
  await page.setViewport({ width: W, height: H, deviceScaleFactor: 2 });
  await page.goto(`http://127.0.0.1:${server.address().port}/board3d.html?w=${W}&h=${H}&dpr=2`);
  const done = await page.waitForFunction("window.BOARD_DONE === true", { timeout: 180000 }).then(() => true, () => false);
  if (!done) errors.push("board3d.html did not finish rendering");
  if (errors.length) { console.error(errors.join("\n")); process.exit(1); }
  fs.mkdirSync(outDir, { recursive: true });
  const tmp = out.replace(/\.png$/, "@2x.png");
  await page.screenshot({ path: tmp });
  await browser.close(); server.close();
  execFileSync("ffmpeg", ["-loglevel", "error", "-y", "-i", tmp, "-vf", `scale=${W}:${H}:flags=lanczos`, out]);
  fs.unlinkSync(tmp);
  console.log("board", out);
})();
