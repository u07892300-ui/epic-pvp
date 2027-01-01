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
  let stale = false;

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

  function minimumSpend() {
    return data?.min_purchase_mmk ?? 430;
  }

  function renderProgress() {
    const entry = data?.entries?.find(item => item.kind === "purchase");
    const card = byId("mmk-progress");
    card.hidden = !entry;
    if (!entry) return;

    const known = ["queued", "submitted", "sent", "review", "refunded"].includes(entry.status);
    const statusKey = !known ? "unknown" : entry.status === "queued" && entry.waiting_funds ? "funds" : entry.status;
    byId("mmk-progress-summary").textContent = t(
      statusKey === "refunded" && entry.refund_reason === "queue_timeout"
        ? "mmk_progress_timeout" : `mmk_progress_${statusKey}`);
    const states = !known ? ["unknown", "unknown", "unknown"]
      : entry.status === "refunded" ? ["done", "stopped", "stopped"]
      : entry.status === "sent" ? ["done", "done", "done"]
      : entry.status === "review" ? ["done", "attention", "attention"]
      : ["done", "active", "waiting"];
    const labels = [
      entry.status === "refunded" ? "mmk_progress_returned" : "mmk_progress_deducted",
      "mmk_progress_transfer",
      "mmk_progress_confirmation",
    ];
    byId("mmk-progress-steps").replaceChildren(...labels.map((key, index) => {
      const step = document.createElement("li");
      step.dataset.state = states[index];
      if (states[index] === "active") step.setAttribute("aria-current", "step");
      const label = document.createElement("span");
      const state = document.createElement("small");
      label.textContent = t(key);
      state.textContent = t(`mmk_progress_state_${states[index]}`);
      step.append(label, state);
      return step;
    }));
    byId("mmk-progress-amount").textContent = entry.amount_nano ? ton(entry.amount_nano) : "";
    byId("mmk-progress-address").textContent = entry.destination || "—";
    byId("mmk-progress-reference").textContent = entry.transfer_ref
      ? `${t("mmk_progress_reference")}: ${entry.transfer_ref}` : "";
    const warning = byId("mmk-progress-warning");
    warning.hidden = !stale;
    warning.textContent = stale ? t("mmk_progress_stale") : "";
    byId("mmk-progress-refresh").disabled = reading;
  }

  function render() {
    const destination = wallet();
    const value = spend();
    byId("mmk-balance").textContent = Number.isSafeInteger(data?.balance_mmk)
      ? `${data.balance_mmk.toLocaleString()} MMK` : "—";
    byId("mmk-rate").textContent = data ? `1 TON = ${data.rate_mmk_per_ton.toLocaleString()} MMK` : "";
    const minimum = minimumSpend();
    amount.min = String(minimum);
    byId("mmk-quote").textContent = data && value !== null
      ? t("mmk_receive_quote", {amount: ton(BigInt(value) * 1000000000n / BigInt(data.rate_mmk_per_ton))}) : "";
    byId("mmk-minimum").textContent = t("mmk_minimum", {amount: minimum.toLocaleString()});
    button.disabled = busy || stale || !data?.purchase_available || Boolean(data.pending_purchase)
      || value === null || value < minimum;
    confirm.disabled = busy || stale;
    if (!busy && draft && (draft.wallet_address !== destination || draft.amount_mmk !== value
                          || draft.expected_rate_mmk_per_ton !== data?.rate_mmk_per_ton
                          || !data?.purchase_available || data.pending_purchase)) draft = null;
    confirmation.hidden = !draft;
    byId("mmk-status").textContent = notice ? t(notice)
      : !data ? "" : data.pending_purchase ? t("mmk_purchase_pending")
      : !data.purchase_available ? t({
          store_disabled: "mmk_store_disabled",
          wallet_address_missing: "mmk_wallet_address_missing",
          wallet_address_invalid: "mmk_wallet_address_invalid",
          wallet_mnemonic_missing: "mmk_wallet_mnemonic_missing",
          wallet_configuration_invalid: "mmk_wallet_configuration_invalid",
        }[data.purchase_unavailable_reason] || "mmk_purchase_unavailable") : !destination ? t("mmk_connect_mainnet") : "";
    renderProgress();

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
    byId("mmk-progress-refresh").disabled = true;
    try {
      const response = await fetch("/api/mmk", {headers: getAuthHeaders(), cache: "no-store"});
      if ([401, 403].includes(response.status)) {
        data = null;
        notice = "mmk_reopen";
        return;
      }
      if (!response.ok) throw new Error("Cannot read balance");
      data = await response.json();
      stale = false;
      if (notice === "mmk_reopen" || notice === "mmk_balance_load_failed") notice = null;
    } catch (_) {
      stale = true;
      if (!notice) notice = "mmk_balance_load_failed";
    } finally {
      reading = false;
      render();
    }
  }

  amount.addEventListener("input", () => { draft = null; notice = null; render(); });
  byId("mmk-progress-refresh").addEventListener("click", load);
  form.addEventListener("submit", event => {
    event.preventDefault();
    const value = spend();
    const destination = wallet();
    if (busy || stale || !data?.purchase_available || data.pending_purchase || value === null || value < minimumSpend()) return;
    if (!destination || value > data.balance_mmk) {
      notice = !destination ? "mmk_connect_mainnet" : "mmk_insufficient";
      render();
      return;
    }
    const key = `${value}:${destination}:${data.rate_mmk_per_ton}`;
    if (retry?.key !== key) retry = {key, request_id: crypto.randomUUID()};
    draft = {request_id: retry.request_id, amount_mmk: value, wallet_address: destination,
      expected_rate_mmk_per_ton: data.rate_mmk_per_ton};
    byId("mmk-confirm-amount").textContent =
      `${value.toLocaleString()} MMK → ${ton(BigInt(value) * 1000000000n / BigInt(data.rate_mmk_per_ton))}`;
    byId("mmk-confirm-address").textContent = destination;
    notice = null;
    render();
  });

  confirm.addEventListener("click", async () => {
    if (!draft || busy || stale || wallet() !== draft.wallet_address) return;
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
        if (data) {
          data.pending_purchase = entry.status === "queued" || entry.status === "submitted" ? entry.id : null;
          // An idempotent replay may return an old post-purchase balance.
          data.balance_mmk = null;
          stale = true;
          if (entry.kind === "purchase") {
            data.entries = [entry, ...data.entries.filter(item => item.id !== entry.id)];
          }
        }
        amount.value = "";
        notice = null;
      } else {
        const error = await response.json().catch(() => ({}));
        if ([401, 403].includes(response.status)) notice = "mmk_reopen";
        else if (error.detail === "ton_rate_changed") {
          draft = retry = null;
          notice = "mmk_rate_changed";
        }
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
