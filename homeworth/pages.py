"""Server-rendered HomeWorth pages. Brand copy comes from homeworth.brand."""
from __future__ import annotations

import html
import json
from datetime import datetime

from .brand import BRAND, advisor_lines
from .fmt import money
from .seed import full_address, full_name


def esc(value) -> str:
    return html.escape("" if value is None else str(value), quote=True)


def _mark(size: int = 32) -> str:
    navy = BRAND["colors"]["navy"]
    gold = BRAND["colors"]["gold"]
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 32 32" aria-hidden="true">'
        f'<rect width="32" height="32" rx="8" fill="{navy}"/>'
        f'<path d="M7 15.2 16 8l9 7.2V24a1 1 0 0 1-1 1h-5.1v-5.4h-5.8V25H8a1 1 0 0 1-1-1v-8.8Z" fill="{gold}"/>'
        "</svg>"
    )


def _equal_housing() -> str:
    return (
        '<svg width="22" height="22" viewBox="0 0 32 32" aria-hidden="true">'
        '<path fill="currentColor" d="M3 14.5 16 4l13 10.5v2.2H3v-2.2Z"/>'
        '<path fill="none" stroke="currentColor" stroke-width="1.7" d="M7 16.5h18V28H7z"/>'
        '<path stroke="currentColor" stroke-width="1.6" d="M11 21.5h10M11 25h10"/>'
        "</svg>"
    )


def document(title: str, body: str, *, scripts: tuple[str, ...] = ()) -> str:
    fonts = BRAND["fonts"]
    script_tags = "\n".join(f'<script src="/hw-static/{esc(name)}" defer></script>' for name in scripts)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="{esc(BRAND["short_description"])}">
<title>{esc(title)}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{esc(fonts["stylesheet"])}">
<link rel="stylesheet" href="/hw-static/homeworth.css">
</head>
<body>
{body}
{script_tags}
</body>
</html>"""


def _header(*, eyebrow: str, active: str | None = None) -> str:
    name = BRAND["product_name"]
    tagline = BRAND["tagline"]
    links = [
        ("/digest-demo", "Demo hub", "hub"),
    ]
    nav = "".join(
        f'<a href="{esc(href)}"{" aria-current=page" if key == active else ""}>{esc(label)}</a>'
        for href, label, key in links
    )
    return f"""<header class="top" data-region="brand">
  <a class="brand" href="/digest-demo">
    {_mark()}
    <span><b>{esc(name)}</b><small>{esc(tagline)}</small></span>
  </a>
  <nav>
    <span class="pill on-dark">{esc(eyebrow)}</span>
    {nav}
  </nav>
  <span data-region-end="brand"></span>
</header>"""


def _footer() -> str:
    lines = "".join(f"<p>{esc(line)}</p>" for line in advisor_lines())
    return f"""<footer class="legal" data-region="compliance">
  <p>{esc(BRAND["compliance"]["body"])}</p>
  {lines}
  <p class="ehl">{_equal_housing()} {esc(BRAND["lender"]["equal_housing"])}</p>
  <span data-region-end="compliance"></span>
</footer>"""


def _advisor(*, interactive: bool) -> str:
    advisor = BRAND["advisor"]
    lender = BRAND["lender"]
    actions = ""
    if interactive:
        buttons = "".join(
            f'<button type="button" class="chip" data-cta="{esc(item["intent"])}">{esc(item["label"])}</button>'
            for item in BRAND["ctas"]
        )
        actions = f'<div class="chips">{buttons}</div><p id="cta-status" class="status" hidden></p>'
    return f"""<section class="module advisor" data-region="advisor">
  <div>
    <p class="eyebrow">Loan officer</p>
    <h2>{esc(advisor["name"])}</h2>
    <p>{esc(advisor["role"])} · NMLS #{esc(advisor["nmls"])}</p>
    <p>{esc(lender["legal_name"])} · NMLS #{esc(lender["nmls"])}</p>
    <p class="ehl">{_equal_housing()} {esc(lender["equal_housing"])}</p>
  </div>
  {actions}
  <span data-region-end="advisor"></span>
