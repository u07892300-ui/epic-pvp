(() => {
  const byId = id => document.getElementById(id);
  const search = byId("owner-mmk-search");
  if (!search || search.closest(".card").hidden) return;
  const adjust = byId("owner-mmk-adjust");
  const rateForm = byId("owner-mmk-rate");
  const rateInput = rateForm.elements.namedItem("rate_mmk_per_ton");
  const rateStatus = byId("owner-mmk-rate-status");
  const details = byId("owner-mmk-details");
  const table = byId("owner-mmk-entries");
  const userInput = search.elements.namedItem("user_id");
  let selected = null;
  let retry = null;
  let busy = false;

  function ton(nano) {
    const value = BigInt(nano);
    const fraction = String(value % 1000000000n).padStart(9, "0").replace(/0+$/, "");
    return `${value / 1000000000n}${fraction ? "." + fraction : ""} TON`;
  }

  function status(message) {
    byId("owner-mmk-status").textContent = message ? adminText(message) : "";
  }

  async function request(path, body) {
    const options = {cache: "no-store", credentials: "same-origin"};
    if (body) Object.assign(options, {
      method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(body),
    });
    const response = await fetch(path, options);
    const data = await response.json();
    if (!response.ok) throw new Error(
      [401, 403].includes(response.status) ? "Open the Mini App as the owner again."
      : data.detail === "insufficient_balance" ? "Insufficient MMK balance." : "Could not complete this action.",
    );
    return data;
  }

  request("/admin/mmk-rate").then(data => {
    rateInput.value = data.rate_mmk_per_ton;
    rateForm.querySelector("button").disabled = false;
  }).catch(() => { rateStatus.textContent = adminText("Could not load TON rate."); });
  rateForm.addEventListener("submit", async event => {
    event.preventDefault();
    const value = Number(rateInput.value);
    if (!Number.isSafeInteger(value) || value < 10 || value > 1000000000) return;
    const submit = rateForm.querySelector("button");
    submit.disabled = true;
    try {
      const result = await request("/admin/mmk-rate", {rate_mmk_per_ton: value});
      rateInput.value = result.rate_mmk_per_ton;
      rateStatus.textContent = adminText("TON rate saved.");
    } catch (error) {
      rateStatus.textContent = adminText(error.message);
    } finally {
      submit.disabled = false;
    }
  });

  function show(data) {
    byId("owner-mmk-balance").textContent = `${data.balance_mmk.toLocaleString()} MMK · ${selected}`;
    table.replaceChildren();
    for (const entry of data.entries) {
      const row = table.insertRow();
      const state = entry.waiting_funds && entry.status === "queued" ? "Awaiting owner wallet funds"
        : ({queued: "Queued", submitted: "Checking transfer", sent: "Sent", review: "Needs review", refunded: "Refunded"})[entry.status];
      const text = entry.kind === "purchase"
        ? [entry.transfer_ref, ton(entry.amount_nano), entry.sender, entry.destination, entry.tx_hash].filter(Boolean).join(" · ")
        : entry.reason || entry.id;
      const values = [new Date(entry.created_at).toLocaleString(document.documentElement.lang),
        `${entry.delta_mmk > 0 ? "+" : ""}${entry.delta_mmk}`, entry.balance_after_mmk, text, state ? adminText(state) : "—"];
      for (const value of values) row.insertCell().textContent = value;
      if (entry.kind === "purchase" && entry.status === "queued") {
        const cancel = document.createElement("button");
        cancel.type = "button";
        cancel.className = "btn";
        cancel.textContent = adminText("Cancel and refund");
        cancel.addEventListener("click", () => action(async () => {
          show(await request(`/admin/mmk/purchases/${encodeURIComponent(entry.id)}/cancel`, {}));
          status("Purchase refunded.");
        }));
        row.insertCell().append(cancel);
      } else {
        row.insertCell();
      }
    }
    details.hidden = false;
  }

  async function action(work) {
    if (busy) return;
    busy = true;
    userInput.disabled = true;
    adjust.querySelector("fieldset").disabled = true;
    status("Loading...");
    try {
      await work();
    } catch (e) {
      status(e.message);
    } finally {
      adjust.querySelector("fieldset").disabled = false;
      userInput.disabled = false;
      busy = false;
    }
  }

  userInput.addEventListener("input", () => { selected = null; details.hidden = true; status(""); });
  search.addEventListener("submit", event => {
    event.preventDefault();
    const id = userInput.value;
    action(async () => {
      const data = await request("/admin/mmk/" + encodeURIComponent(id));
      selected = id;
      show(data);
      status("");
    });
  });
  adjust.addEventListener("submit", event => {
    event.preventDefault();
    if (!selected || busy) return;
    const values = Object.fromEntries(new FormData(adjust));
    const amount_mmk = Number(values.amount_mmk);
    const reason = values.reason.trim();
    if (!reason || !Number.isSafeInteger(amount_mmk) || amount_mmk <= 0) return;
    const key = JSON.stringify([selected, values.operation, amount_mmk, reason]);
    if (retry?.key !== key) retry = {key, id: crypto.randomUUID()};
    const label = adminText(values.operation === "credit" ? "Add MMK" : "Deduct MMK");
    if (!window.confirm(`${label}: ${amount_mmk.toLocaleString()} MMK · ${selected}`)) return;
    action(async () => {
      show(await request(`/admin/mmk/${selected}/adjust`, {
        operation: values.operation, amount_mmk, reason, request_id: retry.id,
      }));
      retry = null;
      adjust.reset();
      status("Changes saved.");
    });
  });
})();
