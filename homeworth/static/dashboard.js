(function () {
  const boot = JSON.parse(document.getElementById("hw-boot").textContent);
  const token = boot.token;
  let timer = null;

  function money(n) {
    const rounded = Math.round(Number(n) || 0);
    const sign = rounded < 0 ? "-" : "";
    return sign + "$" + Math.abs(rounded).toLocaleString("en-US");
  }

  function apply(data) {
    const binds = data.binds || {};
    document.querySelectorAll("[data-k]").forEach((el) => {
      const key = el.getAttribute("data-k");
      if (Object.prototype.hasOwnProperty.call(binds, key)) el.textContent = binds[key];
    });
    const state = data.state || {};
    const equity = document.getElementById("bar-equity");
    const balance = document.getElementById("bar-balance");
    const principal = document.getElementById("bar-principal");
    if (equity && state.equityPct != null) equity.style.width = state.equityPct + "%";
    if (balance && state.equityPct != null) balance.style.width = Math.max(0, 100 - state.equityPct) + "%";
    if (principal && state.principalPctOfLoan != null) principal.style.width = state.principalPctOfLoan + "%";
    document.querySelectorAll(".tier").forEach((el) => {
      el.classList.toggle("on", Number(el.getAttribute("data-cltv")) === Number(state.cltv));
    });
    const draw = document.getElementById("draw");
    if (draw && state.drawMax != null) {
      draw.max = String(state.drawMax);
      draw.disabled = Number(state.drawMax) < 500;
      if (Number(draw.value) > Number(state.drawMax)) draw.value = String(state.drawMax);
    }
  }

  function read() {
    const cltv = document.querySelector("input[name=cltv]:checked");
    return {
      extraMonthly: Number(document.getElementById("extra").value),
      cltv: cltv ? Number(cltv.value) : 0.8,
      draw: Number(document.getElementById("draw").value),
      compareRate: Number(document.getElementById("rate").value),
      downPct: Number(document.getElementById("down").value),
    };
  }

  function paintLocal() {
    const extra = document.getElementById("extra");
    const draw = document.getElementById("draw");
    const rate = document.getElementById("rate");
    const down = document.getElementById("down");
    const extraOut = document.querySelector("[data-k=extraLabel]");
    const drawOut = document.querySelector("[data-k=drawAmount]");
    const rateOut = document.querySelector("[data-k=compareRate]");
    const downOut = document.querySelector("[data-k=downLabel]");
    if (extraOut) extraOut.textContent = money(extra.value);
    if (drawOut) drawOut.textContent = money(draw.value);
    if (rateOut) rateOut.textContent = Number(rate.value).toFixed(3).replace(/0+$/, "").replace(/\.$/, "") + "%";
    if (downOut) downOut.textContent = Math.round(Number(down.value)) + "%";
  }

  async function post() {
    const response = await fetch("/api/hw/" + token + "/scenario", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(read()),
    });
    if (!response.ok) throw new Error("scenario failed");
    apply(await response.json());
    const status = document.getElementById("scenario-status");
    if (status) status.textContent = "";
  }

  function schedule() {
    paintLocal();
    clearTimeout(timer);
    timer = setTimeout(() => {
      post().catch(() => {
        const status = document.getElementById("scenario-status");
        if (status) status.textContent = "Could not update that illustration. Refresh and try again.";
      });
    }, 350);
  }

  document.querySelectorAll("[data-live]").forEach((el) => {
    el.addEventListener("input", schedule);
    el.addEventListener("change", schedule);
  });

  document.querySelectorAll("[data-cta]").forEach((button) => {
    button.addEventListener("click", async () => {
      const intent = button.getAttribute("data-cta");
      button.disabled = true;
      const box = document.getElementById("cta-status");
      try {
        const response = await fetch("/api/hw/" + token + "/cta", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ intent: intent }),
        });
        const data = await response.json();
        if (!response.ok) throw new Error("cta failed");
        box.hidden = false;
        box.textContent = data.message || "Saved.";
      } catch (err) {
        box.hidden = false;
        box.textContent = "Could not save that request. Nothing was sent.";
      } finally {
        button.disabled = false;
      }
    });
  });
})();
