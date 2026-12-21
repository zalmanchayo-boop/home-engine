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
    color = BRAND["colors"]["accent"]
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 32 32" aria-hidden="true">'
        f'<rect width="32" height="32" rx="8" fill="{color}"/>'
        '<path d="M7 15.2 16 8l9 7.2V24a1 1 0 0 1-1 1h-5.1v-5.4h-5.8V25H8a1 1 0 0 1-1-1v-8.8Z" fill="#FBF6EE"/>'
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


def _baths(value) -> str:
    number = float(value)
    return str(int(number)) if number.is_integer() else str(number)


def _sqft(value) -> str:
    return f"{int(value):,}"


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
    if interactive:
        buttons = "".join(
            f'<button type="button" class="btn" data-cta="{esc(item["intent"])}">{esc(item["label"])}</button>'
            for item in BRAND["ctas"]
        )
        actions = f'<div class="actions">{buttons}<p id="cta-status" class="status" hidden></p></div>'
    else:
        actions = '<p class="fine">Questions about a figure in the report can go to the loan officer from the open report. This preview does not send a message.</p>'
    return f"""<section class="module advisor" data-region="advisor">
  <div>
    <p class="eyebrow">Loan officer</p>
    <h2>{esc(advisor["name"])}</h2>
    <p>{esc(advisor["role"])}, NMLS #{esc(advisor["nmls"])}</p>
    <p>{esc(lender["legal_name"])}<br>NMLS #{esc(lender["nmls"])}</p>
    <p><a href="tel:{esc(advisor["phone_tel"])}">{esc(advisor["phone_display"])}</a></p>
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
  <p>{esc(homeowner["scenario_blurb"])}</p>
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
  <p class="lede">Each monthly email only teases the update. The home value is requested when someone opens the dashboard, then saved for the rest of that month. Reload this page after opening a report to see the cache and the engagement log.</p>
  <div class="cards">{''.join(cards)}</div>
  <section class="panel">
    <h2>Valuation cache</h2>
    <p class="fine">{esc(month_label)}. Opening an email preview does not add a pull. Opening a dashboard does, once per property per month.</p>
    <table class="grid">
      <thead><tr><th>Homeowner</th><th>This month</th><th>Provider pulls</th><th>Cached value</th></tr></thead>
      <tbody id="cache-body">{''.join(cache_rows)}</tbody>
    </table>
  </section>
  <section class="panel">
    <h2>Engagement</h2>
    <p class="fine">Email reveal clicks, dashboard opens, scenario changes, and advisor requests are stored in SQLite for a later lead alert. Nothing is emailed or texted from this demo.</p>
    <table class="grid">
      <thead><tr><th>When</th><th>Homeowner</th><th>Event</th><th>Detail</th></tr></thead>
      <tbody id="event-body">{event_rows}</tbody>
    </table>
  </section>
</main>"""
    return document(f"{BRAND['product_name']} demo hub", body, scripts=("hub.js",))


