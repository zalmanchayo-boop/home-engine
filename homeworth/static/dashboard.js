(function () {
  var boot = JSON.parse(document.getElementById("hw-boot").textContent);
  var token = boot.token;
  var timer = null;
  var valueTimer = null;
  var lastTick = 0;
  var buckets = {};
  var cltv = 0.8;
  var downPct = 20;

  function triggerHaptic() {
    try {
      if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    } catch (err) {
      return;
    }
    var x = window.scrollX;
    var y = window.scrollY;
    try {
      var label = document.getElementById("hw-haptic-label");
      if (label) label.click();
    } catch (err) {}
    try {
      if (window.scrollX !== x || window.scrollY !== y) window.scrollTo(x, y);
    } catch (err) {}
    try {
      var sw = document.getElementById("hw-haptic-switch");
      if (sw && document.activeElement === sw) sw.blur();
    } catch (err) {}
    try {
      if (typeof navigator.vibrate === "function") navigator.vibrate(8);
    } catch (err) {}
  }

  function hapticDetent(key, value, step) {
    var bucket = Math.round(Number(value) / step);
    if (buckets[key] === bucket) return;
    buckets[key] = bucket;
    var now = window.performance && performance.now ? performance.now() : Date.now();
    if (now - lastTick < 50) return;
    lastTick = now;
    triggerHaptic();
  }

  function money(n) {
    var rounded = Math.round(Number(n) || 0);
    var sign = rounded < 0 ? "-" : "";
    return sign + "$" + Math.abs(rounded).toLocaleString("en-US");
  }

  function apply(data) {
    var binds = data.binds || {};
    document.querySelectorAll("[data-k]").forEach(function (el) {
      var key = el.getAttribute("data-k");
      if (Object.prototype.hasOwnProperty.call(binds, key)) el.textContent = binds[key];
    });
    var state = data.state || {};
    var equity = document.getElementById("bar-equity");
    var balance = document.getElementById("bar-balance");
    var timeline = document.getElementById("bar-timeline");
    if (equity && state.equityPct != null) equity.style.width = state.equityPct + "%";
    if (balance && state.equityPct != null) balance.style.width = Math.max(0, 100 - state.equityPct) + "%";
    if (timeline && state.timelinePct != null) timeline.style.width = state.timelinePct + "%";
    if (state.cltv != null) cltv = Number(state.cltv);
    if (state.downPct != null) downPct = Number(state.downPct);
    document.querySelectorAll("[data-cltv]").forEach(function (el) {
      var on = Number(el.getAttribute("data-cltv")) === Number(state.cltv);
      el.classList.toggle("on", on);
      el.setAttribute("aria-pressed", on ? "true" : "false");
    });
    document.querySelectorAll("[data-down]").forEach(function (el) {
      var on = Number(el.getAttribute("data-down")) === Number(state.downPct);
      el.classList.toggle("on", on);
      el.setAttribute("aria-pressed", on ? "true" : "false");
    });
    document.querySelectorAll("[data-extra]").forEach(function (el) {
      var on = Number(el.getAttribute("data-extra")) === Number(state.extraMonthly);
      el.classList.toggle("on", on);
      el.setAttribute("aria-pressed", on ? "true" : "false");
    });
    document.querySelectorAll("[data-vote]").forEach(function (el) {
      var on = el.getAttribute("data-vote") === state.vote;
      el.classList.toggle("on", on);
      el.setAttribute("aria-pressed", on ? "true" : "false");
    });
    var draw = document.getElementById("draw");
    if (draw && state.drawMax != null) {
      draw.max = String(Math.max(0, Math.round(state.drawMax)));
      if (Number(draw.value) > Number(draw.max)) draw.value = draw.max;
      buckets.draw = Math.round(Number(draw.value) / 500);
    }
    var extra = document.getElementById("extra");
    if (extra && state.extraMonthly != null) {
      extra.value = String(state.extraMonthly);
      buckets.extra = Math.round(Number(extra.value) / 25);
    }
    var tune = document.getElementById("tune");
    if (tune && state.value != null) {
      if (state.valueMin != null) tune.min = String(Math.round(state.valueMin));
      if (state.valueMax != null) tune.max = String(Math.round(state.valueMax));
      tune.value = String(Math.round(state.value));
      buckets.tune = Math.round(Number(tune.value) / (Number(tune.step) || 10000));
    }
  }

  function body() {
    return {
      extraMonthly: Number(document.getElementById("extra").value),
      cltv: cltv,
      draw: Number(document.getElementById("draw").value),
      downPct: downPct,
      tunedValue: Number(document.getElementById("tune").value),
      valueVote: "custom",
    };
  }

  function post(url, payload, isValue) {
    return fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    }).then(function (response) {
      if (!response.ok) throw new Error("save failed");
      return response.json();
    }).then(function (data) {
      apply(data);
      var status = document.getElementById("scenario-status");
      if (status && !isValue) status.textContent = "";
      return data;
    }).catch(function () {
      var status = document.getElementById("scenario-status");
      if (status) status.textContent = "Could not update. Refresh and try again.";
    });
  }

  function schedule() {
    clearTimeout(timer);
    timer = setTimeout(function () {
      post("/api/hw/" + token + "/scenario", body(), false);
    }, 280);
  }

  function postValue(vote, tuned) {
    var payload = body();
    payload.valueVote = vote;
    payload.vote = vote;
    if (vote === "custom") payload.tunedValue = tuned;
    else delete payload.tunedValue;
    return post("/api/hw/" + token + "/value-feedback", payload, true);
  }

  var extra = document.getElementById("extra");
  var draw = document.getElementById("draw");
  var tune = document.getElementById("tune");
  buckets.extra = Math.round(Number(extra.value) / 25);
  buckets.draw = Math.round(Number(draw.value) / 500);
  buckets.tune = Math.round(Number(tune.value) / (Number(tune.step) || 10000));
  document.querySelectorAll("[data-cltv].on").forEach(function (el) { cltv = Number(el.getAttribute("data-cltv")); });
  document.querySelectorAll("[data-down].on").forEach(function (el) { downPct = Number(el.getAttribute("data-down")); });

  extra.addEventListener("input", function () {
    hapticDetent("extra", extra.value, 25);
    document.querySelectorAll("[data-extra]").forEach(function (el) {
      var on = Number(el.getAttribute("data-extra")) === Number(extra.value);
      el.classList.toggle("on", on);
    });
    var out = document.querySelector("[data-k=extraLabel]");
    if (out) out.textContent = money(extra.value);
    schedule();
  });
  draw.addEventListener("input", function () {
    hapticDetent("draw", draw.value, 500);
    var out = document.querySelector("[data-k=drawAmount]");
    if (out) out.textContent = money(draw.value);
    schedule();
  });
  tune.addEventListener("input", function () {
    hapticDetent("tune", tune.value, Number(tune.step) || 10000);
    clearTimeout(valueTimer);
    valueTimer = setTimeout(function () {
      postValue("custom", Number(tune.value));
    }, 280);
  });

  document.querySelectorAll("[data-extra]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      triggerHaptic();
      extra.value = btn.getAttribute("data-extra");
      buckets.extra = Math.round(Number(extra.value) / 25);
      schedule();
    });
  });
  document.querySelectorAll("[data-cltv]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      triggerHaptic();
      cltv = Number(btn.getAttribute("data-cltv"));
      schedule();
    });
  });
  document.querySelectorAll("[data-down]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      triggerHaptic();
      downPct = Number(btn.getAttribute("data-down"));
      schedule();
    });
  });
  document.querySelectorAll("[data-vote]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      triggerHaptic();
      postValue(btn.getAttribute("data-vote"));
    });
  });
  document.getElementById("tune-minus").addEventListener("click", function () {
    triggerHaptic();
    var step = Number(tune.step) || 10000;
    tune.value = String(Math.max(Number(tune.min), Number(tune.value) - step));
    buckets.tune = Math.round(Number(tune.value) / step);
    postValue("custom", Number(tune.value));
  });
  document.getElementById("tune-plus").addEventListener("click", function () {
    triggerHaptic();
    var step = Number(tune.step) || 10000;
    tune.value = String(Math.min(Number(tune.max), Number(tune.value) + step));
    buckets.tune = Math.round(Number(tune.value) / step);
    postValue("custom", Number(tune.value));
  });

  document.querySelectorAll("[data-cta]").forEach(function (button) {
    button.addEventListener("click", function () {
      triggerHaptic();
      var intent = button.getAttribute("data-cta");
      button.disabled = true;
      var box = document.getElementById("cta-status");
      fetch("/api/hw/" + token + "/cta", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ intent: intent }),
      }).then(function (response) {
        return response.json().then(function (data) {
          if (!response.ok) throw new Error("cta");
          box.hidden = false;
          box.textContent = data.message || "Saved.";
        });
      }).catch(function () {
        box.hidden = false;
        box.textContent = "Could not save that request. Nothing was sent.";
      }).then(function () {
        button.disabled = false;
      });
    });
  });
})();
