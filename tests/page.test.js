// Tests for the firmware page (site/index.html), in a real browser with a pretend GitHub.
// Run with:  node tests/page.test.js   (needs Playwright; nothing here touches the internet)
const { chromium } = require("playwright");
const fs = require("fs"), path = require("path"), assert = require("assert");

const SITE = path.join(__dirname, "..", "site");
const PAGE = "https://mustangwayrobots.github.io/BotBench/";
const TYPES = { ".js": "text/javascript", ".css": "text/css", ".html": "text/html" };
const V = (n) => String(n).repeat(40);
const build = (n, project) => ({ id: "b" + n, project, built: `2026-12-2${n}T10:00:00+00:00`, message: "message " + n, commit: "abc123" + n, manifest: `firmware/b${n}/manifest.json`, bytes: 1 });

let browser;
const tests = [];
const test = (name, run) => tests.push({ name, run });

// github: { api: () => version or null, versions: { ref: [builds] }, down, copies: { "sam/botbench": true } }
async function open(url, github, size) {
  const context = await browser.newContext({ viewport: size || { width: 1366, height: 641 } });
  const page = await context.newPage();
  await page.clock.install({ time: new Date("2026-12-24T10:00:00Z") });
  const asked = [], errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  await context.route("**/*", (route) => {
    const u = new URL(route.request().url()), headers = { "access-control-allow-origin": "*" };
    const reply = (status, body) => route.fulfill({ status, body: typeof body === "string" ? body : JSON.stringify(body), headers });
    if (u.host === "mustangwayrobots.github.io") {
      const f = u.pathname.replace("/BotBench/", "") || "index.html";
      if (f === "demos/list.json") return github.demos ? reply(200, github.demos) : reply(404, "");
      const file = path.join(SITE, f);
      return fs.existsSync(file) ? route.fulfill({ body: fs.readFileSync(file), contentType: TYPES[path.extname(file)] }) : reply(404, "");
    }
    if (u.host.includes("github")) asked.push(u.host + u.pathname);
    if (github.down) return github.down === "abort" ? route.abort() : reply(github.down, "no");
    if (u.host === "api.github.com") { const v = github.api && github.api(); return v ? reply(200, v) : reply(403, "{}"); }
    if (u.host === "raw.githubusercontent.com") {
      const [, owner, repo, ref, ...rest] = u.pathname.split("/");
      if (rest[0] === "AGENTS.md") return reply((github.copies || {})[owner + "/" + repo] ? 200 : 404, "x");
      const list = (github.versions || {})[ref];
      if (!list) return reply(404, "");
      if (rest[1] === "list.json") return reply(200, list);
      return list.some((i) => i.id === rest[1]) ? reply(200, { builds: [] }) : reply(404, "");
    }
    return route.abort();
  });
  await page.goto(url);
  await page.waitForFunction(() => ["who", "empty", "picker"].some((id) => !document.getElementById(id).hidden));
  const see = () => page.evaluate(() => {
    const seen = (id) => { const e = document.getElementById(id); return e.hidden ? null : e.innerText.trim(); };
    return { who: seen("who"), empty: seen("empty"), picker: seen("picker"), notice: seen("notice"), problem: seen("whoproblem"),
      chosen: document.getElementById("d-project").textContent, manifest: document.getElementById("installer").getAttribute("manifest"),
      title: document.title, url: location.href, user: localStorage.getItem("bb-user"), repo: localStorage.getItem("bb-repo") };
  });
  const wait = async (ms) => { await page.clock.runFor(ms); await page.waitForTimeout(150); };
  const status = (u) => page.evaluate((x) => fetch(x).then((r) => r.status), u);
  return { page, context, asked, errors, see, wait, status };
}