</section>"""


def pretty_month(iso: str) -> str:
    return datetime.strptime(iso, "%Y-%m-%d").strftime("%B %Y")


def cache_phrase(cached: bool, month_label: str) -> str:
    return f"Cached for {month_label}" if cached else "Not yet pulled"


def pull_phrase(count: int) -> str:
    return "1 pull" if count == 1 else f"{count} pulls"


def page_hub(homeowners: list[dict], snapshot: dict, events: list[dict], month_label: str) -> str:
    cards = []
    for homeowner in homeowners:
        token = homeowner["token"]
        cards.append(
            f"""<article class="card">
  <span class="pill">{esc(homeowner["scenario_title"])}</span>
  <p class="who">{esc(full_name(homeowner))}</p>
  <p class="fine">{esc(full_address(homeowner))}</p>
  <p class="fine">Sample loan {esc(money(homeowner["loan_amount"]))} at {esc(homeowner["rate"])}% · since <span class="nowrap">{esc(pretty_month(homeowner["first_payment"]))}</span></p>
  <div class="actions">
    <a class="btn secondary" href="/digest-demo/email/{esc(token)}">Monthly email</a>
    <a class="btn" href="/d/{esc(token)}">Open dashboard</a>
  </div>
</article>"""
        )

    cache_rows = []
    for homeowner in homeowners:
        row = snapshot[homeowner["property_key"]]
        shown = money(row["value"]) if row["cached"] and row["value"] is not None else "—"
        cache_rows.append(
            f"""<tr>
  <td>{esc(full_name(homeowner))}</td>
  <td>{esc(cache_phrase(row["cached"], month_label))}</td>
  <td class="numcell">{esc(pull_phrase(row["pull_count"]))}</td>
  <td class="numcell">{esc(shown)}</td>
</tr>"""
        )
    if events:
        event_rows = "".join(
            f"""<tr>
  <td>{esc(event["ts_label"])}</td>
  <td>{esc(event["name"])}</td>
  <td>{esc(event["label"])}</td>
  <td>{esc(event["detail"])}</td>
</tr>"""
            for event in events
        )
    else:
        event_rows = '<tr><td colspan="4">No engagement yet</td></tr>'

    body = f"""{_header(eyebrow="Demo", active="hub")}
<main class="wrap">
  <p class="eyebrow">Phase 1 · sample data</p>
  <h1>Three Brooklyn equity reports</h1>
  <p class="lede">Emails tease. A dashboard open pulls once a month.</p>
  <div class="cards">{''.join(cards)}</div>
  <section class="panel">
    <h2>Valuation cache</h2>
    <p class="fine">{esc(month_label)}. Email: no pull. Dashboard: one pull.</p>
    <table class="grid">
      <thead><tr><th>Homeowner</th><th>This month</th><th>Provider pulls</th><th>Cached value</th></tr></thead>
      <tbody id="cache-body">{''.join(cache_rows)}</tbody>
    </table>
  </section>
  <section class="panel">
    <h2>Engagement</h2>
    <p class="fine">Clicks stay here. Nothing is sent.</p>
    <table class="grid">
      <thead><tr><th>When</th><th>Homeowner</th><th>Event</th><th>Detail</th></tr></thead>
      <tbody id="event-body">{event_rows}</tbody>
    </table>
  </section>
</main>"""
    return document(f"{BRAND['product_name']} demo hub", body, scripts=("hub.js",))


def email_inner(homeowner: dict, report_href: str, month_label: str) -> str:
    """Short monthly email. No home value, so opening it does not burn an AVM."""
    colors = BRAND["colors"]
    advisor = BRAND["advisor"]
    lender = BRAND["lender"]
    serif = BRAND["fonts"]["display_stack"].replace('"', "'")
    sans = BRAND["fonts"]["sans_stack"].replace('"', "'")
    pills = ("Net Equity", "Payoff Power", "Rate & PMI Check")
    pill_html = "".join(
        f'<span style="display:inline-block;margin:4px 6px 0 0;padding:8px 12px;border-radius:999px;'
        f'border:1px solid {colors["gold"]};background:{colors["card"]};color:{colors["gold_ink"]};'
        f'font-family:{sans};font-size:13px;font-weight:600;font-variant-numeric:tabular-nums;">{esc(label)}</span>'
        for label in pills
    )
    return f"""<div class="mail">
