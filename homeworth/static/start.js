(function () {
  var bootEl = document.getElementById("hw-start-boot");
  var boot = bootEl ? JSON.parse(bootEl.textContent) : {};
  var token = boot.token || "";

  function triggerHaptic() {
    try {
      if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    } catch (err) {
      return;
    }
    try {
      var label = document.getElementById("hw-haptic-label");
      if (label) label.click();
    } catch (err) {}
    try {
      if (typeof navigator.vibrate === "function") navigator.vibrate(8);
    } catch (err) {}
  }

  function show(step) {
    ["step-home", "step-manual", "step-upload", "step-confirm"].forEach(function (id) {
      var el = document.getElementById(id);
      if (el) el.hidden = id !== step;
    });
  }

  function fill(form, values) {
    Object.keys(values).forEach(function (key) {
      var input = form.querySelector('[name="' + key + '"]');
      if (input && values[key] != null && values[key] !== "") input.value = values[key];
    });
  }

  function formValues(form) {
    var data = {};
    Array.prototype.forEach.call(form.elements, function (el) {
      if (el.name) data[el.name] = el.value;
    });
    return data;
  }

  var manual = document.getElementById("manual-form");
  var confirm = document.getElementById("confirm-form");
  fill(manual, {
    full_address: boot.fullAddress || "",
    name: boot.name || "",
    email: boot.email || "",
  });
  fill(confirm, {
    full_address: boot.fullAddress || "",
    name: boot.name || "",
    email: boot.email || "",
  });

  document.querySelectorAll("[data-step]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      triggerHaptic();
      var step = btn.getAttribute("data-step");
      show(step === "manual" ? "step-manual" : step === "upload" ? "step-upload" : "step-home");
    });
  });

  var continueBtn = document.getElementById("manual-continue");
  if (continueBtn) {
    continueBtn.addEventListener("click", function () {
      triggerHaptic();
      if (!manual.reportValidity()) return;
      fill(confirm, formValues(manual));
      show("step-confirm");
    });
  }

  var upload = document.getElementById("upload-form");
  if (upload) {
    upload.addEventListener("submit", function (event) {
      event.preventDefault();
      triggerHaptic();
      var fileInput = document.getElementById("statement-file");
      var status = document.getElementById("upload-status");
      if (!fileInput.files || !fileInput.files[0]) return;
      var body = new FormData();
      body.append("file", fileInput.files[0]);
      if (token) body.append("token", token);
      status.textContent = "Reading…";
      fetch("/api/hw/start/parse", { method: "POST", body: body })
        .then(function (res) { return res.json().then(function (data) { return { ok: res.ok, data: data }; }); })
        .then(function (result) {
          var data = result.data || {};
          if (data.full_address || data.mortgage_balance || data.rate) {
            fill(confirm, {
              full_address: data.full_address || boot.fullAddress || "",
              mortgage_balance: data.mortgage_balance || "",
              rate: data.rate || "",
              monthly_pi: data.monthly_pi || "",
              name: boot.name || "",
              email: boot.email || "",
            });
            status.textContent = "";
            show("step-confirm");
            return;
          }
          status.textContent = data.message || "Enter the details instead.";
          show("step-manual");
        })
        .catch(function () {
          status.textContent = "Enter the details instead.";
          show("step-manual");
        });
    });
  }

  if (confirm) {
    confirm.addEventListener("submit", function (event) {
      event.preventDefault();
      triggerHaptic();
      var status = document.getElementById("confirm-status");
      var payload = formValues(confirm);
      payload.token = token;
      status.textContent = "Opening…";
      fetch("/api/hw/start/complete", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      })
        .then(function (res) { return res.json().then(function (data) { return { ok: res.ok, data: data }; }); })
        .then(function (result) {
          if (result.ok && result.data.dashboard_path) {
            window.location = result.data.dashboard_path;
            return;
          }
          status.textContent = (result.data && (result.data.error || result.data.message)) || "Please check the fields.";
        })
        .catch(function () {
          status.textContent = "Please try again.";
        });
    });
  }
})();