test("a build that arrives while the page is open can be installed", async () => {
  const gh = { api: () => V(1), versions: { [V(1)]: [build(1, "hello")], "gh-pages": [build(1, "hello")] } };
  const t = await open(PAGE + "?u=sam", gh);
  assert.equal((await t.see()).chosen, "hello");
  gh.api = () => V(2);
  gh.versions[V(2)] = gh.versions["gh-pages"] = [build(2, "dance"), build(1, "hello")];
  await t.wait(70000);
  const s = await t.see();
  assert.match(s.notice, /New firmware just arrived: dance/);
  assert.equal(s.chosen, "dance");
  assert.equal(await t.status(s.manifest), 200);
  return t;
});

test("the same, when GitHub's limit is used up", async () => {
  const gh = { api: () => null, versions: { "gh-pages": [build(1, "hello")] } };
  const t = await open(PAGE + "?u=sam", gh);
  gh.versions["gh-pages"] = [build(2, "dance"), build(1, "hello")];
  await t.wait(70000);
  const s = await t.see();
  assert.equal(s.chosen, "dance");
  assert.equal(await t.status(s.manifest), 200);
  return t;
});

test("first day: the 'no firmware' message goes away when the first build arrives", async () => {
  const gh = { api: () => null, versions: {}, copies: { "sam/botbench": true } };
  const t = await open(PAGE + "?u=sam", gh);
  assert.match((await t.see()).empty, /No firmware yet/i);
  gh.versions["gh-pages"] = [build(1, "hello")];
  await t.wait(70000);
  const s = await t.see();
  assert.equal(s.empty, null);
  assert.match(s.picker, /hello/);
  assert.match(s.notice, /just arrived/);
  return t;
});

for (const down of [429, 500, "abort"]) {
  test("a connection problem says so (" + down + ")", async () => {
    const gh = { down };
    const t = await open(PAGE + "?u=sam", gh);
    const s = await t.see();
    assert.match(s.empty, /connection problem/);
    assert.doesNotMatch(s.empty, /Ask the AI to make/);
    gh.down = null; gh.api = () => V(1); gh.versions = { [V(1)]: [build(1, "hello")] };
    await t.page.click("#empty [data-refresh]");
    await t.page.waitForSelector("#picker:not([hidden])");
    assert.equal((await t.see()).empty, null);
    return t;
  });
}

test("a problem while builds are on screen keeps the builds", async () => {
  const gh = { api: () => V(1), versions: { [V(1)]: [build(1, "hello")] } };
  const t = await open(PAGE + "?u=sam", gh);
  gh.down = 500;
  await t.page.click("summary:has-text('Stuck')");
  await t.page.click("details [data-refresh]");
  await t.page.waitForSelector("#notice:not([hidden])");
  const s = await t.see();
  assert.match(s.notice, /still work/);
  assert.match(s.picker, /hello/);
  return t;
});

test("a link from the AI shows its version at once, without asking GitHub's API", async () => {
  const gh = { api: () => { throw new Error("not needed"); }, versions: { [V(2)]: [build(2, "dance")], "gh-pages": [build(1, "hello")] } };
  const t = await open(PAGE + "?u=sam&b=" + V(2), gh);
  const s = await t.see();
  assert.equal(s.chosen, "dance");
  assert.equal(await t.status(s.manifest), 200);
  assert.equal(s.url, PAGE + "?u=sam");
  assert.ok(!t.asked.some((x) => x.startsWith("api.")));
  return t;
});

test("a broken version in the link falls back to the newest", async () => {
  const t = await open(PAGE + "?u=sam&b=" + V(9), { api: () => V(1), versions: { [V(1)]: [build(1, "hello")] } });
  assert.equal((await t.see()).chosen, "hello");
  return t;
});

test("remembers the username and a copy with another name", async () => {
  const gh = { api: () => V(1), versions: { [V(1)]: [build(1, "hello")] } };
  const t = await open(PAGE + "?u=sam&r=my-robot", gh);
  await t.page.goto(PAGE);
  await t.page.waitForSelector("#picker:not([hidden])");
  const s = await t.see();
  assert.deepEqual([s.user, s.repo], ["sam", "my-robot"]);
  assert.ok(t.asked.at(-1).startsWith("raw.githubusercontent.com/sam/my-robot/"));
  await t.page.goto(PAGE + "?u=sam");
  await t.page.waitForSelector("#picker:not([hidden])");
  assert.equal((await t.see()).repo, "botbench");
  return t;
});