<table role="presentation" width="100%" style="width:100%;background:{colors["card"]};border-collapse:collapse;">
  <tr><td style="background:{colors["navy"]};padding:22px 28px;">
    <div style="font-family:{serif};font-weight:400;font-size:34px;line-height:1;color:{colors["paper"]};letter-spacing:-.03em;font-variant-numeric:tabular-nums;">{esc(BRAND["product_name"])}</div>
    <div style="display:inline-block;margin-top:8px;padding:4px 10px;border-radius:999px;background:{colors["gold"]};color:{colors["navy"]};font-family:{sans};font-size:12px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;">{esc(month_label)}</div>
  </td></tr>
  <tr><td style="padding:26px 28px 8px;color:{colors["navy"]};">
    <p style="margin:0 0 6px;font-family:{sans};font-size:14px;color:{colors["muted"]};">{esc(full_address(homeowner))}</p>
    <h1 style="font-family:{serif};font-weight:400;font-size:34px;line-height:1.05;letter-spacing:-.03em;margin:0;font-variant-numeric:tabular-nums;">Your {esc(month_label)} equity check-in is ready</h1>
  </td></tr>
  <tr><td style="padding:16px 28px 8px;">
    <table role="presentation" style="width:100%;background:{colors["paper_deep"]};border:1px solid {colors["line"]};border-radius:18px;">
      <tr><td style="padding:18px 18px 16px;font-family:{sans};">
        <div style="font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:{colors["gold_ink"]};font-weight:700;">Locked estimate</div>
        <div style="margin-top:8px;">{pill_html}</div>
      </td></tr>
    </table>
  </td></tr>
  <tr><td style="padding:18px 28px 8px;">
    <a class="cta" href="{esc(report_href)}" style="display:inline-block;background:{colors["accent"]};color:{colors["cream"]};text-decoration:none;font-family:{sans};font-weight:700;font-size:16px;padding:14px 22px;border-radius:999px;">Unlock My Home Report</a>
  </td></tr>
  <tr><td style="padding:18px 28px 12px;" data-region="advisor">
    <div style="font-family:{sans};font-size:14px;color:{colors["ink_soft"]};line-height:1.45;border-top:1px solid {colors["line"]};padding-top:14px;">
      <strong style="font-family:{serif};font-size:26px;line-height:1.05;letter-spacing:-.02em;color:{colors["navy"]};font-weight:400;">{esc(advisor["name"])}</strong><br>
      {esc(advisor["role"])} · NMLS #{esc(advisor["nmls"])}<br>
      {esc(lender["legal_name"])} · NMLS #{esc(lender["nmls"])}<br>
      {esc(lender["equal_housing"])}
    </div>
    <span data-region-end="advisor"></span>
  </td></tr>
  <tr><td style="padding:8px 28px 22px;background:{colors["paper"]};" data-region="compliance">
    <p style="font-family:{sans};font-size:12px;line-height:1.5;color:{colors["muted"]};margin:10px 0;">Estimate. {esc(BRAND["compliance"]["body"])}</p>
    <p style="font-family:{sans};font-size:12px;line-height:1.5;color:{colors["muted"]};margin:0;">
      {esc(advisor["name"])}, {esc(advisor["role"])}, NMLS #{esc(advisor["nmls"])}<br>
      {esc(lender["legal_name"])}, NMLS #{esc(lender["nmls"])}<br>
      {esc(lender["equal_housing"])}
    </p>
    <span data-region-end="compliance"></span>
  </td></tr>
</table>
</div>"""


def page_email(homeowner: dict, report_href: str, month_label: str) -> str:
    inner = email_inner(homeowner, report_href, month_label)
    body = f"""{_header(eyebrow="Email preview")}
<main class="wrap">
  <div class="preview-bar">
    <div>
      <p class="eyebrow">Monthly email</p>
      <h1 style="font-size:40px">What {esc(homeowner["first_name"])} receives</h1>
    </div>
    <div class="seg" role="group" aria-label="Email width">
      <button type="button" class="on" data-frame="desk">Desktop</button>
      <button type="button" data-frame="phone">Mobile</button>
    </div>
  </div>
  <div class="stage"><div class="frame desk" id="frame">{inner}</div></div>
