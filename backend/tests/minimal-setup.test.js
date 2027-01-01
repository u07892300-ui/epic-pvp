const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const vm = require("node:vm");

const html = fs.readFileSync(path.join(__dirname, "../../frontend/index.html"), "utf8");
const source = html.match(/function updatePaymentAvailability\(pkg\) \{[\s\S]*?\n\}/);
assert.ok(source, "Payment availability function exists");

function render(product, controls, capabilities) {
  const ids = ["pay-cryptobot", "pay-sbp", "pay-ton", "pay-stars",
    "fee-crypto", "fee-sbp", "fee-ton", "fee-stars", "payments-unavailable"];
  const nodes = Object.fromEntries(ids.map(id => [id, {style: {}, hidden: true}]));
  const context = {storeControls: controls, paymentCapabilities: capabilities, window: {},
    document: {getElementById: id => nodes[id]}};
  vm.runInNewContext(source[0], context);
  context.updatePaymentAvailability({product_type: product});
  return nodes;
}

test("payments need both provider and the product's delivery setup", () => {
  let nodes = render("stars", {}, {});
  assert.equal(nodes["pay-cryptobot"].style.display, "none");
  assert.equal(nodes["pay-stars"].style.display, "none");
  assert.equal(nodes["payments-unavailable"].hidden, false);

  nodes = render("stars", {}, {stars_delivery: true, crypto_enabled: true});
  assert.equal(nodes["pay-cryptobot"].style.display, "inline-flex");
  assert.equal(nodes["pay-ton"].style.display, "none");
  assert.equal(nodes["payments-unavailable"].hidden, true);

  nodes = render("gift", {}, {stars_delivery: true, stars_invoice_enabled: true});
  assert.equal(nodes["pay-stars"].style.display, "none");
  nodes = render("gift", {}, {gift_delivery: true, stars_invoice_enabled: true});
  assert.equal(nodes["pay-stars"].style.display, "inline-flex");

  nodes = render("stars", {checkout_enabled: false}, {stars_delivery: true, crypto_enabled: true});
  assert.equal(nodes["pay-cryptobot"].style.display, "none");
});
