const resultLang = window.moreStarsLocales[localStorage.getItem("lang")] ? localStorage.getItem("lang") : "ru";
document.documentElement.lang = resultLang;
function resultText(key, values = {}) {
  const template = window.moreStarsLocales[resultLang][key] || key;
  return template.replace(/\{(\w+)\}/g, (_, name) => String(values[name] ?? ""));
}
document.querySelectorAll("[data-i18n]").forEach(element => {
  element.textContent = resultText(element.dataset.i18n);
});
