const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const root = path.join(__dirname, "../..");
const script = fs.readFileSync(path.join(root, "frontend/js/mmk-profile.js"), "utf8");
const localeContext = {window: {}};
vm.runInNewContext(fs.readFileSync(path.join(root, "frontend/js/locales.js"), "utf8"), localeContext);

function fixture() {
  class Element {
    constructor() { this.children = []; this.dataset = {}; this.listeners = {}; this.hidden = false; }
    addEventListener(type, callback) { this.listeners[type] = callback; }
    setAttribute(name, value) { this[name] = value; }
    replaceChildren(...children) { this.children = children; }
    append(...children) { this.children.push(...children); }
  }
  const nodes = {};
  const get = id => nodes[id] ||= new Element();
  get("profile").classList = {contains: () => true};
  get("mmk-spend").valueAsNumber = 4300;
  const window = {};
  let response;
  let language = "en";
  const context = {
    window,
    document: {getElementById: get, createElement: () => new Element(), addEventListener() {}},
    getTonConnectUI: () => ({wallet: {account: {chain: "-239", address: "user-wallet"}}}),
    getAuthHeaders: () => ({"X-Telegram-Init-Data": "fixture"}),
    crypto: {randomUUID: () => "fixture-id"},
    setInterval() {},
    t: (key, values = {}) => (localeContext.window.moreStarsLocales[language][key] || key)
      .replace(/\{(\w+)\}/g, (_, name) => String(values[name] ?? "")),
    fetch: (...args) => response(...args),
  };
  vm.runInNewContext(script, context);
  const entry = (status, extra = {}) => ({
    id: "purchase", kind: "purchase", delta_mmk: -4300, balance_after_mmk: 0,
    amount_nano: "1000000000", destination: "user-wallet", transfer_ref: "reference", status, ...extra,
  });
  const view = item => ({balance_mmk: 0, rate_mmk_per_ton: 4300, purchase_available: true,
    pending_purchase: ["queued", "submitted"].includes(item.status) ? item.id : null, entries: [item]});
  return {get, window, entry, view, setResponse: fn => {response = fn;}, setLanguage: lang => {language = lang;}};
}

test("TON progress reflects server states and makes stale data visible", async () => {
  const f = fixture();
  const load = async item => {
    f.setResponse(async () => ({ok: true, json: async () => f.view(item)}));
    await f.window.mmkProfile.load();
  };
  const steps = () => f.get("mmk-progress-steps").children.map(step => step.dataset.state);
  await load(f.entry("queued", {waiting_funds: true}));
  assert.equal(f.get("mmk-progress").hidden, false);
  assert.match(f.get("mmk-progress-summary").textContent, /Waiting for funds/);
  assert.deepEqual(steps(), ["done", "active", "waiting"]);
  assert.equal(f.get("mmk-progress-address").textContent, "user-wallet");
  assert.match(f.get("mmk-progress-reference").textContent, /reference/);
  await load(f.entry("submitted"));
  assert.match(f.get("mmk-progress-summary").textContent, /Checking/);
  assert.deepEqual(steps(), ["done", "active", "waiting"]);
  await load(f.entry("review"));
  assert.match(f.get("mmk-progress-summary").textContent, /review/);
  assert.deepEqual(steps(), ["done", "attention", "attention"]);
  await load(f.entry("refunded"));
  assert.match(f.get("mmk-progress-summary").textContent, /returned/);
  assert.deepEqual(steps(), ["done", "stopped", "stopped"]);
  await load(f.entry("refunded", {refund_reason: "queue_timeout"}));
  assert.match(f.get("mmk-progress-summary").textContent, /within one minute/);
  await load(f.entry("sent"));
  assert.match(f.get("mmk-progress-summary").textContent, /confirmed/);
  assert.deepEqual(steps(), ["done", "done", "done"]);
  await load(f.entry("unexpected"));
  assert.deepEqual(steps(), ["unknown", "unknown", "unknown"]);
  f.setResponse(async () => { throw new Error("offline"); });
  await f.get("mmk-progress-refresh").listeners.click();
  assert.equal(f.get("mmk-progress-warning").hidden, false);
  assert.match(f.get("mmk-progress-warning").textContent, /could not be loaded/);
  f.setLanguage("my");
  f.window.mmkProfile.render();
  assert.equal(f.get("mmk-progress-warning").textContent,
    localeContext.window.moreStarsLocales.my.mmk_progress_stale);
  await load(f.entry("queued"));
  assert.equal(f.get("mmk-progress-warning").hidden, true);
});

test("MMK input shows the TON quote and enforces the purchase minimum", async () => {
  const f = fixture();
  f.setResponse(async () => ({ok: true, json: async () => ({
    balance_mmk: 4300, rate_mmk_per_ton: 4300, min_purchase_mmk: 430,
    purchase_available: true, pending_purchase: null, entries: [],
  })}));
  await f.window.mmkProfile.load();
  const amount = f.get("mmk-spend");
  amount.valueAsNumber = 429;
  amount.listeners.input();
  assert.equal(f.get("mmk-buy-button").disabled, true);
  amount.valueAsNumber = 430;
  amount.listeners.input();
  assert.equal(f.get("mmk-quote").textContent, "You receive: 0.1 TON");
  assert.equal(f.get("mmk-buy-button").disabled, false);
});

test("accepted purchase remains visible if the next balance refresh fails", async () => {
  const f = fixture();
  const purchase = f.entry("queued");
  f.setResponse(async () => ({ok: true, json: async () => ({
    balance_mmk: 4300, rate_mmk_per_ton: 4300, purchase_available: true, pending_purchase: null, entries: [],
  })}));
  await f.window.mmkProfile.load();
  f.get("mmk-buy").listeners.submit({preventDefault() {}});
  f.setResponse(async (url) => {
    if (url === "/api/mmk/purchases") return {ok: true, json: async () => purchase};
    throw new Error("offline");
  });
  await f.get("mmk-confirm").listeners.click();
  assert.equal(f.get("mmk-balance").textContent, "—");
  assert.equal(f.get("mmk-progress").hidden, false);
  assert.match(f.get("mmk-progress-summary").textContent, /Waiting to send/);
  assert.equal(f.get("mmk-progress-warning").hidden, false);
  assert.equal(f.get("mmk-buy-button").disabled, true);
});

test("a changed rate is shown and the customer must confirm again", async () => {
  const f = fixture();
  const balance = rate => ({balance_mmk: 10000, rate_mmk_per_ton: rate, min_purchase_mmk: rate / 10,
    purchase_available: true, pending_purchase: null, entries: []});
  f.setResponse(async () => ({ok: true, json: async () => balance(4300)}));
  await f.window.mmkProfile.load();
  f.get("mmk-buy").listeners.submit({preventDefault() {}});
  f.setResponse(async (url, options) => {
    if (url === "/api/mmk/purchases") {
      assert.equal(JSON.parse(options.body).expected_rate_mmk_per_ton, 4300);
      return {ok: false, status: 409, json: async () => ({detail: "ton_rate_changed"})};
    }
    return {ok: true, json: async () => balance(5000)};
  });
  await f.get("mmk-confirm").listeners.click();
  assert.equal(f.get("mmk-confirmation").hidden, true);
  assert.match(f.get("mmk-status").textContent, /rate changed/);
  assert.equal(f.get("mmk-rate").textContent, "1 TON = 5,000 MMK");
  assert.equal(f.get("mmk-quote").textContent, "You receive: 0.86 TON");
});
