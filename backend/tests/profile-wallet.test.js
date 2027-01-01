const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const vm = require("node:vm");

const script = fs.readFileSync(path.join(__dirname, "../../frontend/js/profile-wallet.js"), "utf8");

async function setup(ui) {
  let start;
  const nodes = Object.fromEntries(["wallet-status", "wallet-address", "wallet-connect", "wallet-disconnect"].map(id => [id, {
    addEventListener(type, fn) { this[type] = fn; }, hidden: false, disabled: false, textContent: ""
  }]));
  const context = {
    window: {}, getTonConnectUI: () => ui, t: key => key,
    document: { getElementById: id => nodes[id], addEventListener: (_, fn) => { start = fn; } },
  };
  vm.runInNewContext(script, context);
  start();
  await new Promise(resolve => setImmediate(resolve));
  return {nodes, context};
}

test("profile reuses the payment wallet, restores, connects and disconnects", async () => {
  let changed;
  const ui = {
    connected: false, wallet: null, connectionRestored: Promise.resolve(),
    onStatusChange(fn) { changed = fn; },
    async connectWallet() { this.connected = true; this.wallet = {account: {address: "0:example"}}; changed(); },
    async disconnect() { this.connected = false; this.wallet = null; changed(); },
  };
  const {nodes, context} = await setup(ui);
  assert.equal(nodes["wallet-status"].textContent, "wallet_disconnected");
  await nodes["wallet-connect"].click();
  assert.equal(nodes["wallet-status"].textContent, "wallet_connected");
  assert.equal(nodes["wallet-address"].textContent, "0:example");
  assert.equal(nodes["wallet-connect"].hidden, true);
  context.window.refreshProfileWallet();
  await nodes["wallet-disconnect"].click();
  assert.equal(nodes["wallet-disconnect"].hidden, true);
  assert.equal(nodes["wallet-address"].textContent, "");
});

test("connection errors are visible and do not report a connected wallet", async () => {
  const ui = {connected: false, onStatusChange() {}, async connectWallet() { throw Error("declined"); }};
  const {nodes} = await setup(ui);
  await nodes["wallet-connect"].click();
  assert.equal(nodes["wallet-status"].textContent, "wallet_error");
  assert.equal(nodes["wallet-address"].hidden, true);
  assert.equal(nodes["wallet-connect"].disabled, false);
});
