document.addEventListener("DOMContentLoaded", () => {
  const card = document.getElementById("owner-panel-card");
  const initData = window.Telegram?.WebApp?.initData;
  if (!card || !initData) return;

  const headers = { "X-Telegram-Init-Data": initData };
  const open = card.querySelector("a");
  const status = card.querySelector("[role=status]");
  let signingIn = false;
  open.addEventListener("click", async event => {
    event.preventDefault();
    if (signingIn) return;
    signingIn = true;
    status.hidden = true;
    try {
      const response = await fetch("/api/owner/session", {
        method: "POST", headers, credentials: "same-origin", cache: "no-store",
      });
      if (!response.ok) throw new Error("Owner session unavailable");
      window.location.assign(open.href);
    } catch {
      status.hidden = false;
    } finally {
      signingIn = false;
    }
  });

  fetch("/api/owner/access", { headers, cache: "no-store" })
    .then(response => response.ok ? response.json() : null)
    .then(result => {
      if (result?.owner === true) card.hidden = false;
    })
    .catch(() => {});
});
