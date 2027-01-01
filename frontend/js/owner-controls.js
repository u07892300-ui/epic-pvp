(() => {
  const store = document.getElementById("store-controls");
  const search = document.getElementById("owner-orders");
  const gifts = document.getElementById("gift-editor");
  const status = (form, message) => { form.querySelector("[role=status]").textContent = adminText(message); };
  const field = (form, name) => form.elements.namedItem(name);

  async function api(path, options) {
    const response = await fetch(path, { cache: "no-store", ...options });
    if (!response.ok) {
      throw new Error(response.status === 401 || response.status === 403
        ? "Open the Mini App as the owner again." : "Could not complete this action.");
    }
    return response.json();
  }

  const save = (path, data) => api(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });

  function addRow(table, values) {
    const row = table.insertRow();
    for (const value of values) row.insertCell().textContent = value ?? "—";
    return row;
  }

  async function loadStore() {
    const controls = store.querySelector("fieldset");
    controls.disabled = true;
    status(store, "Loading...");
    try {
      const values = await api("/admin/store");
      for (const input of store.querySelectorAll("input[name]")) {
        if (input.type === "checkbox") input.checked = values[input.name] === true;
        else input.value = values[input.name] ?? "";
      }
      controls.disabled = false;
      status(store, "");
    } catch (error) { status(store, error.message); }
  }

  async function loadOrders() {
    const params = new URLSearchParams();
    for (const [key, value] of new FormData(search)) {
      if (value.trim()) params.set(key, value.trim());
    }
    const table = document.getElementById("owner-orders-table");
    table.replaceChildren();
    status(search, "Loading...");
    try {
      const result = await api("/admin/orders?" + params);
      for (const order of result.orders) {
        addRow(table, [order.order_id, order.user_id, adminText(order.product_type ?? "—"), order.amount_rub,
          order.provider, adminText(order.status === "created" ? "pending" : (order.status ?? "—")), adminText(order.delivery_status ?? "—"),
          order.created_at ? new Date(order.created_at).toLocaleString(document.documentElement.lang) : null]);
      }
      status(search, result.orders.length ? "" : "No results");
    } catch (error) { status(search, error.message); }
  }

  async function loadGifts() {
    const table = document.getElementById("gift-editor-table");
    table.replaceChildren();
    try {
      const result = await api("/admin/gifts");
      for (const gift of result.gifts) {
        const row = addRow(table, [gift.gift_id, gift.title, gift.price_rub, gift.price_stars,
          adminText(gift.active ? "Active" : "Inactive")]);
        const button = document.createElement("button");
        button.className = "btn";
        button.type = "button";
        button.textContent = adminText("Edit");
        button.addEventListener("click", () => {
          for (const [key, value] of Object.entries(gift)) {
            const input = field(gifts, key);
            if (!input) continue;
            if (input.type === "checkbox") input.checked = value;
            else input.value = value ?? "";
          }
          field(gifts, "title").focus();
        });
        row.insertCell().append(button);
      }
    } catch (error) { status(gifts, error.message); }
  }

  store.addEventListener("submit", async event => {
    event.preventDefault();
    const controls = store.querySelector("fieldset");
    const inputs = [...store.querySelectorAll("input[name]")];
    const values = Object.fromEntries(inputs.map(input => [
      input.name, input.type === "checkbox" ? input.checked : input.value.trim(),
    ]));
    controls.disabled = true;
    try {
      await save("/admin/store", values);
      status(store, "Changes saved.");
    } catch (error) { status(store, error.message); }
    finally { controls.disabled = false; }
  });

  search.addEventListener("submit", event => {
    event.preventDefault();
    loadOrders();
  });

  gifts.addEventListener("submit", async event => {
    event.preventDefault();
    const values = Object.fromEntries(new FormData(gifts));
    const numberOrNull = value => value === "" ? null : Number(value);
    values.price_rub = Number(values.price_rub);
    values.price_stars = numberOrNull(values.price_stars);
    values.sort_order = numberOrNull(values.sort_order);
    values.active = field(gifts, "active").checked;
    values.image_url ||= null;
    const button = gifts.querySelector("button[type=submit]");
    button.disabled = true;
    try {
      await save("/admin/gifts", values);
      status(gifts, "Changes saved.");
      await loadGifts();
    } catch (error) { status(gifts, error.message); }
    finally { button.disabled = false; }
  });

  document.getElementById("admin-signout").addEventListener("click", async () => {
    try {
      await api("/admin/logout", { method: "POST" });
      window.location.assign("/");
    } catch {
      window.alert(adminText("Could not complete this action."));
    }
  });

  window.ownerControls = {
    load(page) {
      if (page === "store" && !store.closest(".card").hidden) loadStore();
      if (page === "orders" && !search.closest(".card").hidden) loadOrders();
      if (page === "gifts") loadGifts();
    },
  };
})();
