(function () {
  if (window.__hwVisitorBound) return;
  window.__hwVisitorBound = true;

  var KEY = "hw_visitor_sid";
  var addressTimer = null;

  function sid() {
    try {
      var existing = localStorage.getItem(KEY) || localStorage.getItem("hae_sid");
      if (existing) {
        localStorage.setItem(KEY, existing);
        return existing;
      }
      var id = (window.crypto && crypto.randomUUID && crypto.randomUUID()) || String(Math.random()).slice(2);
      localStorage.setItem(KEY, id);
      return id;
    } catch (err) {
      return "anon-session";
    }
  }

  function val(id) {
    var el = document.getElementById(id);
    return el && el.value ? String(el.value).trim() : "";
  }

  function named(form, name) {
    if (!form) return "";
    var el = form.querySelector('[name="' + name + '"]');
    return el && el.value ? String(el.value).trim() : "";
  }

  function collectInputs() {
    var confirm = document.getElementById("confirm-form");
    var manual = document.getElementById("manual-form");
    var address =
      val("bAddr") ||
      val("hAddr") ||
      val("manual-address") ||
      val("confirm-address") ||
      named(manual, "full_address") ||
      named(confirm, "full_address");
    var price = val("bPrice");
    var downPct = val("bDownPct");
    var value = val("hVal");
    var balance = val("hBal") || named(confirm, "mortgage_balance");
    var equity = "";
    var big = document.getElementById("hBig");
    if (big && big.textContent) equity = String(big.textContent).trim();
    return {
      address: address,
      price: price,
      downPct: downPct,
      value: value,
      balance: balance,
      equity: equity,
      income: val("bInc") || val("hInc"),
    };
  }

  function collectContact() {
    var confirm = document.getElementById("confirm-form");
    return {
      name: val("bName") || val("hName") || named(confirm, "name") || val("ulkN"),
      email: val("bEmail") || val("hEmail") || named(confirm, "email") || val("ulkE"),
      phone: val("bPhone") || val("hPhone") || val("ulkP"),
    };
  }

  function send(action) {
    var body = {
      sessionId: sid(),
      path: location.pathname + location.search,
      action: action,
      referrer: document.referrer || "",
      interactive: true,
      inputs: collectInputs(),
      contact: collectContact(),
      website: "",
    };
    var raw = JSON.stringify(body);
    try {
      if (navigator.sendBeacon) {
        var blob = new Blob([raw], { type: "application/json" });
        if (navigator.sendBeacon("/api/homeworth/visitor-interaction", blob)) return;
      }
    } catch (err) {}
    try {
      fetch("/api/homeworth/visitor-interaction", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: raw,
        keepalive: true,
      }).catch(function () {});
    } catch (err) {}
  }

  function report(action) {
    if (!action) return;
    send(action);
  }

  function actionFromTarget(target) {
    if (!target || !target.closest) return "";
    var node = target.closest("a,button,input,select,textarea,label,[data-cta],[data-step],[data-tab]");
    if (!node) return "";
    var href = (node.getAttribute && (node.getAttribute("href") || "")) || "";
    var id = node.id || "";
    var text = ((node.textContent || "") + " " + (node.getAttribute("aria-label") || "")).toLowerCase();
    var tab = node.getAttribute && node.getAttribute("data-tab");
    if (tab === "buy") return "homepage_tab_buy";
    if (tab === "heloc") return "homepage_tab_equity";
    if (id === "toL2b") return "find_real_rate";
    if (id === "toL3b") return "verify_buying_power";
    if (id === "toL2h") return "tap_equity";
    if (id === "toL3h") return "verify_borrow";
    if (id === "bookL" || href.indexOf("calendar.app.google") >= 0 || text.indexOf("book a call") >= 0) return "book_call";
    if (href.indexOf("tel:") === 0) return "phone_click";
    if (href.indexOf("mailto:") === 0) return "email_click";
    if (node.getAttribute && node.getAttribute("data-cta")) return "contact_cta";
    if (node.getAttribute && node.getAttribute("data-step") === "upload") return "start_upload";
    if (node.getAttribute && node.getAttribute("data-step")) return "start_continue";
    if (id === "manual-continue") return "start_continue";
    if (location.pathname.indexOf("/start") === 0) return "start_continue";
    if (location.pathname.indexOf("/d/") === 0) return "dashboard_control";
    if (location.pathname.indexOf("/digest-demo") === 0) return "hub_control";
    if (
      location.pathname.indexOf("/guides") === 0 ||
      location.pathname.indexOf("/markets") === 0 ||
      location.pathname.indexOf("/brooklyn") === 0
    ) {
      return "seo_control";
    }
    if (location.pathname === "/" || location.pathname === "") return "ran_calculator";
    return "seo_control";
  }

  document.addEventListener(
    "click",
    function (event) {
      var action = actionFromTarget(event.target);
      if (action) report(action);
    },
    true
  );

  document.addEventListener(
    "submit",
    function (event) {
      var form = event.target;
      if (!form) return;
      if (form.id === "upload-form") report("start_upload");
      else if (form.id === "confirm-form") report("start_continue");
      else if (location.pathname.indexOf("/start") === 0) report("start_continue");
      else report(actionFromTarget(form) || "contact_cta");
    },
    true
  );

  document.addEventListener(
    "input",
    function (event) {
      var el = event.target;
      if (!el || !el.id) return;
      var addressIds = { bAddr: 1, hAddr: 1, "manual-address": 1, "confirm-address": 1 };
      if (!addressIds[el.id]) {
        if (location.pathname === "/" && /^(bPrice|bDownPct|hVal|hBal|hPay)$/.test(el.id)) {
          clearTimeout(addressTimer);
          addressTimer = setTimeout(function () {
            report("ran_calculator");
          }, 700);
        }
        return;
      }
      var value = String(el.value || "").trim();
      if (value.length < 6) return;
      clearTimeout(addressTimer);
      addressTimer = setTimeout(function () {
        report(location.pathname.indexOf("/start") === 0 ? "start_address" : "entered_address");
      }, 700);
    },
    true
  );

  document.addEventListener(
    "change",
    function (event) {
      var el = event.target;
      if (el && el.id === "statement-file" && el.files && el.files[0]) report("start_upload");
    },
    true
  );

  sid();
})();
