document.addEventListener("DOMContentLoaded", () => {
  const status = document.getElementById("wallet-status");
  const address = document.getElementById("wallet-address");
  const connect = document.getElementById("wallet-connect");
  const disconnect = document.getElementById("wallet-disconnect");
  if (!status || !address || !connect || !disconnect) return;

  let error = false;
  let ui;
  try {
    ui = getTonConnectUI();
  } catch (_) {
    ui = null;
  }

  function render() {
    const walletAddress = ui?.wallet?.account?.address;
    const connected = Boolean(ui?.connected && walletAddress);
    status.textContent = t(error || !ui ? "wallet_error" : connected ? "wallet_connected" : "wallet_disconnected");
    address.textContent = connected ? walletAddress : "";
    address.hidden = !connected;
    connect.hidden = connected;
    disconnect.hidden = !connected;
    window.refreshTonCheckoutWallet?.();
    window.mmkProfile?.render();
  }

  window.refreshProfileWallet = render;
  connect.addEventListener("click", async () => {
    error = false;
    if (!ui) { error = true; render(); return; }
    connect.disabled = true;
    try {
      await ui.connectWallet();
    } catch (_) {
      error = true;
    } finally {
      connect.disabled = false;
      render();
    }
  });
  disconnect.addEventListener("click", async () => {
    error = false;
    disconnect.disabled = true;
    try {
      await ui.disconnect();
    } catch (_) {
      error = true;
    } finally {
      disconnect.disabled = false;
      render();
    }
  });
  if (ui) {
    ui.onStatusChange(() => { error = false; render(); });
    Promise.resolve(ui.connectionRestored).then(render).catch(() => { error = true; render(); });
  }
  render();
});
