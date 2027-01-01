const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const vm = require("node:vm");

const script = fs.readFileSync(path.join(__dirname, "../../frontend/js/owner-panel.js"), "utf8");

async function render(initData, response, sessionResponse = {ok: true}) {
  let click;
  let destination;
  const open = {href: "/admin/panel", addEventListener(event, callback) { click = callback; }};
  const status = {hidden: true};
  const card = { hidden: true, querySelector: selector => selector === "a" ? open : status };
  let start;
  let requests = 0;
  const context = {
    document: {
      addEventListener(event, callback) { if (event === "DOMContentLoaded") start = callback; },
      getElementById() { return card; },
    },
    window: { Telegram: { WebApp: { initData } }, location: {assign(url) { destination = url; }} },
    fetch: async (url, options) => {
      requests++;
      assert.equal(options.headers["X-Telegram-Init-Data"], initData);
      if (url === "/api/owner/session") {
        assert.equal(options.method, "POST");
        assert.equal(options.credentials, "same-origin");
        return sessionResponse;
      }
      assert.equal(url, "/api/owner/access");
      if (response instanceof Error) throw response;
      return response;
    },
  };
  vm.runInNewContext(script, context);
  start();
  await new Promise(resolve => setImmediate(resolve));
  return { card, requests, status, open: async () => { await click({preventDefault() {}}); return destination; } };
}

test("only a verified owner response reveals the link", async () => {
  assert.equal((await render("signed", { ok: true, json: async () => ({ owner: true }) })).card.hidden, false);
  assert.equal((await render("signed", { ok: true, json: async () => ({ owner: false }) })).card.hidden, true);
  assert.equal((await render("signed", { ok: false })).card.hidden, true);
  assert.equal((await render("signed", new Error("network error"))).card.hidden, true);
  const absent = await render("", {});
  assert.equal(absent.card.hidden, true);
  assert.equal(absent.requests, 0);
});


test("the owner enters the panel only after sign-in succeeds", async () => {
  const verified = {ok: true, json: async () => ({owner: true})};
  const ok = await render("signed", verified);
  assert.equal(await ok.open(), "/admin/panel");
  const expired = await render("signed", verified, {ok: false});
  assert.equal(await expired.open(), undefined);
  assert.equal(expired.status.hidden, false);
});
