(() => {
  const form = document.getElementById("mmk-buy");
  if (!form) return;
  const byId = id => document.getElementById(id);
  const amount = byId("mmk-spend");
  const button = byId("mmk-buy-button");
  const confirmation = byId("mmk-confirmation");
  const confirm = byId("mmk-confirm");
  let data = null;
  let draft = null;
  let retry = null;
  let busy = false;
  let reading = false;
  let notice = null;

  function wallet() {
    try {
      const account = getTonConnectUI()?.wallet?.account;
      return account?.chain === "-239" ? account.address : null;
    } catch (_) {
      return null;
    }
  }

  function ton(nano) {
    const value = BigInt(nano);
    const fraction = String(value % 1000000000n).padStart(9, "0").replace(/0+$/, "");
    return `${value / 1000000000n}${fraction ? "." + fraction : ""} TON`;
  }

  function spend() {
    const value = amount.valueAsNumber;
    return Number.isSafeInteger(value) && value >= 1 && value <= 1000000000 ? value : null;
  }

  function render() {
    const destination = wallet();
    const value = spend();
    byId("mmk-balance").textContent = data ? `${data.balance_mmk.toLocaleString()} MMK` : "—";
    byId("mmk-rate").textContent = data ? `1 TON = ${data.rate_mmk_per_ton.toLocaleString()} MMK` : "";
    byId("mmk-quote").textContent = data && value
      ? ton(BigInt(value) * 1000000000n / BigInt(data.rate_mmk_per_ton)) : "";
    button.disabled = busy || !data?.purchase_available || Boolean(data.pending_purchase);
    confirm.disabled = busy;
    if (!busy && draft && (draft.wallet_address !== destination || draft.amount_mmk !== value
                          || !data?.purchase_available || data.pending_purchase)) draft = null;
    confirmation.hidden = !draft;
    byId("mmk-status").textContent = notice ? t(notice)
      : !data ? "" : data.pending_purchase ? t("mmk_purchase_pending")
      : !data.purchase_available ? t("mmk_purchase_unavailable") : !destination ? t("mmk_connect_mainnet") : "";

    const entries = byId("mmk-entries");
    entries.replaceChildren(...(data?.entries ?? []).map(entry => {
      const row = document.createElement("div");
      row.className = "mmk-entry";
      const amountText = document.createElement("span");
      amountText.textContent = `${entry.delta_mmk > 0 ? "+" : ""}${entry.delta_mmk.toLocaleString()} MMK`;
      const label = document.createElement("span");
      const key = entry.kind === "purchase"
        ? `mmk_status_${entry.waiting_funds && entry.status === "queued" ? "funds" : entry.status}`
        : entry.kind === "refund" ? "mmk_status_credit" : (entry.delta_mmk > 0 ? "mmk_status_credit" : "mmk_status_debit");
      label.textContent = `${entry.amount_nano ? ton(entry.amount_nano) + " · " : ""}${t(key)}`;
      if (entry.transfer_ref) {
        const ref = document.createElement("small");
        ref.className = "ton-address";
        ref.textContent = entry.transfer_ref;
        label.append(ref);
      }
      row.append(amountText, label);
      return row;
    }));
  }

  async function load() {
    if (reading || !getAuthHeaders()["X-Telegram-Init-Data"]) return;
    reading = true;
    try {
      const response = await fetch("/api/mmk", {headers: getAuthHeaders(), cache: "no-store"});
      if ([401, 403].includes(response.status)) {
        data = null;
        notice = "mmk_reopen";
        return;
      }
      if (!response.ok) throw new Error("Cannot read balance");
      data = await response.json();
      if (notice === "mmk_reopen" || notice === "mmk_balance_load_failed") notice = null;
    } catch (_) {
      if (!data) notice = "mmk_balance_load_failed";
    } finally {
      reading = false;
      render();
    }
  }

  amount.addEventListener("input", () => { draft = null; notice = null; render(); });
  form.addEventListener("submit", event => {
    event.preventDefault();
    const value = spend();
    const destination = wallet();
    if (busy || !data?.purchase_available || data.pending_purchase || !value) return;
    if (!destination || value > data.balance_mmk) {
      notice = !destination ? "mmk_connect_mainnet" : "mmk_insufficient";
      render();
      return;
    }
    const key = `${value}:${destination}`;
    if (retry?.key !== key) retry = {key, request_id: crypto.randomUUID()};
    draft = {request_id: retry.request_id, amount_mmk: value, wallet_address: destination};
    byId("mmk-confirm-amount").textContent =
      `${value.toLocaleString()} MMK → ${ton(BigInt(value) * 1000000000n / BigInt(data.rate_mmk_per_ton))}`;
    byId("mmk-confirm-address").textContent = destination;
    notice = null;
    render();
  });

  confirm.addEventListener("click", async () => {
    if (!draft || busy || wallet() !== draft.wallet_address) return;
    busy = true;
    render();
    try {
      const response = await fetch("/api/mmk/purchases", {
        method: "POST", cache: "no-store", headers: {"Content-Type": "application/json", ...getAuthHeaders()},
        body: JSON.stringify(draft),
      });
      if (response.ok) {
        const entry = await response.json();
        draft = retry = null;
        if (data) data.pending_purchase = entry.status === "queued" || entry.status === "submitted" ? entry.id : null;
        amount.value = "";
        notice = null;
      } else {
        const error = await response.json().catch(() => ({}));
        if ([401, 403].includes(response.status)) notice = "mmk_reopen";
        else if (error.detail === "insufficient_balance") notice = "mmk_insufficient";
        else if (response.status === 503) notice = "mmk_purchase_unavailable";
        else notice = "mmk_request_failed";
      }
    } catch (_) {
      // The same request ID is retained when the transfer request outcome is unknown.
      notice = "mmk_request_failed";
    } finally {
      await load();
      busy = false;
      render();
    }
  });

  window.mmkProfile = {load, render};
  document.addEventListener("visibilitychange", () => {
    if (document.visibilityState === "visible" && byId("profile").classList.contains("active")) load();
  });
  setInterval(() => {
    if (data?.pending_purchase && byId("profile").classList.contains("active")) load();
  }, 12000);
})();
