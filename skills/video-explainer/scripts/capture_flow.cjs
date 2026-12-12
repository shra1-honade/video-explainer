// Drive a real product through a workflow and save one retina PNG per `shot`, plus a manifest of
// where every marked element sits (PNG pixels), so graphics can aim cursors, highlights,
// and camera pushes at the exact control. Run through capture.py --flow (it finds Chrome and puppeteer).
// usage: node capture_flow.cjs FLOW.json OUT_DIR CHROME_PATH
const fs = require("fs");
const path = require("path");
const puppeteer = require("puppeteer-core");

const [flowPath, outDir, chromePath] = process.argv.slice(2);
const flow = JSON.parse(fs.readFileSync(flowPath, "utf8"));
const [vw, vh] = flow.viewport || [1280, 800];
const scale = flow.scale || 2;

// "text=Sign up" -> puppeteer text selector; "aria=Submit" -> accessible-name selector; else CSS.
const sel = (s) =>
  s.startsWith("text=") ? `::-p-text(${s.slice(5)})` : s.startsWith("aria=") ? `::-p-aria(${s.slice(5)})` : s;

async function box(page, s) {
  const el = await page.waitForSelector(sel(s), { visible: true, timeout: flow.timeout || 10000 });
  await el.scrollIntoView();
  const b = await el.boundingBox();
  if (!b) throw new Error(`no box for ${s}`);
  return { el, b };
}

// Read width/height from the PNG header so the manifest matches the real file exactly.
const pngSize = (f) => { const h = fs.readFileSync(f).subarray(16, 24); return [h.readUInt32BE(0), h.readUInt32BE(4)]; };

async function settle(page, ms = 300) {
  await page.evaluate(() => document.fonts && document.fonts.ready).catch(() => {});
  await new Promise((r) => setTimeout(r, ms));
}

async function hide(page, list) {
  if (!list || !list.length) return;
  await page.addStyleTag({ content: list.map((s) => `${s}{display:none!important}`).join("\n") }).catch(() => {});
}

(async () => {
  const args = ["--hide-scrollbars", "--no-sandbox", "--disable-dev-shm-usage"];
  const proxy = process.env.HTTPS_PROXY || process.env.https_proxy;
  if (proxy && flow.proxy !== false) args.push(`--proxy-server=${proxy}`);
  const browser = await puppeteer.launch({ executablePath: chromePath, headless: true, args, acceptInsecureCerts: !!flow.insecure });
  const page = await browser.newPage();
  await page.setViewport({ width: vw, height: vh, deviceScaleFactor: scale });
  if (flow.colorScheme) await page.emulateMediaFeatures([{ name: "prefers-color-scheme", value: flow.colorScheme }]);
  page.setDefaultTimeout(flow.timeout || 10000);

  const manifest = { url: flow.url, viewport: [vw, vh], scale, shots: [] };
  if (flow.url) {
    await page.goto(flow.url, { waitUntil: "networkidle2", timeout: 45000 });
    await hide(page, flow.hide);
    await settle(page, flow.settle || 500);
  }

  for (const [i, step] of (flow.steps || []).entries()) {
    const label = `step ${i + 1} ${JSON.stringify(step)}`;
    try {
      if (step.goto) {
        await page.goto(step.goto, { waitUntil: "networkidle2", timeout: 45000 });
        await hide(page, flow.hide);
        await settle(page, flow.settle || 500);
      } else if (step.click) {
        const { el } = await box(page, step.click);
        await el.click();
        await settle(page, step.after || 600);
      } else if (step.hover) {
        const { el } = await box(page, step.hover);
        await el.hover();
        await settle(page, step.after || 300);
      } else if (step.type) {
        const [s, text] = step.type;
        const { el } = await box(page, s);
        await el.click({ count: 3 });
        await el.type(text, { delay: step.delay || 0 });
        await settle(page, step.after || 200);
      } else if (step.press) {
        await page.keyboard.press(step.press);
        await settle(page, step.after || 600);
      } else if (step.select) {
        await page.select(sel(step.select[0]), step.select[1]);
        await settle(page, step.after || 200);
      } else if (step.scroll !== undefined) {
        if (typeof step.scroll === "number") await page.evaluate((y) => window.scrollTo(0, y), step.scroll);
        else await (await box(page, step.scroll)).el.evaluate((n) => n.scrollIntoView({ block: "center" }));
        await settle(page, step.after || 400);
      } else if (step.wait !== undefined) {
        if (typeof step.wait === "number") await settle(page, step.wait);
        else await page.waitForSelector(sel(step.wait), { visible: true });
      } else if (step.css) {
        await page.addStyleTag({ content: step.css });
      } else if (step.shot) {
        const name = step.shot.replace(/[^a-zA-Z0-9_-]/g, "-");
        const file = path.join(outDir, `${name}.png`);
        await settle(page, step.settle || 250);
        // Crop region in CSS viewport px: an element (+pad, scrolled into view) or the whole viewport.
        // Marks are measured after the crop scroll, without scrolling again, so they stay aligned.
        let clip = { x: 0, y: 0, width: vw, height: vh };
        const pad = step.pad === undefined ? 24 : step.pad;
        if (step.crop) {
          const { b } = await box(page, step.crop);
          clip = { x: Math.max(0, b.x - pad), y: Math.max(0, b.y - pad), width: b.width + 2 * pad, height: b.height + 2 * pad };
        }
        const marks = {};
        for (const m of step.mark || []) {
          const el = await page.waitForSelector(sel(m), { visible: true });
          const b = el && (await el.boundingBox());
          if (!b) throw new Error(`no box for mark ${m}`);
          marks[m] = b;
        }
        await page.screenshot({ path: file, clip: step.full ? undefined : clip, fullPage: !!step.full, captureBeyondViewport: !!step.crop });
        // Convert CSS-viewport boxes to PNG pixel boxes inside this crop.
        const toPng = (b) => {
          const x = Math.round((b.x - (step.full ? 0 : clip.x)) * scale), y = Math.round((b.y - (step.full ? 0 : clip.y)) * scale);
          const w = Math.round(b.width * scale), h = Math.round(b.height * scale);
          return { x, y, w, h, cx: x + Math.round(w / 2), cy: y + Math.round(h / 2) };
        };
        const entry = {
          name, file: path.basename(file),
          size: pngSize(file),
          marks: Object.fromEntries(Object.entries(marks).map(([k, b]) => [k, toPng(b)])),
        };
        manifest.shots.push(entry);
        console.log(`shot ${entry.file} ${entry.size[0]}x${entry.size[1]} marks=${Object.keys(entry.marks).length}`);
      } else {
        throw new Error("unknown step");
      }
    } catch (e) {
      // Save what the page looked like so the failure is debuggable, then stop.
      const dbg = path.join(outDir, `_failed-step-${i + 1}.png`);
      await page.screenshot({ path: dbg }).catch(() => {});
      console.error(`FAILED ${label}: ${e.message}\nSaw: ${dbg}`);
      fs.writeFileSync(path.join(outDir, "flow.json"), JSON.stringify(manifest, null, 2));
      await browser.close();
      process.exit(2);
    }
  }
  fs.writeFileSync(path.join(outDir, "flow.json"), JSON.stringify(manifest, null, 2));
  await browser.close();
})().catch((e) => {
  console.error(e.message);
  process.exit(1);
});
