const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const vm = require("node:vm");

const html = fs.readFileSync(path.join(__dirname, "../../frontend/index.html"), "utf8");
const priceNano = html.match(/function starsPriceNano\(quantity\) \{[\s\S]*?\n\}/)[0];
const price = html.match(/function starsPrice\(quantity\) \{[\s\S]*?\n\}/)[0];

test("prices render exact nanoton amounts and apply promo discounts", () => {
  const context = { starQuotes: new Map([[50, "1150000000"]]), promoPercent: 0 };
  vm.runInNewContext(`${priceNano}\n${price}`, context);
  assert.equal(context.starsPrice(50), "1.15 TON");
  assert.equal(context.starsPriceNano(50), "1150000000");
  context.promoPercent = 10;
  assert.equal(context.starsPrice(50), "1.035 TON");
  assert.equal(context.starsPriceNano(50), "1035000000");
  assert.equal(context.starsPrice(100), "—");
});
