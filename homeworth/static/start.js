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

  function addressInputs() {
    return [
      document.getElementById("manual-address"),
      document.getElementById("confirm-address"),
    ].filter(Boolean);
  }

  function component(place, type, shortName) {
    var list = (place && place.address_components) || [];
    for (var i = 0; i < list.length; i++) {
      if ((list[i].types || []).indexOf(type) >= 0) {
        return shortName ? list[i].short_name : list[i].long_name;
      }
    }
    return "";
  }

  function formatGooglePlace(place) {
    var street = [component(place, "street_number"), component(place, "route")].filter(Boolean).join(" ");
    var city =
      component(place, "locality") ||
      component(place, "sublocality_level_1") ||
      component(place, "sublocality") ||
      component(place, "neighborhood") ||
      component(place, "administrative_area_level_3");
    if ((city === "New York" || city === "New York City") && component(place, "sublocality_level_1")) {
      city = component(place, "sublocality_level_1");
    }
    var state = component(place, "administrative_area_level_1", true);
    var zip = component(place, "postal_code");
    if (street && city && state && zip) return street + ", " + city + ", " + state + " " + zip;
    return String((place && place.formatted_address) || "")
      .replace(/, USA$/i, "")
      .replace(/, United States$/i, "")
      .trim();
  }

  function hideSuggest(input) {
    var list = document.getElementById(input.getAttribute("aria-controls"));
    if (!list) return;
    list.hidden = true;
    list.innerHTML = "";
    input.setAttribute("aria-expanded", "false");
    input.removeAttribute("aria-activedescendant");
  }

  function attachFallback(input) {
    if (!input || input.dataset.suggestBound === "1") return;
    input.dataset.suggestBound = "1";
    var list = document.getElementById(input.getAttribute("aria-controls"));
    if (!list) return;
    var timer = null;
    var items = [];
    var active = -1;
    var seq = 0;

    function paint() {
      Array.prototype.forEach.call(list.children, function (child, idx) {
        child.setAttribute("aria-selected", idx === active ? "true" : "false");
      });
      if (active >= 0 && list.children[active]) {
        input.setAttribute("aria-activedescendant", list.children[active].id);
      } else {
        input.removeAttribute("aria-activedescendant");
      }
    }

    function choose(label) {
      input.value = label;
      hideSuggest(input);
      items = [];
      active = -1;
    }

    function render(results) {
      items = results || [];
      active = -1;
      list.innerHTML = "";
      if (!items.length) {
        hideSuggest(input);
        return;
      }
      items.forEach(function (item, idx) {
        var li = document.createElement("li");
        li.id = input.id + "-opt-" + idx;
        li.setAttribute("role", "option");
        li.setAttribute("aria-selected", "false");
        li.textContent = item.label || item;
        li.addEventListener("mousedown", function (event) {
          event.preventDefault();
          choose(item.label || item);
        });
        list.appendChild(li);
      });
      list.hidden = false;
      input.setAttribute("aria-expanded", "true");
    }

    input.addEventListener("input", function () {
      clearTimeout(timer);
      var q = input.value.trim();
      if (q.length < 4) {
        hideSuggest(input);
        return;
      }
      timer = setTimeout(function () {
        var my = ++seq;
        fetch("/api/homeworth/address-suggest?q=" + encodeURIComponent(q))
          .then(function (res) { return res.json(); })
          .then(function (data) {
            if (my !== seq || input.value.trim() !== q) return;
            render((data && data.results) || []);
          })
          .catch(function () {
            if (my === seq) hideSuggest(input);
          });
      }, 250);
    });

    input.addEventListener("keydown", function (event) {
      if (list.hidden || !items.length) return;
      if (event.key === "ArrowDown") {
        event.preventDefault();
        active = Math.min(items.length - 1, active + 1);
        paint();
      } else if (event.key === "ArrowUp") {
        event.preventDefault();
        active = Math.max(0, active < 0 ? 0 : active - 1);
        paint();
      } else if (event.key === "Enter" && active >= 0) {
        event.preventDefault();
        choose(items[active].label || items[active]);
      } else if (event.key === "Escape") {
        hideSuggest(input);
      }
    });

    input.addEventListener("blur", function () {
      setTimeout(function () { hideSuggest(input); }, 120);
    });
  }

  function attachGoogle(input) {
    if (!input || !window.google || !google.maps || !google.maps.places) return false;
    try {
      var autocomplete = new google.maps.places.Autocomplete(input, {
        componentRestrictions: { country: "us" },
        types: ["address"],
        fields: ["formatted_address", "address_components"],
      });
      autocomplete.addListener("place_changed", function () {
        var formatted = formatGooglePlace(autocomplete.getPlace() || {});
        if (formatted) input.value = formatted;
      });
      hideSuggest(input);
      return true;
    } catch (err) {
      return false;
    }
  }

  function bindAddressAutocomplete() {
    var inputs = addressInputs();
    if (boot.mapsEnabled) {
      var tries = 0;
      var wait = setInterval(function () {
        tries += 1;
        var ready = window.google && google.maps && google.maps.places;
        if (ready) {
          clearInterval(wait);
          inputs.forEach(function (input) {
            if (!attachGoogle(input)) attachFallback(input);
          });
        } else if (tries > 40) {
          clearInterval(wait);
          inputs.forEach(attachFallback);
        }
      }, 150);
      return;
    }
    inputs.forEach(attachFallback);
  }

  bindAddressAutocomplete();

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
      if (boot.ref) payload.ref = boot.ref;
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
