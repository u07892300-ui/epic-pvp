document.addEventListener("DOMContentLoaded", () => {
  const card = document.getElementById("owner-panel-card");
  const initData = window.Telegram?.WebApp?.initData;
  if (!card || !initData) return;

  fetch("/api/owner/access", {
    headers: { "X-Telegram-Init-Data": initData },
    cache: "no-store",
  })
    .then(response => response.ok ? response.json() : null)
    .then(result => {
      if (result?.owner === true) card.hidden = false;
    })
    .catch(() => {});
});
