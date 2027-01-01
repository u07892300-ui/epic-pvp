(() => {
  let activeId = null;
  let pollTimer;
  let terminal = false;
  let walletPromptOpen = false;
  const stepList = document.getElementById("ton-order-steps");
  const track = document.getElementById("wallet-track-order");
  if (!stepList || !track) return;

  function storageKey(id = document.getElementById("user-id").textContent.trim()) {
    return /^\d+$/.test(id) ? "pending-ton-stars:" + id : null;
  }

  function readPending() {
    const key = storageKey();
    if (!key) return null;
    const value = localStorage.getItem(key);
    return /^[0-9a-f-]{36}$/i.test(value || "") ? value : null;
  }

  function remember(value, id) {
    const key = storageKey(id);
    if (key) {
      if (value) localStorage.setItem(key, value);
      else localStorage.removeItem(key);
    }
    track.hidden = !readPending();
  }

  function render(key, stage) {
    setLocalizedNotice(document.getElementById("ton-order-status"), key);
    Array.from(stepList.children).forEach((step, index) => {
      step.toggleAttribute("data-done", index < stage);
      if (index === stage) step.setAttribute("aria-current", "step");
      else step.removeAttribute("aria-current");
    });
  }

  function open(id) {
    if (activeId !== id) {
      clearTimeout(pollTimer);
      terminal = false;
      activeId = id;
      document.getElementById("ton-order-reference").textContent = id;
    }
    switchPage("ton-order-page");
  }

  function startPolling(id, initialStatus = "ton_waiting_confirmation") {
    clearTimeout(pollTimer);
    render(initialStatus, 1);
    async function check() {
      if (activeId !== id || terminal) return;
      try {
        const response = await fetch(`/orders/${encodeURIComponent(id)}`, {headers: getAuthHeaders(), cache: "no-store"});
        if (response.status === 404) {
          terminal = true;
          remember(null);
          render("ton_order_not_found", 1);
          return;
        }
        if (!response.ok) throw new Error("Order check unavailable");
        const order = await response.json();
        if (activeId !== id || terminal) return;
        if (!order.wallet_checkout) throw new Error("Unknown wallet order");
        if (order.fragment_status === "success") {
          terminal = true;
          remember(null);
          render("ton_fragment_confirmed", 3);
        } else if (order.fragment_status === "review" || order.status === "failed") {
          terminal = true;
          remember(null);
          render(order.status === "paid" ? "ton_fragment_review" : "ton_order_expired", order.status === "paid" ? 2 : 1);
        } else if (order.status === "paid") {
          render(order.fragment_status === "submitted" ? "ton_fragment_submitted" : "ton_payment_received", 2);
        } else if (initialStatus !== "ton_wallet_uncertain") {
          render("ton_waiting_confirmation", 1);
        }
      } catch (_) {
        if (activeId === id && !terminal) render("ton_status_retry", 1);
      } finally {
        if (activeId === id && !terminal) pollTimer = setTimeout(check, 8000);
      }
    }
    pollTimer = setTimeout(check, 2000);
  }

  window.resumeTonOrder = () => {
    const id = readPending();
    if (!id) return false;
    const alreadyTracking = activeId === id;
    open(id);
    if (!alreadyTracking && !walletPromptOpen) startPolling(id);
    return true;
  };
  window.restoreTonOrder = (order) => {
    if (!order.wallet_checkout) return false;
    if ((order.status === "created" || order.status === "paid")
        && order.fragment_status !== "success" && order.fragment_status !== "review") {
      remember(order.order_id);
    }
    return window.resumeTonOrder();
  };

  window.payWalletStarOrder = async (ui, data, sender, userId) => {
    open(data.order_id);
    remember(data.order_id, userId);
    render("ton_wallet_approve", 0);
    walletPromptOpen = true;
    try {
      if (!ui.connected || ui.wallet?.account?.address !== sender || ui.wallet.account.chain !== "-239") {
        throw new Error("Selected wallet changed");
      }
      await ui.sendTransaction({
        validUntil: data.valid_until,
        network: "-239",
        from: sender,
        messages: [{address: data.address, amount: data.amount_nano, payload: data.payload}],
      });
      startPolling(data.order_id);
    } catch (_) {
      startPolling(data.order_id, "ton_wallet_uncertain");
    } finally {
      walletPromptOpen = false;
    }
  };

  window.refreshTonCheckoutWallet = () => {
    const note = document.getElementById("pay-ton-status");
    if (note && !note.hidden) {
      const account = getTonConnectUI()?.wallet?.account;
      const key = !account ? "ton_connect_before_purchase" : account.chain === "-239" ? "ton_pay_from_connected_wallet" : "wallet_mainnet_required";
      setLocalizedNotice(note, key);
    }
    track.hidden = !readPending();
  };
  track.addEventListener("click", window.resumeTonOrder);
  document.getElementById("wallet-checkout-back").addEventListener("click", () => switchPage("payment-page"));
  document.getElementById("ton-order-shop").addEventListener("click", () => switchPage("shop"));
  document.addEventListener("DOMContentLoaded", window.refreshTonCheckoutWallet);
})();