</main>
<script>
document.querySelectorAll("[data-frame]").forEach(function (btn) {{
  btn.addEventListener("click", function () {{
    var frame = document.getElementById("frame");
    frame.className = "frame " + btn.getAttribute("data-frame");
    document.querySelectorAll("[data-frame]").forEach(function (other) {{
      other.classList.toggle("on", other === btn);
    }});
  }});
}});
</script>"""
    title = f"{BRAND['product_name']} · {month_label} email · {full_name(homeowner)}"
    return document(title, body)


def _slot(binds: dict, key: str) -> str:
    return esc(binds.get(key, ""))


def _on(active: bool) -> str:
    return " on" if active else ""


def page_dashboard(report: dict) -> str:
    homeowner = report["homeowner"]
    binds = report["binds"]
    state = report["state"]
    assumptions = report["assumptions"]
    equity_width = f"{state['equityPct']:.2f}"
    balance_width = f"{max(0, 100 - state['equityPct']):.2f}"
    timeline = f"{state['timelinePct']:.2f}"
    boot = json.dumps({"token": homeowner["token"], "baseValue": state["baseValue"]}).replace("<", "\\u003c")
    cache_bit = "1" if report["cache_hit"] else "0"
    draw_max = max(int(state["drawMax"]), 0)
    draw_val = min(int(assumptions["draw"]), draw_max)
    tune_min = int(state["valueMin"])
    tune_max = int(state["valueMax"])
    tune_val = int(round(state["value"]))
    tune_step = int(state["valueStep"])
    cltv = float(assumptions["cltv"])
    down = float(assumptions["down_pct"])
    extra = float(assumptions["extra_monthly"])

    def pill(attrs: str, label: str, pressed: bool) -> str:
        return (
            f'<button type="button" class="chip{_on(pressed)}" {attrs} aria-pressed="{"true" if pressed else "false"}">{label}</button>'
        )

    body = f"""{_header(eyebrow=report["month_label"])}
