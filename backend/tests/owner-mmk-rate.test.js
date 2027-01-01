const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

test("owner can load and save the TON rate", async () => {
  const nodes = {};
  const element = id => nodes[id] ||= {listeners: {}, addEventListener(name, fn) { this.listeners[name] = fn; }};
  const button = {disabled: true};
  const rateInput = {value: ""};
  const rateForm = element("owner-mmk-rate");
  rateForm.elements = {namedItem: () => rateInput};
  rateForm.querySelector = () => button;
  const search = element("owner-mmk-search");
  search.closest = () => ({hidden: false});
  search.elements = {namedItem: () => element("user-input")};
  const requests = [];
  const context = {
    document: {getElementById: element},
    adminText: text => text,
    fetch: async (url, options) => {
      requests.push([url, options]);
      return {ok: true, json: async () => ({rate_mmk_per_ton: options.body ? 5100 : 4300})};
    },
    window: {},
  };
  vm.runInNewContext(fs.readFileSync(path.join(__dirname, "../../frontend/js/owner-mmk.js"), "utf8"), context);
  await new Promise(resolve => setImmediate(resolve));
  assert.equal(rateInput.value, 4300);
  assert.equal(button.disabled, false);
  rateInput.value = "5100";
  await rateForm.listeners.submit({preventDefault() {}});
  assert.equal(requests[1][0], "/admin/mmk-rate");
  assert.equal(JSON.parse(requests[1][1].body).rate_mmk_per_ton, 5100);
  assert.equal(element("owner-mmk-rate-status").textContent, "TON rate saved.");
});
