const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const vm = require("node:vm");

const script = fs.readFileSync(path.join(__dirname, "../../frontend/js/owner-panel.js"), "utf8");

async function render(initData, response) {
  const card = { hidden: true };
  let start;
  let requests = 0;
  const context = {
    document: {
      addEventListener(event, callback) { if (event === "DOMContentLoaded") start = callback; },
      getElementById() { return card; },
    },
    window: { Telegram: { WebApp: { initData } } },
    fetch: async (url, options) => {
      requests++;
      assert.equal(url, "/api/owner/access");
      assert.equal(options.headers["X-Telegram-Init-Data"], initData);
      if (response instanceof Error) throw response;
      return response;
    },
  };
  vm.runInNewContext(script, context);
  start();
  await new Promise(resolve => setImmediate(resolve));
  return { card, requests };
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
