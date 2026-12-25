// Download the Edge Unit GrabCAD models with Chrome (playwright-core).
//
//   node fetch_models.mjs login     opens a visible Chrome window; YOU sign in to GrabCAD, then close it
//   node fetch_models.mjs download  visible window (GrabCAD blocks headless): downloads each model's files into ../parts/
//
// The sign-in is kept in ./.grabcad-profile (not committed). The script never sees or types a password.
// It stops on any CAPTCHA or bot check instead of trying to get past it.
import { chromium } from "playwright-core";
import { existsSync, mkdirSync, writeFileSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const PROFILE = path.join(here, ".grabcad-profile");
const OUT = path.join(here, "..", "parts");
const CHROME = [
  path.join(process.env.LOCALAPPDATA || "", "Google/Chrome/Application/chrome.exe"),
  "C:/Program Files/Google/Chrome/Application/chrome.exe",
].find(existsSync);

// name -> GrabCAD library page (see ../README.md)
const MODELS = {
  "01-raspberry-pi-4b": "https://grabcad.com/library/raspberry-pi-4-model-b-1",
  "01b-raspberry-pi-zero-2w": "https://grabcad.com/library/raspberry-pi-zero-2-w-1",
  "02-usb-rs485-isolated": "https://grabcad.com/library/converter-usb-to-rs232-485-ttl-1",
  "02b-usb-rs485-dongle": "https://grabcad.com/library/usb-to-rs485-converter-adapter-modbus-1",
  "03-ds3231-rtc": "https://grabcad.com/library/ds3231-rtc-module-1",
  "04-ip65-box": "https://grabcad.com/library/ip65-waterproof-electronic-junction-box-enclosure-case-outdoor-terminal-cable-ip65-4n45799-1",
  "04b-ip65-box-alt": "https://grabcad.com/library/electrical-box-ip65",
  "05-pg7-gland": "https://grabcad.com/library/pg7-cable-gland-1",
  "08-sct013-ct-clamp": "https://grabcad.com/library/current-sensor-sct013-sensor-de-corriente-1",
  "09-relay-4ch": "https://grabcad.com/library/4-channel-relay-module-5v-no-name-1",
};

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const blocked = async (page) =>
  /captcha|verify you are human|just a moment|access denied/i.test(await page.content());

async function login() {
  const ctx = await chromium.launchPersistentContext(PROFILE, { executablePath: CHROME, headless: false });
  const page = ctx.pages()[0] || (await ctx.newPage());
  await page.goto("https://grabcad.com/community/login?return=true");
  console.log("Sign in to GrabCAD in the Chrome window, then close that window.");
  await new Promise((r) => ctx.on("close", r));
  console.log("Saved sign-in to", PROFILE);
}

async function download() {
  mkdirSync(OUT, { recursive: true });
  const ctx = await chromium.launchPersistentContext(PROFILE, {
    executablePath: CHROME, headless: false, acceptDownloads: true,
  });
  const page = await ctx.newPage();
  const log = [];
  for (const [name, url] of Object.entries(MODELS)) {
    try {
      await page.goto(url, { waitUntil: "domcontentloaded", timeout: 60000 });
      await sleep(2500);
      if (await blocked(page)) { log.push([name, "STOPPED: bot check or CAPTCHA, download by hand", url]); break; }
      if (await page.getByRole("link", { name: /^log in$/i }).first().isVisible().catch(() => false)) {
        log.push([name, "NOT SIGNED IN: run `node fetch_models.mjs login` first", url]); break;
      }
      const [dl] = await Promise.all([
        page.waitForEvent("download", { timeout: 90000 }),
        page.getByText(/download files/i).first().click(),
      ]);
      const file = path.join(OUT, `${name}${path.extname(dl.suggestedFilename()) || ".zip"}`);
      await dl.saveAs(file);
      log.push([name, "OK " + path.basename(file), url]);
    } catch (e) {
      log.push([name, "FAILED: " + String(e.message).split("\n")[0], url]);
    }
    await sleep(4000); // be polite to the site
  }
  await ctx.close();
  const md = ["| Part | Result | Page |", "|---|---|---|", ...log.map((r) => `| ${r.join(" | ")} |`)].join("\n");
  writeFileSync(path.join(OUT, "download-log.md"), `# Download log ${new Date().toISOString()}\n\n${md}\n`);
  console.log(md);
}

if (!CHROME) throw new Error("Chrome not found");
const mode = process.argv[2];
if (mode === "login") await login();
else if (mode === "download") await download();
else console.log("usage: node fetch_models.mjs login|download");