test("username box: explains what's wrong, and accepts pasted links", async () => {
  const gh = { api: () => V(1), versions: { [V(1)]: [build(1, "hello")] }, copies: { "sam/botbench": true, "sam/my-robot": true } };
  const t = await open(PAGE, gh);
  const type = async (text) => { await t.page.fill("#whouser", text); await t.page.click("#whoform button"); await t.page.waitForTimeout(150); return (await t.see()).problem; };
  assert.match(await type(""), /first/);
  assert.match(await type("sam@school.org"), /email/);
  assert.match(await type("sam builds"), /isn't a GitHub username/);
  assert.match(await type("https://example.com/x"), /isn't a GitHub username/);
  assert.match(await type("samm"), /no public copy/);
  assert.match(await type("https://github.com/sam/unknown"), /unknown/);
  for (const [text, want] of [["https://github.com/sam/my-robot", "?u=sam&r=my-robot"], ["@sam", "?u=sam"], ["github.com/sam", "?u=sam"], ["sam.github.io/my-robot/", "?u=sam&r=my-robot"]]) {
    await t.page.goto(PAGE); await t.page.evaluate(() => localStorage.clear()); await t.page.goto(PAGE);
    await t.page.fill("#whouser", text);
    await Promise.all([t.page.waitForURL(PAGE + want), t.page.click("#whoform button")]);
  }
  return t;
});

test("a wrong username in the address says there's no copy", async () => {
  const t = await open(PAGE + "?u=nobody", { api: () => null, versions: {}, copies: {} });
  assert.match((await t.see()).empty, /no public copy/);
  return t;
});

test("the install button is on screen without scrolling, on a Chromebook", async () => {
  const gh = { api: () => V(1), versions: { [V(1)]: [build(1, "hello")] } };
  const t = await open(PAGE + "?u=sam", gh);
  const bottom = async () => (await t.page.locator(".flash-btn").boundingBox()).y + 40;
  await t.page.reload(); await t.page.waitForSelector("#picker:not([hidden])");
  assert.ok(await bottom() < 641, "button is at " + await bottom());
  await t.page.setViewportSize({ width: 375, height: 700 });
  assert.equal(await t.page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true, "no sideways scrolling");
  return t;
});

test("older builds can be picked", async () => {
  const gh = { api: () => V(1), versions: { [V(1)]: [build(2, "dance"), build(1, "hello")] } };
  const t = await open(PAGE + "?u=sam", gh);
  await t.page.click("#older summary");
  await t.page.selectOption("#project", "hello");
  const s = await t.see();
  assert.equal(s.chosen, "hello");
  assert.match(s.manifest, /firmware\/b1\//);
  assert.match(s.picker, /Older build/i);
  return t;
});

test("stops checking after 10 minutes", async () => {
  const gh = { api: () => V(1), versions: { [V(1)]: [build(1, "hello")], "gh-pages": [build(1, "hello")] } };
  const t = await open(PAGE + "?u=sam", gh);
  for (let i = 0; i < 12; i++) await t.wait(60000);
  const before = t.asked.length;
  assert.ok(before <= 14, before + " requests in 12 minutes");
  await t.wait(300000);
  assert.equal(t.asked.length, before);
  return t;
});

test("demos: no username, no GitHub, nothing remembered", async () => {
  const demo = (n) => ({ ...build(1, n), id: n, message: n + " demo", manifest: `demos/${n}/manifest.json` });
  const t = await open(PAGE + "?demo", { demos: [demo("servo"), demo("hello")] });
  let s = await t.see();
  assert.equal(s.chosen, "servo");
  await t.page.selectOption("#demo", "hello");
  s = await t.see();
  assert.deepEqual([s.chosen, s.manifest, s.user], ["hello", "demos/hello/manifest.json", null]);
  assert.deepEqual(t.asked, []);
  await t.page.goto(PAGE + "?demo");
  return t;
});

test("demos: none yet", async () => {
  const t = await open(PAGE + "?demo", {});
  assert.match((await t.see()).empty, /No demos yet/i);
  return t;
});

test("the board help pop-up is about BotBench", async () => {
  const t = await open(PAGE, {});
  await t.page.evaluate(() => import("/BotBench/assets/esp-web-tools/no-port-picked-DPUnbpty.js").then((m) => m.openNoPortPickedDialog(() => {})));
  const text = await t.page.locator("ewt-no-port-picked-dialog").evaluate((e) => e.updateComplete.then(() => e.shadowRoot.textContent));
  assert.match(text, /Button 1/);
  assert.doesNotMatch(text, /sudo|driver/i);
  return t;
});

// Runs the real installer against a pretend board, and reports what it would do to the board's memory.
async function install(manifest) {
  const t = await open(PAGE, {});
  await t.page.evaluate(async (m) => {
    const did = window.did = { erased: false, wrote: null };
    // The installer puts its ESP32 driver here just before using it.
    Object.defineProperty(window, "esploader", { set(d) {
      d.main = async () => { d.chip = { CHIP_NAME: "ESP32-S3" }; };
      d.flashId = d.after = async () => {};
      d.eraseFlash = async () => { did.erased = true; };
      d.writeFlash = async (o) => { did.wrote = o.fileArray.map((f) => [f.address, f.data.length]); };
    } });
    const { EwtInstallDialog } = await import("/BotBench/assets/esp-web-tools/install-dialog-ChRWE6GU.js");
    const dialog = new EwtInstallDialog();
    dialog.port = { readable: {}, writable: {}, getInfo: () => ({}), close: async () => {}, open: async () => {}, setSignals: async () => {} };
    for (const p of m.builds[0].parts) p.path = URL.createObjectURL(new Blob([new Uint8Array(p.size)]));
    dialog.manifestPath = URL.createObjectURL(new Blob([JSON.stringify({ name: "x", version: "1", new_install_improv_wait_time: 0, ...m })]));
    document.body.append(dialog);
  }, manifest);
  const dialog = t.page.locator("ewt-install-dialog");
  await dialog.locator("ew-list-item", { hasText: "Install x" }).click();
  const warning = await dialog.evaluate((e) => e.updateComplete.then(() => e.shadowRoot.textContent));
  await dialog.locator("ew-text-button", { hasText: "Install" }).click();
  await t.page.waitForFunction(() => window.did.wrote);
  return { t, warned: /will be erased/.test(warning), ...(await t.page.evaluate(() => window.did)) };
}

test("installing keeps what a project saved on the board", async () => {
  const parts = [[0, 20480], [0x8000, 4096], [0xe000, 4096], [0x10000, 368640]];
  const r = await install({ botbench_keep_saved: true, builds: [{ chipFamily: "ESP32-S3", parts: parts.map(([offset, size]) => ({ offset, size })) }] });
  assert.deepEqual([r.warned, r.erased, r.wrote], [false, false, parts]);
  return r.t;
});

test("an older build still installs the old way", async () => {
  const r = await install({ builds: [{ chipFamily: "ESP32-S3", parts: [{ offset: 0, size: 8192 }] }] });
  assert.deepEqual([r.warned, r.erased, r.wrote], [true, true, [[0, 8192]]]);
  return r.t;
});

(async () => {
  browser = await chromium.launch();
  let failed = 0;
  const only = process.argv[2];
  for (const { name, run } of tests) {
    if (only && !name.includes(only)) continue;
    try {
      const t = await run();
      assert.deepEqual(t.errors, [], "errors on the page");
      await t.context.close();
      console.log("ok    " + name);
    } catch (e) { failed++; console.log("FAIL  " + name + "\n      " + String(e.message).split("\n").slice(0, 12).join("\n      ")); }
  }
  await browser.close();
  console.log(failed ? failed + " failed" : "all passed");
  process.exit(failed ? 1 : 0);
})();
