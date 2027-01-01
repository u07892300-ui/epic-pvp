const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const vm = require("node:vm");

const root = path.resolve(__dirname, "../..");
const html = fs.readFileSync(path.join(root, "frontend/index.html"), "utf8");
const localeCode = fs.readFileSync(path.join(root, "frontend/js/locales.js"), "utf8");
const window = {};
vm.runInNewContext(localeCode, { window });
const source = html.match(/const translations = ([\s\S]*?\n  });\n\nfor \(const \[lang/);
assert.ok(source, "Base translations exist");
const base = vm.runInNewContext("(" + source[1] + ")");
const translations = {};
for (const lang of ["ru", "en", "my"]) {
  translations[lang] = { ...base[lang], ...window.moreStarsLocales[lang] };
}

test("every UI translation key exists in all languages", () => {
  const keys = [...html.matchAll(/data-i18n(?:-placeholder|-aria)?="([^"]+)"/g)].map(match => match[1]);
  for (const key of keys) for (const lang of ["ru", "en", "my"]) {
    assert.equal(typeof translations[lang][key], "string", `${lang} missing ${key}`);
    assert.notEqual(translations[lang][key].trim(), "");
  }
  for (const key of Object.keys(translations.en)) {
    assert.ok(translations.my[key], `Myanmar missing ${key}`);
  }
  assert.match(html, /<option value="en">English<\/option>/);
  assert.match(html, /<option value="my">မြန်မာ<\/option>/);
});

test("result pages preserve the selected language", () => {
  const script = fs.readFileSync(path.join(root, "frontend/js/result-locale.js"), "utf8");
  for (const lang of ["ru", "en", "my"]) {
    const element = { dataset: { i18n: "payment_successful" }, textContent: "" };
    const context = {
      window, localStorage: { getItem: () => lang },
      document: { documentElement: {}, querySelectorAll: () => [element] },
    };
    vm.runInNewContext(script, context);
    assert.equal(element.textContent, translations[lang].payment_successful);
    assert.equal(context.document.documentElement.lang, lang);
    assert.ok(context.resultText("payment_failed_for", {title: "TEST PRODUCT"}).includes("TEST PRODUCT"));
    assert.notEqual(context.resultText("payment_failed_for", {title: "TEST PRODUCT"}), "payment_failed_for");
  }
});

test("admin panel uses the language selected in the app", () => {
  const script = fs.readFileSync(path.join(root, "frontend/js/admin-locales.js"), "utf8");
  for (const [lang, expected] of [["en", "Settings"], ["my", "ဆက်တင်များ"]]) {
    const node = { nodeValue: "Настройки", parentElement: {tagName: "A"} };
    let consumed = false;
    const context = {
      localStorage: {getItem: () => lang},
      NodeFilter: {SHOW_TEXT: 4},
      document: {
        documentElement: {},
        body: {},
        createTreeWalker: () => ({
          currentNode: node,
          nextNode() { if (consumed) return false; consumed = true; return true; },
        }),
        querySelectorAll: () => [],
      },
    };
    vm.runInNewContext(script, context);
    assert.equal(node.nodeValue, expected);
    assert.equal(context.document.documentElement.lang, lang);
    assert.notEqual(context.adminText("Не удалось"), "Не удалось");
  }
});