def email_inner(homeowner: dict, report_href: str, month_label: str) -> str:
    """Table-based email body. Inline styles so a later send can reuse the same HTML."""
    colors = BRAND["colors"]
    advisor = BRAND["advisor"]
    lender = BRAND["lender"]
    address = full_address(homeowner)
    return f"""<div class="mail" data-region="email">
<table role="presentation" style="background:#ffffff;border-collapse:collapse;">
  <tr><td style="background:{colors["ink"]};padding:22px 28px;font-family:Georgia,serif;">
    <div style="font-size:12px;letter-spacing:.18em;text-transform:uppercase;color:#e7b79a;">{esc(BRAND["mark"])}</div>
    <div style="font-size:32px;color:{colors["cream"]};letter-spacing:-.03em;">{esc(BRAND["product_name"])}</div>
    <div style="color:#d9cfc2;font-family:Outfit,sans-serif;font-size:14px;">{esc(BRAND["tagline"])}</div>
  </td></tr>
  <tr><td style="padding:28px 28px 8px;font-family:Georgia,serif;color:{colors["ink"]};">
    <p style="margin:0 0 8px;font-size:13px;letter-spacing:.14em;text-transform:uppercase;color:{colors["muted"]};font-family:Outfit,sans-serif;">{esc(month_label)} update</p>
    <h1 style="font-weight:500;font-size:34px;line-height:1.05;letter-spacing:-.03em;margin:0 0 12px;">{esc(homeowner["first_name"])}, your home equity update is ready.</h1>
    <p style="margin:0 0 16px;font-family:Outfit,sans-serif;font-size:16px;line-height:1.5;color:{colors["ink_soft"]};">This note is for <strong>{esc(address)}</strong>. Open the report for this month's estimated value, remaining balance, and equity. The value itself is not included here.</p>
  </td></tr>
  <tr><td style="padding:0 28px 8px;">
    <table role="presentation" style="width:100%;background:{colors["paper"]};border-radius:16px;">
      <tr><td style="padding:16px 18px;font-family:Outfit,sans-serif;color:{colors["ink"]};">
        <div style="font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:{colors["muted"]};">Property</div>
        <div style="font-family:Georgia,serif;font-size:22px;margin-top:4px;">{esc(homeowner["address"])}</div>
        <div style="color:{colors["ink_soft"]};">{esc(homeowner["city"])}, {esc(homeowner["state"])} {esc(homeowner["zip"])} · {esc(homeowner["neighborhood"])}</div>
      </td></tr>
    </table>
  </td></tr>
  <tr><td style="padding:18px 28px 8px;">
    <a class="cta" href="{esc(report_href)}" style="display:inline-block;background:{colors["accent_dark"]};color:{colors["cream"]};text-decoration:none;font-family:Outfit,Arial,sans-serif;font-weight:600;font-size:16px;padding:14px 22px;border-radius:999px;">Reveal My Home Equity Report</a>
    <p style="font-family:Outfit,sans-serif;font-size:13px;color:{colors["muted"]};margin:12px 0 0;">Estimates and illustrations open on the next page. This message does not request a home valuation.</p>
  </td></tr>
  <tr><td style="padding:8px 28px 20px;" data-region="advisor">
    <table role="presentation" style="width:100%;border-top:1px solid {colors["line"]};">
      <tr><td style="padding-top:16px;font-family:Outfit,sans-serif;font-size:14px;color:{colors["ink_soft"]};line-height:1.45;">
        <div style="font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:{colors["muted"]};">Loan officer</div>
        <strong style="font-family:Georgia,serif;font-size:22px;color:{colors["ink"]};font-weight:500;">{esc(advisor["name"])}</strong><br>
        {esc(advisor["role"])}, NMLS #{esc(advisor["nmls"])}<br>
        {esc(lender["legal_name"])}<br>
        NMLS #{esc(lender["nmls"])}<br>
        {esc(lender["equal_housing"])}
      </td></tr>
    </table>
    <span data-region-end="advisor"></span>
  </td></tr>
  <tr><td style="padding:8px 28px 28px;background:{colors["paper"]};" data-region="compliance">
    <p style="font-family:Outfit,sans-serif;font-size:12px;line-height:1.5;color:{colors["muted"]};margin:12px 0;">{esc(BRAND["compliance"]["body"])}</p>
    <p style="font-family:Outfit,sans-serif;font-size:12px;line-height:1.5;color:{colors["muted"]};margin:0;">
      {esc(advisor["name"])}<br>
      {esc(advisor["role"])}, NMLS #{esc(advisor["nmls"])}<br>
      {esc(lender["legal_name"])}<br>
      NMLS #{esc(lender["nmls"])}<br>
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
      <p class="eyebrow">Monthly click-to-reveal</p>
      <h1 style="font-size:40px">What {esc(homeowner["first_name"])} receives</h1>
      <p class="fine">Desktop and mobile show the same message. The button is the homeowner's link to the report.</p>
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


def page_dashboard(report: dict) -> str:
    homeowner = report["homeowner"]
    binds = report["binds"]
    state = report["state"]
    assumptions = report["assumptions"]
    equity_width = f"{state['equityPct']:.2f}"
    balance_width = f"{max(0, 100 - state['equityPct']):.2f}"
    principal_width = f"{state['principalPctOfLoan']:.2f}"
    checked = {0.80: "", 0.85: "", 0.90: ""}
    for option in checked:
        if abs(assumptions["cltv"] - option) < 1e-6:
            checked[option] = " checked"
    boot = json.dumps({"token": homeowner["token"]})
    cache_bit = "1" if report["cache_hit"] else "0"
    draw_max = state["drawMax"]

    def choice(value: float, label: str) -> str:
        return (
            f'<label class="choice"><input type="radio" name="cltv" value="{value}" data-live{checked[value]}> {label}</label>'
        )

    body = f"""{_header(eyebrow=report["month_label"])}
