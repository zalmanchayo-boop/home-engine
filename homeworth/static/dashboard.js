(function () {
  var boot = JSON.parse(document.getElementById("hw-boot").textContent);
  var token = boot.token;
  var history = boot.history || [];
  var cashout = boot.cashout || { slides: [] };
  var purchasing = boot.purchasing || {};
  var refiCards = boot.refiCards || { cards: [] };
  var state = boot.state || {};
  var extraTimer = null;
  var lastTick = 0;
  var buckets = {};
  var tuneValue = Number(state.value) || Number(boot.baseValue) || 0;
  var tuneMin = Number(state.valueMin) || 0;
  var tuneMax = Number(state.valueMax) || 0;
  var tuneStep = Number(state.valueStep) || 10000;
  var slideIndex = 0;
  var detailIntent = "ask_question";
  var selectedUpgrades = ((boot.tune && boot.tune.upgrades) || []).slice();
  var messageTopic = "General";
  var messageIntent = "ask_question";
  var rulerDragging = false;
  var rulerStartX = 0;
  var rulerStartValue = 0;
  var chartHolding = false;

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

  function postEvent(eventType, detail, intent) {
    return fetch("/api/hw/" + token + "/event", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ eventType: eventType, detail: detail || eventType, intent: intent || "" }),
    }).catch(function () {});
  }

  function apply(data) {
    var binds = data.binds || {};
    document.querySelectorAll("[data-k]").forEach(function (el) {
      var key = el.getAttribute("data-k");
      if (Object.prototype.hasOwnProperty.call(binds, key)) el.textContent = binds[key];
    });
    var next = data.state || {};
    var equity = document.getElementById("bar-equity");
    var balance = document.getElementById("bar-balance");
    if (equity && next.equityPct != null) equity.style.width = next.equityPct + "%";
    if (balance && next.equityPct != null) balance.style.width = Math.max(0, 100 - next.equityPct) + "%";
    if (data.history) history = data.history;
    if (data.historyKind) {
      var hint = document.getElementById("chart-hint");
      if (hint) {
        hint.textContent = (data.historyKind === "tracked"
          ? "Tracked monthly estimates"
          : "Illustrative path from purchase to today") + " · Tap + hold on graph";
      }
    }
    document.querySelectorAll(".refi-breakeven").forEach(function (el) {
      el.hidden = !String(el.textContent || "").trim();
    });
    if (data.cashout) cashout = data.cashout;
    if (data.purchasing) purchasing = data.purchasing;
    if (data.refiCards) refiCards = data.refiCards;
    if (next.value != null) tuneValue = Number(next.value);
    if (next.valueMin != null) tuneMin = Number(next.valueMin);
    if (next.valueMax != null) tuneMax = Number(next.valueMax);
    if (next.valueStep != null) tuneStep = Number(next.valueStep);
    var extra = document.getElementById("extra");
    if (extra && next.extraMonthly != null) extra.value = String(next.extraMonthly);
    if (data.tune) applyTune(data.tune);
    if (data.pmiCard) applyPmi(data.pmiCard);
    drawChart();
    renderRuler();
    renderSlide(slideIndex, false);
  }

  function applyTune(tune) {
    var active = !!(tune && tune.active);
    var note = document.getElementById("tune-note");
    var reset = document.getElementById("reset-tune");
    var resetModal = document.getElementById("reset-tune-modal");
    if (note) {
      note.hidden = !active;
      note.textContent = active ? "Using your tuned value" : "";
    }
    if (reset) reset.hidden = !active;
    if (resetModal) resetModal.hidden = !active;
    if (tune && tune.upgrades) {
      selectedUpgrades = tune.upgrades.slice();
      paintUpgrades();
    }
  }

  function applyPmi(card) {
    var section = document.getElementById("pmi-card");
    if (!section || !card) return;
    section.hidden = !card.visible;
    var headline = document.getElementById("pmi-headline");
    var copy = document.getElementById("pmi-copy");
    var ask = document.getElementById("pmi-ask");
    if (headline) headline.textContent = card.headline || "";
    if (copy) copy.textContent = card.copy || "";
    if (ask) ask.hidden = false;
    document.querySelectorAll("[data-pmi]").forEach(function (btn) {
      var yes = btn.getAttribute("data-pmi") === "yes";
      btn.classList.toggle("on", card.paysPmi === yes);
    });
  }

  function paintUpgrades() {
    document.querySelectorAll("[data-upgrade]").forEach(function (btn) {
      btn.classList.toggle("on", selectedUpgrades.indexOf(btn.getAttribute("data-upgrade")) >= 0);
    });
  }

  function openMessage(topic, intent) {
    messageTopic = topic || "General";
    messageIntent = intent || "ask_question";
    var topicEl = document.getElementById("message-topic");
    var note = document.getElementById("message-note");
    var status = document.getElementById("message-status");
    if (topicEl) topicEl.textContent = messageTopic;
    if (note) note.value = "";
    if (status) status.hidden = true;
    closeModal("detail-modal");
    closeModal("tune-modal");
    openModal("message-modal");
    if (note) note.focus();
  }

  function resetTune() {
    triggerHaptic();
    fetch("/api/hw/" + token + "/value-feedback", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ reset: true, vote: "spot_on" }),
    }).then(function (response) {
      if (!response.ok) throw new Error("reset");
      return response.json();
    }).then(function (data) {
      apply(data);
      closeModal("tune-modal");
    }).catch(function () {
      var status = document.getElementById("scenario-status");
      if (status) status.textContent = "Could not update. Refresh and try again.";
    });
  }

  function openModal(id) {
    var modal = document.getElementById(id);
    if (modal) modal.hidden = false;
  }

  function closeModal(id) {
    var modal = document.getElementById(id);
    if (modal) modal.hidden = true;
  }

  function drawChart(activeIndex) {
    var svg = document.getElementById("value-chart");
    if (!svg || !history.length) return;
    var w = 360;
    var h = 180;
    var padX = 18;
    var padY = 18;
    var values = history.map(function (point) { return Number(point.value) || 0; });
    var min = Math.min.apply(null, values);
    var max = Math.max.apply(null, values);
    if (max === min) max = min + 1;
    function xAt(i) {
      return padX + (i / Math.max(history.length - 1, 1)) * (w - padX * 2);
    }
    function yAt(v) {
      return padY + (1 - (v - min) / (max - min)) * (h - padY * 2 - 16);
    }
    var line = history.map(function (point, i) {
      return (i ? "L" : "M") + xAt(i).toFixed(1) + " " + yAt(point.value).toFixed(1);
    }).join(" ");
    var area = line + " L" + xAt(history.length - 1).toFixed(1) + " " + (h - 16) + " L" + xAt(0).toFixed(1) + " " + (h - 16) + " Z";
    var first = history[0];
    var last = history[history.length - 1];
    var marks = "";
    if (activeIndex != null && history[activeIndex]) {
      marks = '<circle cx="' + xAt(activeIndex).toFixed(1) + '" cy="' + yAt(history[activeIndex].value).toFixed(1) +
        '" r="5" fill="#2d3a50"></circle>';
    }
    svg.innerHTML =
      '<path d="' + area + '" fill="#d8b579" opacity=".28"></path>' +
      '<path d="' + line + '" fill="none" stroke="#9f8451" stroke-width="3" stroke-linecap="round"></path>' +
      marks +
      '<text x="' + padX + '" y="' + (h - 2) + '" fill="#465660" font-size="11">' + (first.label || "") + "</text>" +
      '<text x="' + (w - padX) + '" y="' + (h - 2) + '" fill="#465660" font-size="11" text-anchor="end">' + (last.label || "") + "</text>";
  }

  function chartIndexFromEvent(event) {
    var svg = document.getElementById("value-chart");
    var rect = svg.getBoundingClientRect();
    var clientX = event.touches ? event.touches[0].clientX : event.clientX;
    var ratio = (clientX - rect.left) / Math.max(rect.width, 1);
    var index = Math.round(ratio * (history.length - 1));
    return Math.max(0, Math.min(history.length - 1, index));
  }

  function showChartPoint(index) {
    var tip = document.getElementById("chart-tip");
    var point = history[index];
    if (!tip || !point) return;
    drawChart(index);
    tip.hidden = false;
    tip.textContent = point.label + " · " + money(point.value);
    tip.style.left = ((index / Math.max(history.length - 1, 1)) * 100) + "%";
    hapticDetent("chart", index, 1);
  }

  function hideChartPoint() {
    var tip = document.getElementById("chart-tip");
    if (tip) tip.hidden = true;
    drawChart();
  }

  function renderRuler() {
    var track = document.getElementById("ruler-track");
    var live = document.getElementById("tune-live");
    var useBtn = document.getElementById("use-tune");
    if (!track) return;
    var px = 16;
    var html = "";
    var index = 0;
    for (var value = tuneMin; value <= tuneMax + 1; value += tuneStep) {
      var major = index % 4 === 0;
      var left = index * px;
      html += '<div class="ruler-tick' + (major ? " major" : "") + '" style="left:' + left + 'px">';
      if (major) {
        var label = value >= 1000000
          ? "$" + (value / 1000000).toFixed(2).replace(/0$/, "").replace(/\.$/, "") + "m"
          : "$" + Math.round(value / 1000) + "k";
        html += "<span>" + label + "</span>";
      }
      html += "</div>";
      index += 1;
    }
    track.innerHTML = html;
    var offset = ((tuneValue - tuneMin) / tuneStep) * 16;
    track.style.transform = "translateX(" + (-offset) + "px)";
    if (live) live.textContent = money(tuneValue);
    if (useBtn) useBtn.textContent = "Use " + money(tuneValue);
    var expertAmount = document.getElementById("expert-amount");
    if (expertAmount) expertAmount.textContent = money(tuneValue);
  }

  function setTune(next) {
    var snapped = Math.round(next / tuneStep) * tuneStep;
    snapped = Math.max(tuneMin, Math.min(tuneMax, snapped));
    if (snapped === tuneValue) {
      renderRuler();
      return;
    }
    tuneValue = snapped;
    hapticDetent("tune", tuneValue, tuneStep);
    renderRuler();
  }

  function renderSlide(index, log) {
    var slides = cashout.slides || [];
    if (!slides.length) return;
    slideIndex = (index + slides.length) % slides.length;
    var slide = slides[slideIndex];
    var title = document.getElementById("cash-title");
    var checks = document.getElementById("cash-checks");
    if (title) title.textContent = slide.title;
    if (checks) {
      checks.innerHTML = (slide.checks || []).map(function (item) {
        return '<li><span class="check">✓</span><span>' + item.replace(/</g, "&lt;") + "</span></li>";
      }).join("");
    }
    document.querySelectorAll("#cash-dots .dot").forEach(function (dot, i) {
      dot.classList.toggle("on", i === slideIndex);
    });
    if (log) {
      triggerHaptic();
      postEvent("carousel_swipe", slide.title, slide.id);
    }
  }

  function sendCta(intent, statusEl) {
    return fetch("/api/hw/" + token + "/cta", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ intent: intent }),
    }).then(function (response) {
      return response.json().then(function (data) {
        if (!response.ok) throw new Error("cta");
        if (statusEl) {
          statusEl.hidden = false;
          statusEl.textContent = data.message || "Saved.";
        }
        return data;
      });
    }).catch(function () {
      if (statusEl) {
        statusEl.hidden = false;
        statusEl.textContent = "Could not save that request. Nothing was sent.";
      }
    });
  }

  drawChart();
  renderRuler();
  buckets.tune = Math.round(tuneValue / tuneStep);
  if (window.location.hash === "#market") {
    var market = document.getElementById("market");
    if (market) market.scrollIntoView({ behavior: "smooth", block: "start" });
  }

  document.getElementById("open-tune").addEventListener("click", function () {
    triggerHaptic();
    openModal("tune-modal");
    renderRuler();
    postEvent("tune_open", "Tune value");
  });
  document.getElementById("open-calc").addEventListener("click", function () {
    triggerHaptic();
    openModal("calc-modal");
    postEvent("calc_open", "View Calculation");
  });
  document.getElementById("open-pulse").addEventListener("click", function () {
    triggerHaptic();
    openModal("pulse-modal");
    postEvent("market_pulse", document.querySelector("[data-k=zipPulse]").textContent);
  });

  document.querySelectorAll("[data-close]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      closeModal(btn.getAttribute("data-close"));
    });
  });
  document.querySelectorAll(".modal").forEach(function (modal) {
    modal.addEventListener("click", function (event) {
      if (event.target === modal) modal.hidden = true;
    });
  });

  document.getElementById("use-tune").addEventListener("click", function () {
    triggerHaptic();
    fetch("/api/hw/" + token + "/value-feedback", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ vote: "custom", valueVote: "custom", tunedValue: tuneValue, upgrades: selectedUpgrades }),
    }).then(function (response) {
      if (!response.ok) throw new Error("tune");
      return response.json();
    }).then(function (data) {
      apply(data);
      closeModal("tune-modal");
    }).catch(function () {
      var status = document.getElementById("scenario-status");
      if (status) status.textContent = "Could not update. Refresh and try again.";
    });
  });

  document.getElementById("expert-opinion").addEventListener("change", function () {
    if (!this.checked) return;
    triggerHaptic();
    postEvent("expert_opinion", "Want an expert opinion · " + money(tuneValue), "expert_review");
    openMessage("Tuned Value", "expert_review");
  });

  var ruler = document.getElementById("ruler");
  function rulerX(event) {
    return event.touches ? event.touches[0].clientX : event.clientX;
  }
  function rulerDown(event) {
    rulerDragging = true;
    rulerStartX = rulerX(event);
    rulerStartValue = tuneValue;
    event.preventDefault();
  }
  function rulerMove(event) {
    if (!rulerDragging) return;
    var dx = rulerX(event) - rulerStartX;
    setTune(rulerStartValue - (dx / 16) * tuneStep);
    event.preventDefault();
  }
  function rulerUp() {
    rulerDragging = false;
  }
  ruler.addEventListener("pointerdown", rulerDown);
  window.addEventListener("pointermove", rulerMove);
  window.addEventListener("pointerup", rulerUp);
  ruler.addEventListener("keydown", function (event) {
    if (event.key === "ArrowLeft") setTune(tuneValue - tuneStep);
    if (event.key === "ArrowRight") setTune(tuneValue + tuneStep);
  });

  var chart = document.getElementById("value-chart");
  function chartDown(event) {
    chartHolding = true;
    showChartPoint(chartIndexFromEvent(event));
    postEvent("graph_scrub", "Tap + hold on graph");
    event.preventDefault();
  }
  function chartMove(event) {
    if (!chartHolding) return;
    showChartPoint(chartIndexFromEvent(event));
    event.preventDefault();
  }
  function chartUp() {
    if (!chartHolding) return;
    chartHolding = false;
    hideChartPoint();
  }
  chart.addEventListener("pointerdown", chartDown);
  window.addEventListener("pointermove", chartMove);
  window.addEventListener("pointerup", chartUp);

  document.querySelectorAll("[data-tile]").forEach(function (tile) {
    tile.addEventListener("click", function () {
      triggerHaptic();
      var id = tile.getAttribute("data-tile");
      var titles = {
        buy_home: "Purchase a new home",
        buy_invest: "Buy an investment property",
        rent_buy: "Rent home & buy another",
        sell_cash: "Sell & pocket the cash",
      };
      var notes = {
        buy_home: purchasing.buy_home_note,
        buy_invest: purchasing.buy_invest_note,
        rent_buy: purchasing.rent_buy_note,
        sell_cash: purchasing.sell_cash_note,
      };
      var amounts = {
        buy_home: purchasing.buy_home,
        buy_invest: purchasing.buy_invest,
        rent_buy: purchasing.rent_buy,
        sell_cash: purchasing.sell_cash,
      };
      var intents = {
        buy_home: "ask_purchase",
        buy_invest: "ask_invest",
        rent_buy: "ask_rent_buy",
        sell_cash: "ask_sell",
      };
      document.getElementById("detail-title").textContent = titles[id] || "Details";
      document.getElementById("detail-amount").textContent = money(amounts[id]);
      document.getElementById("detail-copy").textContent = notes[id] || "";
      detailIntent = intents[id] || "ask_question";
      document.getElementById("detail-status").hidden = true;
      openModal("detail-modal");
      postEvent("tile_tap", titles[id], id);
    });
  });

  document.querySelectorAll("[data-refi]").forEach(function (card) {
    card.addEventListener("click", function () {
      triggerHaptic();
      var index = Number(card.getAttribute("data-refi")) - 1;
      var item = (refiCards.cards || [])[index] || {};
      document.getElementById("detail-title").textContent = item.label || "Refinance";
      document.getElementById("detail-amount").textContent = item.amount || "";
      document.getElementById("detail-copy").textContent = item.detail || item.note || "";
      detailIntent = "ask_refi";
      document.getElementById("detail-status").hidden = true;
      openModal("detail-modal");
      postEvent("refi_tap", item.label || "Refinance", item.id);
    });
  });

  document.getElementById("detail-cta").addEventListener("click", function () {
    triggerHaptic();
    var topics = {
      ask_purchase: "General",
      ask_invest: "General",
      ask_rent_buy: "General",
      ask_sell: "General",
      ask_refi: "Refi",
    };
    openMessage(topics[detailIntent] || "General", detailIntent);
  });

  document.getElementById("cash-prev").addEventListener("click", function () {
    renderSlide(slideIndex - 1, true);
  });
  document.getElementById("cash-next").addEventListener("click", function () {
    renderSlide(slideIndex + 1, true);
  });
  document.querySelectorAll("#cash-dots .dot").forEach(function (dot) {
    dot.addEventListener("click", function () {
      renderSlide(Number(dot.getAttribute("data-slide")), true);
    });
  });

  var compRow = document.getElementById("comp-row");
  if (compRow) {
    var compSwipeX = null;
    var lastCompLog = 0;
    compRow.addEventListener("pointerdown", function (event) {
      compSwipeX = event.clientX;
    });
    compRow.addEventListener("pointerup", function (event) {
      if (compSwipeX == null) return;
      var dx = event.clientX - compSwipeX;
      compSwipeX = null;
      if (Math.abs(dx) < 40) return;
      triggerHaptic();
      var now = Date.now();
      if (now - lastCompLog > 800) {
        lastCompLog = now;
        postEvent("carousel_swipe", "Nearby comps", "comps");
      }
    });
  }

  var cashCard = document.getElementById("cashout");
  var swipeX = null;
  cashCard.addEventListener("pointerdown", function (event) {
    swipeX = event.clientX;
  });
  cashCard.addEventListener("pointerup", function (event) {
    if (swipeX == null) return;
    var dx = event.clientX - swipeX;
    swipeX = null;
    if (Math.abs(dx) < 40) return;
    renderSlide(slideIndex + (dx < 0 ? 1 : -1), true);
  });

  var extra = document.getElementById("extra");
  extra.addEventListener("input", function () {
    hapticDetent("extra", extra.value, 25);
    var out = document.querySelector("[data-k=extraLabel]");
    if (out) out.textContent = money(extra.value);
    clearTimeout(extraTimer);
    extraTimer = setTimeout(function () {
      fetch("/api/hw/" + token + "/scenario", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ extraMonthly: Number(extra.value) }),
      }).then(function (response) {
        if (!response.ok) throw new Error("scenario");
        return response.json();
      }).then(apply).catch(function () {
        var status = document.getElementById("scenario-status");
        if (status) status.textContent = "Could not update. Refresh and try again.";
      });
    }, 280);
  });

  document.querySelectorAll("[data-cta]").forEach(function (button) {
    button.addEventListener("click", function (event) {
      var intent = button.getAttribute("data-cta");
      if (button.tagName === "A") {
        sendCta(intent, document.getElementById("cta-status"));
        return;
      }
      event.preventDefault();
      triggerHaptic();
      button.disabled = true;
      sendCta(intent, document.getElementById("cta-status")).then(function () {
        button.disabled = false;
      });
    });
  });

  document.querySelectorAll("[data-upgrade]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      triggerHaptic();
      var key = btn.getAttribute("data-upgrade");
      var index = selectedUpgrades.indexOf(key);
      if (index >= 0) selectedUpgrades.splice(index, 1);
      else selectedUpgrades.push(key);
      paintUpgrades();
    });
  });

  ["reset-tune", "reset-tune-modal"].forEach(function (id) {
    var btn = document.getElementById(id);
    if (btn) btn.addEventListener("click", resetTune);
  });

  document.querySelectorAll("[data-pmi]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      triggerHaptic();
      var pays = btn.getAttribute("data-pmi") === "yes";
      fetch("/api/hw/" + token + "/pmi", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ paysPmi: pays }),
      }).then(function (response) {
        if (!response.ok) throw new Error("pmi");
        return response.json();
      }).then(function (data) {
        applyPmi(data.pmiCard || {});
      }).catch(function () {});
    });
  });

  document.querySelectorAll("[data-checkin]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      triggerHaptic();
      var intent = btn.getAttribute("data-checkin");
      document.querySelectorAll("[data-checkin]").forEach(function (other) {
        other.classList.toggle("on", other === btn);
      });
      fetch("/api/hw/" + token + "/checkin", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ intent: intent }),
      }).then(function (response) {
        if (!response.ok) throw new Error("checkin");
        return response.json();
      }).then(function (data) {
        var status = document.getElementById("checkin-status");
        if (status) {
          status.hidden = false;
          status.textContent = data.message || "Thanks for checking in.";
        }
      }).catch(function () {
        var status = document.getElementById("checkin-status");
        if (status) {
          status.hidden = false;
          status.textContent = "Could not save that just now.";
        }
      });
    });
  });

  document.querySelectorAll("[data-open-message]").forEach(function (btn) {
    btn.addEventListener("click", function (event) {
      event.preventDefault();
      triggerHaptic();
      openMessage(btn.getAttribute("data-open-message"), btn.getAttribute("data-cta-intent"));
    });
  });

  var sendMessage = document.getElementById("send-message");
  if (sendMessage) {
    sendMessage.addEventListener("click", function () {
      triggerHaptic();
      var noteEl = document.getElementById("message-note");
      var status = document.getElementById("message-status");
      var note = noteEl ? noteEl.value.trim() : "";
      if (!note) {
        if (status) {
          status.hidden = false;
          status.textContent = "Add a short note first.";
        }
        return;
      }
      sendMessage.disabled = true;
      fetch("/api/hw/" + token + "/message", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ topic: messageTopic, note: note, intent: messageIntent }),
      }).then(function (response) {
        return response.json().then(function (data) {
          return { ok: response.ok, data: data };
        });
      }).then(function (result) {
        sendMessage.disabled = false;
        if (status) {
          status.hidden = false;
          status.textContent = result.ok
            ? (result.data.message || "Sent.")
            : "Could not send that note. Nothing was sent.";
        }
        if (result.ok && noteEl) noteEl.value = "";
      }).catch(function () {
        sendMessage.disabled = false;
        if (status) {
          status.hidden = false;
          status.textContent = "Could not send that note. Nothing was sent.";
        }
      });
    });
  }

  var shareBtn = document.getElementById("share-homeworth");
  if (shareBtn) {
    shareBtn.addEventListener("click", function () {
      triggerHaptic();
      var url = boot.shareUrl || (window.location.origin + "/start?ref=" + token);
      var status = document.getElementById("share-status");
      fetch("/api/hw/" + token + "/share", { method: "POST" }).catch(function () {});
      function copied() {
        if (status) {
          status.hidden = false;
          status.textContent = "Link copied.";
        }
      }
      if (navigator.share) {
        navigator.share({ title: "HomeWorth", text: "See a monthly home value estimate.", url: url }).catch(function () {});
        return;
      }
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(url).then(copied).catch(function () {
          window.prompt("Copy this link", url);
        });
        return;
      }
      window.prompt("Copy this link", url);
    });
  }
})();