<label id="hw-haptic-label" class="hw-haptic" aria-hidden="true"><input id="hw-haptic-switch" type="checkbox" switch tabindex="-1" aria-hidden="true"></label>
<main class="wrap narrow" data-cache-hit="{cache_bit}" data-property="{esc(homeowner["property_key"])}">
  <p class="eyebrow">{esc(homeowner["neighborhood"])} · <span class="pill">Estimate</span></p>
  <h1>{esc(homeowner["address"])}</h1>

  <section class="module hero-card">
    <p class="yours" data-k="yours">{_slot(binds, "yours")}</p>
    <p class="num" data-k="equity">{_slot(binds, "equity")}</p>
    <p class="eyebrow">Estimated net equity</p>
    <div class="meter" aria-hidden="true"><span class="eq" id="bar-equity" style="width:{equity_width}%"></span><span class="bal" id="bar-balance" style="width:{balance_width}%"></span></div>
    <div class="pair">
      <div><p class="num mid" data-k="value">{_slot(binds, "value")}</p><p class="eyebrow">Estimated home value</p></div>
      <div><p class="num mid" data-k="balance">{_slot(binds, "balance")}</p><p class="eyebrow">Estimated remaining balance</p></div>
    </div>
    <p class="ask">Does this value look right?</p>
    <div class="chips" role="group" aria-label="Value check">
      {pill('data-vote="too_low"', "Too Low", False)}
      {pill('data-vote="spot_on"', "Spot On", True)}
      {pill('data-vote="too_high"', "Too High", False)}
    </div>
    <div class="tune">
      <button type="button" class="step" id="tune-minus" aria-label="Lower value">−</button>
      <input id="tune" type="range" min="{tune_min}" max="{tune_max}" step="{tune_step}" value="{tune_val}" aria-label="Tune your value">
      <button type="button" class="step" id="tune-plus" aria-label="Raise value">+</button>
    </div>
  </section>

  <section class="module" id="payoff">
    <h2>Payoff accelerator</h2>
    <div class="rewards">
      <p class="reward" data-k="pace">{_slot(binds, "pace")}</p>
      <p class="reward gold" data-k="interestBadge">{_slot(binds, "interestBadge")}</p>
    </div>
    <div class="chips">
      {pill('data-extra="100"', "+$100/mo", abs(extra - 100) < 1)}
      {pill('data-extra="250"', "+$250/mo", abs(extra - 250) < 1)}
      {pill('data-extra="500"', "+$500/mo", abs(extra - 500) < 1)}
    </div>
    <input id="extra" type="range" min="0" max="2000" step="25" value="{int(extra)}" aria-label="Extra monthly principal">
    <div class="timeline" aria-hidden="true"><span id="bar-timeline" style="width:{timeline}%"></span></div>
    <p class="fine">Payoff <b data-k="payoffWhen">{_slot(binds, "payoffWhen")}</b></p>
  </section>

  <section class="module" id="heloc">
    <div class="rowhead"><h2>Tap your equity</h2><span class="goldchip" data-k="keepRate">{_slot(binds, "keepRate")}</span></div>
    <p class="num" data-k="helocAvail">{_slot(binds, "helocAvail")}</p>
    <p class="eyebrow">Available at this level</p>
    <div class="chips" role="group" aria-label="CLTV">
      {pill('data-cltv="0.8"', "80%", abs(cltv - 0.80) < 1e-6)}
      {pill('data-cltv="0.85"', "85%", abs(cltv - 0.85) < 1e-6)}
      {pill('data-cltv="0.9"', "90%", abs(cltv - 0.90) < 1e-6)}
    </div>
    <div class="slider">
      <label for="draw">Draw <output data-k="drawAmount">{_slot(binds, "drawAmount")}</output></label>
      <input id="draw" type="range" min="0" max="{draw_max}" step="500" value="{draw_val}" aria-label="HELOC draw">
    </div>
    <p class="num mid" data-k="drawPayment">{_slot(binds, "drawPayment")}</p>
    <p class="eyebrow">Est. interest-only / mo</p>
  </section>

  <section class="module" id="refi">
    <h2>Rate &amp; PMI</h2>
    <p class="verdict" data-k="verdict">{_slot(binds, "verdict")}</p>
    <div class="quad">
      <div><b data-k="currentRate">{_slot(binds, "currentRate")}</b><span>Your rate</span></div>
      <div><b data-k="compareRate">{_slot(binds, "compareRate")}</b><span>Market rate</span></div>
      <div><b data-k="save30">{_slot(binds, "save30")}</b><span>30-yr gap</span></div>
      <div><b data-k="pmiLtv">{_slot(binds, "pmiLtv")}</b><span>Estimated LTV</span></div>
    </div>
  </section>

  <section class="module" id="tradeup">
    <h2>Trade-up power</h2>
    <div class="chips">
      {pill('data-down="10"', "10% down", abs(down - 10) < 0.1)}
      {pill('data-down="20"', "20% down", abs(down - 20) < 0.1)}
      {pill('data-down="30"', "30% down", abs(down - 30) < 0.1)}
    </div>
    <div class="flow">
      <div><span class="eyebrow">Estimated equity</span><b data-k="equity">{_slot(binds, "equity")}</b></div>
      <div class="arrow" aria-hidden="true">→</div>
      <div><span class="eyebrow">Estimated down</span><b data-k="netProceeds">{_slot(binds, "netProceeds")}</b></div>
      <div class="arrow" aria-hidden="true">→</div>
      <div><span class="eyebrow">Buying power</span><b data-k="nextPrice">{_slot(binds, "nextPrice")}</b></div>
    </div>
  </section>

  <p id="scenario-status" class="fine" role="status"></p>
  {_advisor(interactive=True)}
  {_footer()}
  <script type="application/json" id="hw-boot">{boot}</script>
</main>"""
    title = f"{BRAND['product_name']} · {homeowner['address']}"
    return document(title, body, scripts=("dashboard.js",))


def page_not_found() -> str:
    body = f"""{_header(eyebrow="Sample")}
<main class="wrap narrow">
  <h1>That report is not in the sample.</h1>
  <p>The demo includes three Brooklyn homeowners. Open the hub to pick one.</p>
  <p><a class="btn" href="/digest-demo">Back to the demo hub</a></p>
</main>"""
    return document(f"{BRAND['product_name']} · report not found", body)