<main class="wrap narrow" data-cache-hit="{cache_bit}" data-property="{esc(homeowner["property_key"])}">
  <p class="eyebrow">{esc(homeowner["neighborhood"])} · sample report</p>
  <h1>{esc(homeowner["address"])}</h1>
  <p class="fine">{esc(homeowner["full_address"])} · {esc(homeowner["beds"])} bd · {_baths(homeowner["baths"])} ba · {_sqft(homeowner["sqft"])} sqft</p>
  <p>{esc(homeowner["dashboard_lead"])}</p>

  <section class="cards" aria-label="Monthly estimate">
    <article class="card stat">
      <p class="eyebrow">Estimated home value</p>
      <p class="num" data-k="value">{_slot(binds, "value")}</p>
      <p class="fine">Range <span data-k="valueRange">{_slot(binds, "valueRange")}</span></p>
    </article>
    <article class="card stat">
      <p class="eyebrow">Estimated remaining balance</p>
      <p class="num" data-k="balance">{_slot(binds, "balance")}</p>
      <p class="fine" data-k="rateTerm">{_slot(binds, "rateTerm")}</p>
    </article>
    <article class="card stat">
      <p class="eyebrow">Estimated net equity</p>
      <p class="num" data-k="equity">{_slot(binds, "equity")}</p>
      <p class="fine"><span data-k="equityPct">{_slot(binds, "equityPct")}</span> of estimated value · LTV <span data-k="ltv">{_slot(binds, "ltv")}</span></p>
    </article>
  </section>
  <div class="bar" aria-hidden="true"><span class="eq" id="bar-equity" style="width:{equity_width}%"></span><span class="bal" id="bar-balance" style="width:{balance_width}%"></span></div>
  <div class="legend"><span><i class="swatch eq"></i>Estimated equity</span><span><i class="swatch bal"></i>Estimated balance</span></div>
  <p class="fine">The value is saved for {esc(report["month_label"])} after the first open. The balance is amortized from the original loan amount, note rate, term, and first payment date. These are estimates.</p>

  <section class="module" id="payoff">
    <div class="mod-head"><span class="idx">01</span><div>
      <h2>Equity and payoff</h2>
      <p class="fine">How much of the original loan is illustrated as paid down, and what an extra monthly principal payment would change.</p>
    </div></div>
    <div class="split">
      <div>
        <div class="bar" aria-hidden="true"><span class="eq" id="bar-principal" style="width:{principal_width}%"></span></div>
        <div class="legend"><span><i class="swatch eq"></i>Principal paid <b data-k="principalPaid">{_slot(binds, "principalPaid")}</b></span><span><i class="swatch bal"></i>Still owed on the original loan</span></div>
        <div class="kv">
          <div><span>Interest paid to date</span><b data-k="interestPaid">{_slot(binds, "interestPaid")}</b></div>
          <div><span>Scheduled payoff</span><b data-k="baselineWhen">{_slot(binds, "baselineWhen")}</b></div>
          <div><span>Illustrated payoff</span><b data-k="payoffWhen">{_slot(binds, "payoffWhen")}</b></div>
          <div><span>Time saved</span><b data-k="monthsSaved">{_slot(binds, "monthsSaved")}</b></div>
          <div><span>Interest saved</span><b data-k="interestSaved">{_slot(binds, "interestSaved")}</b></div>
        </div>
      </div>
      <div class="slider">
        <label for="extra">Extra monthly principal <output data-k="extraLabel">{_slot(binds, "extraLabel")}</output></label>
        <input id="extra" data-live type="range" min="0" max="2000" step="25" value="{int(assumptions["extra_monthly"])}" aria-label="Extra monthly principal">
        <p class="fine">Added on top of the current principal and interest of <span data-k="firstPi">{_slot(binds, "firstPi")}</span>. Illustration only.</p>
      </div>
    </div>
  </section>

  <section class="module" id="heloc">
    <div class="mod-head"><span class="idx">02</span><div>
      <h2>HELOC, keep the first mortgage</h2>
      <p class="fine">The {esc(homeowner["note_rate"])}% first mortgage stays. A draw is priced as interest-only at the illustrated HELOC rate of <span data-k="helocRate">{_slot(binds, "helocRate")}</span>.</p>
    </div></div>
    <div class="tiers">
      <article class="tier{' on' if abs(assumptions['cltv'] - 0.80) < 1e-6 else ''}" data-cltv="0.8">
        <span class="eyebrow">80% CLTV</span><b data-k="tier80avail">{_slot(binds, "tier80avail")}</b>
        <span class="fine">Full draw, interest only <span data-k="tier80io">{_slot(binds, "tier80io")}</span></span>
      </article>
      <article class="tier{' on' if abs(assumptions['cltv'] - 0.85) < 1e-6 else ''}" data-cltv="0.85">
        <span class="eyebrow">85% CLTV</span><b data-k="tier85avail">{_slot(binds, "tier85avail")}</b>
        <span class="fine">Full draw, interest only <span data-k="tier85io">{_slot(binds, "tier85io")}</span></span>
      </article>
      <article class="tier{' on' if abs(assumptions['cltv'] - 0.90) < 1e-6 else ''}" data-cltv="0.9">
        <span class="eyebrow">90% CLTV</span><b data-k="tier90avail">{_slot(binds, "tier90avail")}</b>
        <span class="fine">Full draw, interest only <span data-k="tier90io">{_slot(binds, "tier90io")}</span></span>
      </article>
    </div>
    <div class="choices" role="radiogroup" aria-label="Combined loan-to-value">
      {choice(0.80, "80%")}{choice(0.85, "85%")}{choice(0.90, "90%")}
    </div>
    <div class="slider">
      <label for="draw">Illustrated draw <output data-k="drawAmount">{_slot(binds, "drawAmount")}</output></label>
      <input id="draw" data-live type="range" min="0" max="{int(draw_max)}" step="500" value="{int(assumptions["draw"])}" aria-label="HELOC draw amount">
      <p class="fine">Available at the selected CLTV: <span data-k="drawMaxLabel">{_slot(binds, "drawMaxLabel")}</span>.</p>
    </div>
    <div class="kv">
      <div><span>First mortgage, principal and interest</span><b data-k="firstPi">{_slot(binds, "firstPi")}</b></div>
      <div><span>HELOC interest-only on this draw</span><b data-k="drawPayment">{_slot(binds, "drawPayment")}</b></div>
      <div><span>Illustrated combined</span><b data-k="combined">{_slot(binds, "combined")}</b></div>
    </div>
  </section>

  <section class="module" id="refi">
    <div class="mod-head"><span class="idx">03</span><div>
      <h2>Refinance and PMI check</h2>
      <p class="fine">Compares the note rate with a market rate, and checks the 80% loan-to-value threshold used for mortgage insurance.</p>
    </div></div>
    <div class="chiprow">
      <span class="pill" data-k="refiChip">{_slot(binds, "refiChip")}</span>
      <span class="pill sage" data-k="pmiChip">{_slot(binds, "pmiChip")}</span>
    </div>
    <div class="slider">
      <label for="rate">Illustrated comparison rate <output data-k="compareRate">{_slot(binds, "compareRate")}</output></label>
      <input id="rate" data-live type="range" min="3" max="10" step="0.125" value="{assumptions["compare_rate"]}" aria-label="Comparison rate">
      <p class="fine" data-k="marketSource">{_slot(binds, "marketSource")}</p>
    </div>
    <div class="kv">
      <div><span>Current principal and interest</span><b><span data-k="currentRate">{_slot(binds, "currentRate")}</span> · <span data-k="currentPi">{_slot(binds, "currentPi")}</span></b></div>
      <div><span>New 30-year illustration</span><b data-k="newPi30">{_slot(binds, "newPi30")}</b></div>
      <div><span>Monthly difference, 30-year</span><b data-k="save30">{_slot(binds, "save30")}</b></div>
      <div><span>Same remaining term</span><b data-k="newPiSame">{_slot(binds, "newPiSame")}</b></div>
      <div><span>Monthly difference, same term</span><b data-k="saveSame">{_slot(binds, "saveSame")}</b></div>
      <div><span>Illustrated closing cost (2%)</span><b data-k="closingCost">{_slot(binds, "closingCost")}</b></div>
      <div><span>Months for that cost to offset a lower 30-year payment</span><b data-k="breakEven">{_slot(binds, "breakEven")}</b></div>
    </div>
    <p class="note" data-k="refiNote">{_slot(binds, "refiNote")}</p>
    <div class="kv">
      <div><span>Estimated LTV now</span><b data-k="pmiLtv">{_slot(binds, "pmiLtv")}</b></div>
      <div><span>Illustrated PMI now</span><b data-k="pmiMonthly">{_slot(binds, "pmiMonthly")}</b></div>
      <div><span>Illustrated PMI at the start</span><b data-k="pmiOriginal">{_slot(binds, "pmiOriginal")}</b></div>
    </div>
    <p class="note" data-k="pmiNote">{_slot(binds, "pmiNote")}</p>
  </section>

  <section class="module" id="tradeup">
    <div class="mod-head"><span class="idx">04</span><div>
      <h2>Trade-up snapshot</h2>
      <p class="fine">What estimated equity could look like as a down payment after an illustrated 6% selling cost and paying off the current loan.</p>
    </div></div>
    <div class="slider">
      <label for="down">Down payment share of the next home <output data-k="downLabel">{_slot(binds, "downLabel")}</output></label>
      <input id="down" data-live type="range" min="10" max="40" step="1" value="{int(assumptions["down_pct"])}" aria-label="Down payment percent">
    </div>
    <div class="cards" style="margin-top:14px">
      <article class="card stat"><p class="eyebrow">Estimated net proceeds</p><p class="num mid" data-k="netProceeds">{_slot(binds, "netProceeds")}</p><p class="fine">Selling cost <span data-k="sellingCost">{_slot(binds, "sellingCost")}</span></p></article>
      <article class="card stat"><p class="eyebrow">Illustrated next price</p><p class="num mid" data-k="nextPrice">{_slot(binds, "nextPrice")}</p><p class="fine">If proceeds are the full down payment</p></article>
      <article class="card stat"><p class="eyebrow">Illustrated housing</p><p class="num mid" data-k="nextHousing">{_slot(binds, "nextHousing")}</p><p class="fine">P&amp;I <span data-k="nextPi">{_slot(binds, "nextPi")}</span> · PMI <span data-k="nextPmi">{_slot(binds, "nextPmi")}</span></p></article>
    </div>
    <p class="note" data-k="tradeNote">{_slot(binds, "tradeNote")}</p>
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
