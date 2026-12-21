(function () {
  const cacheBody = document.getElementById("cache-body");
  const eventBody = document.getElementById("event-body");
  if (!cacheBody || !eventBody) return;

  function esc(value) {
    return String(value == null ? "" : value)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function money(n) {
    if (n == null) return "—";
    return "$" + Math.round(Number(n)).toLocaleString("en-US");
  }

  function pulls(n) {
    return n === 1 ? "1 pull" : n + " pulls";
  }

  function render(data) {
    const month = data.monthLabel;
    cacheBody.innerHTML = data.homeowners.map((row) => {
      const state = row.cached ? "Cached for " + month : "Not yet pulled";
      return "<tr><td>" + esc(row.name) + "</td><td>" + esc(state) + "</td><td class=numcell>" +
        esc(pulls(row.pullCount)) + "</td><td class=numcell>" + esc(row.cached ? money(row.value) : "—") + "</td></tr>";
    }).join("");
    if (!data.events.length) {
      eventBody.innerHTML = "<tr><td colspan=4>No engagement yet</td></tr>";
      return;
    }
    eventBody.innerHTML = data.events.map((event) => {
      return "<tr><td>" + esc(event.tsLabel) + "</td><td>" + esc(event.name) + "</td><td>" +
        esc(event.label) + "</td><td>" + esc(event.detail || "") + "</td></tr>";
    }).join("");
  }

  async function refresh() {
    try {
      const response = await fetch("/api/hw/demo-status", { cache: "no-store" });
      if (!response.ok) return;
      render(await response.json());
    } catch (err) {
      /* The server-rendered table stays in place. */
    }
  }

  setInterval(refresh, 4000);
})();
