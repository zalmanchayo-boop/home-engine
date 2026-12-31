"""Server-rendered HomeWorth pages. Brand copy comes from homeworth.brand."""
from __future__ import annotations

import html
import json
from datetime import datetime

from urllib.parse import quote

from .brand import BRAND
from .config import base_url, google_maps_api_key
from .geo import SITE
from .schema import describedby_link, entity_graph_html
from .fmt import money
from .seed import full_address, full_name, get_homeowner, nearby_sales, sold_month_label
from .services.dashboard import CHECKIN_INTENTS, UPGRADE_OPTIONS
from .services.loan_officers import advisor_lines_for, officer_for_homeowner
from .store import latest_checkin


def comps_for_homeowner(homeowner: dict, *, allow_sample: bool = True) -> list[dict]:
    from .services.valuation import comps_for_homeowner as _comps

    return _comps(homeowner, allow_sample=allow_sample)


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


def _icon_phone() -> str:
    return (
        '<svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true">'
        '<path fill="currentColor" d="M7.2 3.5h2.3l1.2 3.1-1.5 1.1a12.4 12.4 0 0 0 6.1 6.1l1.1-1.5 3.1 1.2v2.3c0 .9-.7 1.7-1.6 1.8C9.8 18.4 5.6 14.2 4.4 5.1c.1-.9.9-1.6 1.8-1.6Z"/>'
        "</svg>"
    )


def _icon_mail() -> str:
    return (
        '<svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true">'
        '<path fill="none" stroke="currentColor" stroke-width="1.8" d="M4 6.5h16v11H4z"/>'
        '<path fill="none" stroke="currentColor" stroke-width="1.8" d="m4.4 7 7.6 6 7.6-6"/>'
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


def document(title: str, body: str, *, scripts: tuple[str, ...] = (), extra_head: str = "") -> str:
    fonts = BRAND["fonts"]
    page_scripts = scripts if "admin.js" in scripts or "visitor.js" in scripts else scripts + ("visitor.js",)
    script_tags = "\n".join(f'<script src="/hw-static/{esc(name)}" defer></script>' for name in page_scripts)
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
{describedby_link()}
{extra_head}
</head>
<body>
{body}
{script_tags}
</body>
</html>"""


def _header(*, eyebrow: str, active: str | None = None, brand_href: str = "/digest-demo", show_demo_nav: bool = True) -> str:
    name = BRAND["product_name"]
    tagline = BRAND["tagline"]
    links = [("/digest-demo", "Demo hub", "hub")] if show_demo_nav else []
    nav = "".join(
        f'<a href="{esc(href)}"{" aria-current=page" if key == active else ""}>{esc(label)}</a>'
        for href, label, key in links
    )
    return f"""<header class="top" data-region="brand">
  <a class="brand" href="{esc(brand_href)}">
    {_mark()}
    <span><b>{esc(name)}</b><small>{esc(tagline)}</small></span>
  </a>
  <nav>
    <span class="pill on-dark">{esc(eyebrow)}</span>
    {nav}
  </nav>
  <span data-region-end="brand"></span>
</header>"""


def _footer(homeowner: dict | None = None) -> str:
    officer = officer_for_homeowner(homeowner)
    lines = "".join(f"<p>{esc(line)}</p>" for line in advisor_lines_for(officer))
    return f"""<footer class="legal" data-region="compliance">
  <p>{esc(BRAND["compliance"]["body"])}</p>
  {lines}
  <p class="ehl">{_equal_housing()} {esc(officer["equal_housing"])}</p>
  <p><a class="geo-footer-link" href="/guides">Guides</a> · <a class="geo-footer-link" href="/markets">Markets</a> · <a class="geo-footer-link" href="/brooklyn">Brooklyn neighborhoods</a></p>
  <span data-region-end="compliance"></span>
</footer>"""


def _advisor(*, interactive: bool, homeowner: dict | None = None) -> str:
    advisor = officer_for_homeowner(homeowner)
    lender_name = advisor["company"]
    lender_nmls = advisor["company_nmls"]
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
    <p>{esc(lender_name)} · NMLS #{esc(lender_nmls)}</p>
    <p class="ehl">{_equal_housing()} {esc(advisor["equal_housing"])}</p>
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
  {_footer()}
</main>"""
    return document(f"{BRAND['product_name']} demo hub", body, scripts=("hub.js",))


def _sold_badge_label(sale: dict) -> str:
    from .store import verified_sold_date

    sold = sale.get("sold_date") or ""
    if not verified_sold_date(sale.get("source") or "", sold, sale.get("sold_date_source") or ""):
        return ""
    return sold_month_label(sold)


def _comp_badge_label(sale: dict) -> str:
    status = str(sale.get("listing_status") or "").strip().lower().replace("-", "_")
    if status in {"for_sale", "for sale", "active", "new", "ready_to_build", "pending"}:
        return "For sale"
    sold = _sold_badge_label(sale)
    if sold:
        return f"Sold {sold}"
    return ""


def _comp_facts(sale: dict) -> str:
    bits = []
    if sale.get("beds") not in (None, ""):
        bits.append(f"{sale['beds']}bd")
    if sale.get("baths") not in (None, ""):
        bits.append(f"{sale['baths']}ba")
    if sale.get("sqft"):
        bits.append(f"{int(sale['sqft']):,} sqft")
    return " · ".join(bits)


def _comp_photo_html(sale: dict, *, asset_base: str, width: int, height: int) -> str:
    src = sale.get("photo_src") or sale.get("photo_url") or ""
    if src.startswith("/") and asset_base:
        src = asset_base.rstrip("/") + src
    if not src:
        return (
            f'<div style="width:{width}px;height:{height}px;border-radius:12px;background:#f1ede2;'
            f'color:#465660;font-size:12px;line-height:{height}px;text-align:center;">Nearby home</div>'
        )
    return (
        f'<img src="{esc(src)}" alt="{esc(sale["address"])}" width="{width}" height="{height}" '
        f'style="display:block;width:{width}px;height:{height}px;object-fit:cover;border-radius:12px;border:0;">'
    )


def advisor_headshot_url(asset_base: str = "") -> str:
    path = BRAND["advisor"].get("headshot_path") or "/hw-static/zalman-headshot.jpg"
    base = (asset_base or base_url()).rstrip("/")
    return f"{base}{path}"


def _email_preheader(text: str) -> str:
    return (
        '<div style="display:none;max-height:0;overflow:hidden;opacity:0;color:transparent;">'
        f"{esc(text)}</div>"
    )


def _email_advisor_card(advisor: dict, colors: dict, serif: str, sans: str, *, asset_base: str = "") -> str:
    photo = advisor_headshot_url(asset_base)
    return f"""<table role="presentation" width="100%" style="width:100%;background:{colors["card"]};border:1px solid {colors["line"]};border-radius:18px;">
      <tr>
        <td style="width:84px;padding:16px 0 16px 16px;vertical-align:top;">
          <img src="{esc(photo)}" alt="{esc(advisor["name"])}" width="68" height="68" style="display:block;width:68px;height:68px;border-radius:999px;object-fit:cover;border:0;">
        </td>
        <td style="padding:16px 18px;font-family:{sans};vertical-align:middle;">
          <div style="font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:{colors["muted"]};font-weight:700;">Your loan officer</div>
          <div style="margin-top:6px;font-family:{serif};font-size:26px;line-height:1.05;color:{colors["navy"]};">{esc(advisor["name"])}</div>
          <div style="margin-top:4px;font-size:13px;color:{colors["ink_soft"]};">{esc(advisor["role"])} · NMLS #{esc(advisor["nmls"])}</div>
          <div style="margin-top:2px;font-size:13px;color:{colors["ink_soft"]};"><a href="tel:{esc(advisor["phone_tel"])}" style="color:{colors["ink_soft"]};text-decoration:none;">{esc(advisor["phone_display"])}</a></div>
        </td>
      </tr>
    </table>"""


def _email_compliance_footer(
    advisor: dict,
    colors: dict,
    sans: str,
    unsubscribe_href: str,
    *,
    asset_base: str = "",
) -> str:
    photo = advisor_headshot_url(asset_base)
    lender_name = advisor["company"]
    lender_nmls = advisor["company_nmls"]
    return f"""<table role="presentation" width="100%" style="width:100%;border-collapse:collapse;">
      <tr>
        <td style="width:56px;vertical-align:top;padding:10px 12px 0 0;">
          <img src="{esc(photo)}" alt="{esc(advisor["name"])}" width="48" height="48" style="display:block;width:48px;height:48px;border-radius:999px;object-fit:cover;border:0;">
        </td>
        <td style="vertical-align:top;">
          <p style="font-family:{sans};font-size:12px;line-height:1.5;color:{colors["muted"]};margin:10px 0;">{esc(BRAND["compliance"]["body"])}</p>
          <p style="font-family:{sans};font-size:12px;line-height:1.5;color:{colors["muted"]};margin:0;">
            {esc(advisor["name"])}, {esc(advisor["role"])}, NMLS #{esc(advisor["nmls"])}<br>
            {esc(lender_name)} NMLS #{esc(lender_nmls)}<br>
            {esc(advisor["equal_housing"])}
          </p>
          {_unsubscribe_footer(unsubscribe_href, colors, sans)}
        </td>
      </tr>
    </table>"""


def _unsubscribe_footer(unsubscribe_href: str, colors: dict, sans: str) -> str:
    if not unsubscribe_href:
        return ""
    return (
        f'<p style="font-family:{sans};font-size:12px;line-height:1.5;color:{colors["muted"]};margin:12px 0 0;">'
        f'<a href="{esc(unsubscribe_href)}" style="color:{colors["muted"]};">Unsubscribe</a>'
        f" from HomeWorth emails.</p>"
    )


def email_inner(
    homeowner: dict,
    report_href: str,
    month_label: str,
    asset_base: str = "",
    sales: list[dict] | None = None,
    teaser: dict | None = None,
    unsubscribe_href: str = "",
) -> str:
    """Short monthly email. Click-to-reveal; never prints the homeowner's value or equity."""
    del teaser  # Kept for call-site compatibility; the inbox email never prints figures.
    colors = BRAND["colors"]
    advisor = officer_for_homeowner(homeowner)
    serif = BRAND["fonts"]["display_stack"].replace('"', "'")
    sans = BRAND["fonts"]["sans_stack"].replace('"', "'")
    address = full_address(homeowner)
    preheader = f"Your {month_label} home value estimate is ready. Your home report has been updated for {address}."
    sales = sales if sales is not None else comps_for_homeowner(homeowner, allow_sample=True)
    sale_rows = []
    for sale in sales[:3]:
        sold = _comp_badge_label(sale)
        sale_rows.append(
            f"""<tr>
      <td style="padding:12px 0;border-bottom:1px solid {colors["line"]};">
        <table role="presentation" width="100%" style="width:100%;border-collapse:collapse;">
          <tr>
            <td style="width:118px;vertical-align:top;padding-right:12px;">
              {_comp_photo_html(sale, asset_base=asset_base, width=110, height=82)}
            </td>
            <td style="vertical-align:top;font-family:{sans};">
              <div style="font-family:{serif};font-size:24px;line-height:1;color:{colors["navy"]};">{esc(money(sale.get("sold_price") or 0))}</div>
              <div style="margin-top:4px;font-size:13px;color:{colors["navy"]};">{esc(sale.get("address") or "")}</div>
              <div style="font-size:12px;color:{colors["muted"]};">{esc(sale.get("neighborhood") or "")} · {esc(sale.get("city") or "")}</div>
              <div style="font-size:12px;color:{colors["muted"]};">{esc(_comp_facts(sale))}</div>
              <div style="margin-top:6px;">
                {f'<span style="display:inline-block;padding:3px 8px;border-radius:999px;background:{colors["gold_soft"]};color:{colors["gold_ink"]};font-size:11px;font-weight:700;">{esc(sold)}</span>' if sold else ""}
                {f'<a href="{esc(sale.get("listing_url"))}" style="margin-left:6px;color:{colors["accent"]};font-size:12px;font-weight:700;text-decoration:none;">View listing</a>' if str(sale.get("listing_url") or "").strip() else ""}
              </div>
            </td>
          </tr>
        </table>
      </td>
    </tr>"""
        )
    return f"""<div class="mail">
{_email_preheader(preheader)}
<table role="presentation" width="100%" style="width:100%;background:{colors["paper"]};border-collapse:collapse;">
  <tr><td style="background:{colors["navy"]};padding:20px 24px;text-align:center;">
    <div style="font-family:{serif};font-weight:400;font-size:32px;line-height:1;color:{colors["paper"]};letter-spacing:-.03em;">{esc(BRAND["product_name"])}</div>
    <div style="margin-top:6px;font-family:{sans};font-size:12px;letter-spacing:.12em;text-transform:uppercase;color:{colors["gold"]};">{esc(month_label)}</div>
  </td></tr>
  <tr><td style="padding:26px 24px 8px;background:{colors["navy"]};text-align:center;color:{colors["paper"]};">
    <h1 style="font-family:{serif};font-weight:400;font-size:36px;line-height:1.05;letter-spacing:-.03em;margin:0;color:{colors["paper"]};">Your {esc(month_label)} home value estimate is ready</h1>
    <p style="margin:12px 0 0;font-family:{sans};font-size:15px;color:{colors["gold_soft"]};">Your home report has been updated for {esc(address)}</p>
    <div style="margin-top:18px;">
      <a class="cta" href="{esc(report_href)}" style="display:inline-block;background:{colors["accent"]};color:{colors["cream"]};text-decoration:none;font-family:{sans};font-weight:700;font-size:16px;padding:14px 26px;border-radius:999px;">See your value</a>
    </div>
  </td></tr>
  <tr><td style="padding:18px 20px;background:{colors["paper"]};">
    <table role="presentation" width="100%" style="width:100%;background:{colors["card"]};border:1px solid {colors["line"]};border-radius:18px;">
      <tr><td style="padding:18px 18px 16px;text-align:center;font-family:{sans};">
        <div style="font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:{colors["gold_ink"]};font-weight:700;">Your equity is showing</div>
        <div style="margin-top:8px;font-family:{serif};font-size:26px;line-height:1.1;color:{colors["navy"]};">See how you could put it to use</div>
        <div style="margin-top:12px;">
          <a href="{esc(report_href)}" style="display:inline-block;background:{colors["accent"]};color:{colors["cream"]};text-decoration:none;font-family:{sans};font-weight:700;font-size:14px;padding:10px 18px;border-radius:999px;">Learn more</a>
        </div>
      </td></tr>
    </table>
  </td></tr>
  <tr><td style="padding:4px 20px 16px;background:{colors["paper"]};" data-region="advisor">
    {_email_advisor_card(advisor, colors, serif, sans, asset_base=asset_base)}
    <span data-region-end="advisor"></span>
  </td></tr>
  <tr><td style="padding:8px 20px 18px;background:{colors["paper"]};">
    <div style="font-family:{serif};font-size:28px;color:{colors["navy"]};margin:0 0 8px;">Nearby comps</div>
    <table role="presentation" width="100%" style="width:100%;border-collapse:collapse;">{''.join(sale_rows)}</table>
    <div style="margin-top:14px;text-align:center;">
      <a href="{esc(report_href)}" style="display:inline-block;background:{colors["accent"]};color:{colors["cream"]};text-decoration:none;font-family:{sans};font-weight:700;font-size:14px;padding:12px 18px;border-radius:999px;">View nearby comps</a>
    </div>
  </td></tr>
  <tr><td style="padding:8px 24px 22px;background:{colors["paper_deep"]};" data-region="compliance">
    {_email_compliance_footer(advisor, colors, sans, unsubscribe_href, asset_base=asset_base)}
    <span data-region-end="compliance"></span>
  </td></tr>
</table>
</div>"""


def page_email(
    homeowner: dict,
    report_href: str,
    month_label: str,
    asset_base: str = "",
    sales: list[dict] | None = None,
) -> str:
    from .config import base_url
    from .services.digest import cached_email_teaser

    token = homeowner.get("token") or ""
    preview_base = (asset_base or base_url()).rstrip("/")
    inner = email_inner(
        homeowner,
        report_href,
        month_label,
        asset_base=asset_base,
        sales=sales,
        teaser=cached_email_teaser(homeowner),
        unsubscribe_href=f"{preview_base}/unsubscribe/{token}" if token else "",
    )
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


def market_pulse_email_inner(
    homeowner: dict,
    report_href: str,
    month_label: str,
    *,
    stats: dict,
    asset_base: str = "",
    unsubscribe_href: str = "",
) -> str:
    """Mid-month ZIP market email. Uses cached ZIP stats only and never prints this home's value."""
    colors = BRAND["colors"]
    advisor = officer_for_homeowner(homeowner)
    serif = BRAND["fonts"]["display_stack"].replace('"', "'")
    sans = BRAND["fonts"]["sans_stack"].replace('"', "'")
    zip_code = str(homeowner.get("zip") or stats.get("zip") or "")
    temperature = stats.get("temperature") or {}
    temp_label = temperature.get("headline") or "Market snapshot"
    sell_note = temperature.get("sell_note") or (
        f"See how nearby sales in {zip_code} are lining up this month."
    )
    preheader = f"{zip_code} market update for {month_label}. Open the {zip_code} report for the local snapshot."
    detail_bits = []
    if stats.get("median_price"):
        detail_bits.append(f"Median nearby sale {money(stats['median_price'])}")
    if stats.get("median_dom") not in (None, ""):
        detail_bits.append(f"{int(round(float(stats['median_dom'])))} median days on market")
    if stats.get("listing_count"):
        detail_bits.append(f"{int(stats['listing_count'])} cached sales or listings")
    detail = " · ".join(detail_bits) or f"Cached {zip_code} market figures for {month_label}."
    cta = f"See {zip_code} report"
    return f"""<div class="mail">
{_email_preheader(preheader)}
<table role="presentation" width="100%" style="width:100%;background:{colors["paper"]};border-collapse:collapse;">
  <tr><td style="background:{colors["navy"]};padding:20px 24px;text-align:center;">
    <div style="font-family:{serif};font-weight:400;font-size:32px;line-height:1;color:{colors["paper"]};letter-spacing:-.03em;">{esc(BRAND["product_name"])}</div>
    <div style="margin-top:6px;font-family:{sans};font-size:12px;letter-spacing:.12em;text-transform:uppercase;color:{colors["gold"]};">{esc(month_label)} · {esc(zip_code)}</div>
  </td></tr>
  <tr><td style="padding:26px 24px 18px;background:{colors["navy"]};text-align:center;color:{colors["paper"]};">
    <div style="font-family:{sans};font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:{colors["gold"]};font-weight:700;">ZIP market pulse</div>
    <h1 style="font-family:{serif};font-weight:400;font-size:36px;line-height:1.05;letter-spacing:-.03em;margin:10px 0 0;color:{colors["paper"]};">{esc(temp_label)}</h1>
    <p style="margin:12px 0 0;font-family:{sans};font-size:15px;color:{colors["gold_soft"]};">{esc(detail)}</p>
    <p style="margin:10px 0 0;font-family:{sans};font-size:14px;color:{colors["gold_soft"]};">{esc(sell_note)}</p>
    <div style="margin-top:18px;">
      <a class="cta" href="{esc(report_href)}" style="display:inline-block;background:{colors["accent"]};color:{colors["cream"]};text-decoration:none;font-family:{sans};font-weight:700;font-size:16px;padding:14px 26px;border-radius:999px;">{esc(cta)}</a>
    </div>
  </td></tr>
  <tr><td style="padding:18px 20px 16px;background:{colors["paper"]};" data-region="advisor">
    {_email_advisor_card(advisor, colors, serif, sans, asset_base=asset_base)}
    <span data-region-end="advisor"></span>
  </td></tr>
  <tr><td style="padding:8px 24px 22px;background:{colors["paper_deep"]};" data-region="compliance">
    {_email_compliance_footer(advisor, colors, sans, unsubscribe_href, asset_base=asset_base)}
    <span data-region-end="compliance"></span>
  </td></tr>
</table>
</div>"""


def _slot(binds: dict, key: str) -> str:
    return esc(binds.get(key, ""))


def _on(active: bool) -> str:
    return " on" if active else ""


def _tile(tile_id: str, label: str, bind: str, binds: dict) -> str:
    return f"""<button type="button" class="tile" data-tile="{esc(tile_id)}">
  <span class="tile-label">{esc(label)}</span>
  <b data-k="{esc(bind)}">{_slot(binds, bind)}</b>
  <span class="tile-more">More details</span>
</button>"""


def _refi_card(index: int, binds: dict) -> str:
    breakeven = binds.get(f"refi{index}BreakEven") or ""
    hidden = "" if breakeven else " hidden"
    return f"""<button type="button" class="refi-card" data-refi="{index}">
  <span class="tile-label" data-k="refi{index}Label">{_slot(binds, f"refi{index}Label")}</span>
  <b data-k="refi{index}Amount">{_slot(binds, f"refi{index}Amount")}</b>
  <span class="refi-rate" data-k="refi{index}Rate">{_slot(binds, f"refi{index}Rate")}</span>
  <span class="refi-breakeven" data-k="refi{index}BreakEven"{hidden}>{esc(breakeven)}</span>
  <span class="tile-more" data-k="refi{index}Note">{_slot(binds, f"refi{index}Note")}</span>
</button>"""


def _market_section(homeowner: dict, report: dict) -> str:
    pulse = report.get("pulse") or {}
    zip_code = str(homeowner.get("zip") or pulse.get("zip") or "")
    temperature = pulse.get("temperature") or {}
    advisor = officer_for_homeowner(homeowner)
    headline = temperature.get("headline") or f"{zip_code} market snapshot"
    sell_note = temperature.get("sell_note") or (
        f"Nearby sales help explain how the {zip_code} market is moving this month."
    )
    basis = temperature.get("basis") or ""
    details = "".join(
        f'<div><span class="eyebrow">{esc(item["label"])}</span><b>{esc(item["value"])}</b></div>'
        for item in (pulse.get("details") or [])
        if item.get("label") not in {"This estimate", "Market temperature"}
    )
    return f"""<section class="block market-card" id="market">
    <p class="eyebrow">Market &amp; comps</p>
    <h2>{esc(zip_code)} market temperature</h2>
    <p class="temp-pill">{esc(headline)}</p>
    {f'<p class="fine">{esc(basis)}</p>' if basis else ""}
    <p class="fine market-note">{esc(sell_note)}</p>
    <div class="pulse-stats">{details}</div>
    <button type="button" class="btn" data-open-message="Market" data-cta-intent="ask_market">Ask {esc(advisor["first_name"])} about the {esc(zip_code)} market</button>
  </section>"""


def _comp_strip(homeowner: dict, sales: list[dict] | None = None) -> str:
    seed = get_homeowner(homeowner["token"]) or homeowner
    sales = sales if sales is not None else comps_for_homeowner(seed, allow_sample=True)
    cards = []
    if not sales:
        return """<section class="block comps" id="comps">
    <h2>Nearby comps</h2>
    <p class="fine">Nearby comps will appear after this month's estimate is opened.</p>
  </section>"""
    for sale in sales[:3]:
        photo = sale.get("photo_src") or sale.get("photo_url") or ""
        img = (
            f'<img src="{esc(photo)}" alt="{esc(sale["address"])}" width="280" height="168">'
            if photo
            else '<div class="comp-fallback">Nearby home</div>'
        )
        dist = (
            f"{sale['distance_miles']} mi"
            if sale.get("distance_miles") is not None
            else (sale.get("neighborhood") or "")
        )
        sold_label = _comp_badge_label(sale)
        sold_html = f'<span class="sold-pill">{esc(sold_label)}</span>' if sold_label else ""
        listing = str(sale.get("listing_url") or "").strip()
        view = '<span class="tile-more">View listing</span>' if listing else ""
        inner = f"""
  {img}
  <div class="comp-body">
    {sold_html}
    <b>{esc(money(sale.get("sold_price") or 0))}</b>
    <span class="comp-addr">{esc(sale.get("address") or "")}</span>
    <span class="fine">{esc(_comp_facts(sale))}</span>
    <span class="fine">{esc(sale.get("neighborhood") or "")} · {esc(dist)}</span>
    {view}
  </div>"""
        if listing:
            cards.append(
                f'<a class="comp-card" href="{esc(listing)}" target="_blank" rel="noopener noreferrer">{inner}</a>'
            )
        else:
            cards.append(f'<div class="comp-card">{inner}</div>')
    return f"""<section class="block comps" id="comps">
    <h2>Nearby comps</h2>
    <div class="comp-row" id="comp-row">{''.join(cards)}</div>
  </section>"""


def page_dashboard(report: dict) -> str:
    homeowner = report["homeowner"]
    binds = report["binds"]
    state = report["state"]
    assumptions = report["assumptions"]
    advisor = officer_for_homeowner(homeowner)
    extra = float(assumptions["extra_monthly"])
    cache_bit = "1" if report["cache_hit"] else "0"
    pulse = report.get("pulse") or {}
    pulse_details = "".join(
        f'<div><span class="eyebrow">{esc(item["label"])}</span><b>{esc(item["value"])}</b></div>'
        for item in (pulse.get("details") or [])
    )
    mailto = f'mailto:{advisor["email"]}?subject={quote("HomeWorth question")}'
    tune = report.get("tune") or {}
    pmi_card = report.get("pmi_card") or {}
    checkin = latest_checkin(homeowner["token"])
    share_url = f"{base_url()}/start?ref={homeowner['token']}"
    boot = json.dumps(
        {
            "token": homeowner["token"],
            "baseValue": state["baseValue"],
            "history": report["history"],
            "historyKind": report.get("history_kind") or "illustrative",
            "cashout": report["cashout"],
            "purchasing": report["purchasing"],
            "refiCards": report["refi_cards"],
            "tune": tune,
            "pmiCard": pmi_card,
            "shareUrl": share_url,
            "mailto": mailto,
            "advisorFirst": advisor["first_name"],
            "state": {
                "value": state["value"],
                "valueMin": state["valueMin"],
                "valueMax": state["valueMax"],
                "valueStep": state["valueStep"],
                "extraMonthly": extra,
            },
        }
    ).replace("<", "\\u003c")
    upgrade_pills = "".join(
        f'<button type="button" class="chip{" on" if key in (tune.get("upgrades") or []) else ""}" data-upgrade="{esc(key)}">{esc(label)}</button>'
        for key, label in UPGRADE_OPTIONS
    )
    checkin_pills = "".join(
        f'<button type="button" class="chip{" on" if checkin and checkin.get("intent") == key else ""}" data-checkin="{esc(key)}">{esc(label)}</button>'
        for key, label in CHECKIN_INTENTS.items()
    )
    pmi_hidden = "" if pmi_card.get("visible") else " hidden"
    reset_hidden = "" if tune.get("active") else " hidden"
    tune_note = "Using your tuned value" if tune.get("active") else ""
    slides = report["cashout"]["slides"]
    first = slides[0]
    checks = "".join(f'<li><span class="check">✓</span><span>{esc(item)}</span></li>' for item in first["checks"])
    dots = "".join(
        f'<button type="button" class="dot{" on" if i == 0 else ""}" data-slide="{i}" aria-label="Idea {i + 1}"></button>'
        for i in range(len(slides))
    )
    body = f"""<div class="digest-shell" id="top">
<label id="hw-haptic-label" class="hw-haptic" aria-hidden="true"><input id="hw-haptic-switch" type="checkbox" switch tabindex="-1" aria-hidden="true"></label>
<main class="digest" data-cache-hit="{cache_bit}" data-property="{esc(homeowner["property_key"])}">
  <header class="digest-top">
    <a class="digest-brand" href="#top">{_mark(28)} <span>{esc(BRAND["product_name"])}</span></a>
    <p class="digest-address">{esc(homeowner["address"])}</p>
    <p class="digest-city">{esc(homeowner["city"])}, {esc(homeowner["state"])} {esc(homeowner["zip"])}</p>
  </header>

  <section class="advisor-strip" data-region="advisor">
    <div class="advisor-avatar" aria-hidden="true">{esc(advisor["name"][:1])}</div>
    <div class="advisor-copy">
      <p class="eyebrow">Your advisor</p>
      <p class="advisor-name">{esc(advisor["name"])}</p>
      <p class="fine">NMLS #{esc(advisor["nmls"])}</p>
    </div>
    <div class="advisor-actions">
      <a class="icon-btn" href="tel:{esc(advisor["phone_tel"])}" data-cta="call_advisor" aria-label="Call {esc(advisor["name"])}">{_icon_phone()}</a>
      <button type="button" class="icon-btn" data-open-message="General" data-cta-intent="message_advisor" aria-label="Message {esc(advisor["name"])}">{_icon_mail()}</button>
    </div>
    <span data-region-end="advisor"></span>
  </section>

  <section class="hero-card" id="hero">
    <p class="hero-kicker">The estimated value of your home is</p>
    <p class="hero-value" data-k="value">{_slot(binds, "value")}</p>
    {f'<p class="gain-badge" data-k="gainBadge">{_slot(binds, "gainBadge")}</p>' if binds.get("gainBadge") else ""}
    <p class="fine tune-note" id="tune-note"{' hidden' if not tune_note else ''}>{esc(tune_note)}</p>
    <button type="button" class="btn ghost" id="open-tune">Tune value</button>
    <button type="button" class="text-link" id="reset-tune"{reset_hidden}>Reset to estimate</button>
    <div class="chart-wrap">
      <svg id="value-chart" viewBox="0 0 360 180" role="img" aria-label="Estimated value history"></svg>
      <div id="chart-tip" class="chart-tip" hidden></div>
      <p class="chart-hint" id="chart-hint">{esc(report.get("history_label") or "Illustrative path from purchase to today")} · Tap + hold on graph</p>
    </div>
    <button type="button" class="pulse" id="open-pulse"><span data-k="zipPulse">{_slot(binds, "zipPulse")}</span> · See why</button>
  </section>

  <section class="worth-card" id="net-worth">
    <p class="hero-kicker">That means the net worth of the home to you is</p>
    <p class="hero-value" data-k="equity">{_slot(binds, "equity")}</p>
    <p class="fine worth-note">If you sold your home today, this is approximately how much you would put in your pocket. It does not include selling fees, e.g. agent commissions, title costs, etc.</p>
    <button type="button" class="btn ghost" id="open-calc">View Calculation</button>
  </section>

  <section class="block" id="purchasing">
    <h2>If you bought another home, how much could you afford?</h2>
    <div class="tile-grid">
      {_tile("buy_home", "Purchase a new home", "buyHome", binds)}
      {_tile("buy_invest", "Buy an investment property", "buyInvest", binds)}
      {_tile("rent_buy", "Rent home & buy another", "rentBuy", binds)}
      {_tile("sell_cash", "Sell & pocket the cash", "sellCash", binds)}
    </div>
  </section>

  <section class="block" id="refi">
    <h2 data-k="refiTitle">{_slot(binds, "refiTitle")}</h2>
    <div class="refi-row">
      {_refi_card(1, binds)}
      {_refi_card(2, binds)}
      {_refi_card(3, binds)}
    </div>
    <p class="fine refi-asof">{esc(binds.get("marketAsOf") or "")} Estimates only. Not an appraisal or a commitment to lend.</p>
  </section>

  <section class="cash-card" id="cashout">
    <div class="cash-nav">
      <button type="button" class="cash-arrow" id="cash-prev" aria-label="Previous idea">‹</button>
      <div class="cash-main">
        <p class="cash-amount" data-k="cashAvail">{_slot(binds, "cashAvail")}</p>
        <p class="cash-title" id="cash-title">{esc(first["title"])}</p>
      </div>
      <button type="button" class="cash-arrow" id="cash-next" aria-label="Next idea">›</button>
    </div>
    <p class="fine" data-k="cashLead">{_slot(binds, "cashLead")}</p>
    <div class="dots" id="cash-dots">{dots}</div>
    <ul class="cash-checks" id="cash-checks">{checks}</ul>
    <button type="button" class="btn" data-open-message="HELOC" data-cta-intent="ask_cashout">Ask {esc(advisor["first_name"])} about this</button>
  </section>

  <section class="pmi-card" id="pmi-card"{pmi_hidden}>
    <p class="eyebrow">Mortgage insurance</p>
    <h2 id="pmi-headline">{esc(pmi_card.get("headline") or "PMI")}</h2>
    <p class="fine" id="pmi-copy">{esc(pmi_card.get("copy") or "")}</p>
    <div id="pmi-ask">
      <p class="fine pmi-ask-label">Do you pay PMI?</p>
      <div class="chips pmi-toggle">
        <button type="button" class="chip{" on" if pmi_card.get("paysPmi") is True else ""}" data-pmi="yes">Yes</button>
        <button type="button" class="chip{" on" if pmi_card.get("paysPmi") is False else ""}" data-pmi="no">No</button>
      </div>
    </div>
    <button type="button" class="btn" data-open-message="PMI" data-cta-intent="drop_pmi">Ask {esc(advisor["first_name"])} about dropping PMI</button>
  </section>

  {_market_section(homeowner, report)}

  {_comp_strip(homeowner, report.get("comps"))}

  <section class="checkin-card" id="checkin-card">
    <p>What's on your mind?</p>
    <div class="chips checkin-pills">{checkin_pills}</div>
    <p id="checkin-status" class="status" hidden></p>
  </section>

  <section class="ask-card">
    <p>Have questions?</p>
    <button type="button" class="btn" data-open-message="General" data-cta-intent="ask_question">What option is best?</button>
    <p id="cta-status" class="status" hidden></p>
  </section>

  <section class="share-card">
    <p>Know someone curious about their home value?</p>
    <button type="button" class="btn secondary" id="share-homeworth">Share HomeWorth</button>
    <p id="share-status" class="fine" hidden></p>
  </section>

  <footer class="legal digest-legal" data-region="compliance">
    <p>{esc(advisor["name"])} · NMLS #{esc(advisor["nmls"])}</p>
    <p>{esc(advisor["company"])} · NMLS #{esc(advisor["company_nmls"])}</p>
    <p class="ehl">{_equal_housing()} {esc(advisor["equal_housing"])}</p>
    <p>Estimates &amp; illustrations only. {esc(BRAND["compliance"]["body"])}</p>
    <p><a class="geo-footer-link" href="/guides">Guides</a> · <a class="geo-footer-link" href="/markets">Markets</a> · <a class="geo-footer-link" href="/brooklyn">Brooklyn neighborhoods</a></p>
    <span data-region-end="compliance"></span>
  </footer>
  <p id="scenario-status" class="fine" role="status"></p>
  <script type="application/json" id="hw-boot">{boot}</script>
</main>
</div>

<div class="modal" id="tune-modal" hidden>
  <div class="modal-card" role="dialog" aria-labelledby="tune-title">
    <button type="button" class="modal-close" data-close="tune-modal" aria-label="Close">×</button>
    <p class="hero-kicker" id="tune-title">Why tune your value?</p>
    <p class="fine">Your home value is an estimate. Fine tune it to optimize your home report.</p>
    <p class="hero-value" id="tune-live" data-k="value">{_slot(binds, "value")}</p>
    <div class="ruler" id="ruler" tabindex="0" aria-label="Tune value dial">
      <div class="ruler-track" id="ruler-track"></div>
      <div class="ruler-needle" aria-hidden="true"></div>
    </div>
    <div class="range-row">
      <div><span class="eyebrow">Low range</span><b data-k="lowRange">{_slot(binds, "lowRange")}</b></div>
      <div><span class="eyebrow">High range</span><b data-k="highRange">{_slot(binds, "highRange")}</b></div>
    </div>
    <p class="fine upgrade-label">Optional: any recent upgrades?</p>
    <div class="chips upgrade-pills" id="upgrade-pills">{upgrade_pills}</div>
    <label class="expert">
      <input type="checkbox" id="expert-opinion">
      <span>Want an expert opinion? {esc(advisor["first_name"])} can review if <b id="expert-amount" data-k="value">{_slot(binds, "value")}</b> looks right for your area</span>
    </label>
    <button type="button" class="btn wide" id="use-tune" data-k="tuneUse">{_slot(binds, "tuneUse")}</button>
    <button type="button" class="text-link" id="reset-tune-modal"{reset_hidden}>Reset to estimate</button>
  </div>
</div>

<div class="modal" id="calc-modal" hidden>
  <div class="modal-card" role="dialog" aria-labelledby="calc-title">
    <button type="button" class="modal-close" data-close="calc-modal" aria-label="Close">×</button>
    <p class="hero-kicker" id="calc-title">View Calculation</p>
    <div class="calc-grid">
      <div><span class="eyebrow">Estimated value</span><b data-k="value">{_slot(binds, "value")}</b></div>
      <div><span class="eyebrow">Remaining balance</span><b data-k="balance">{_slot(binds, "balance")}</b></div>
      <div><span class="eyebrow">Net equity</span><b data-k="equity">{_slot(binds, "equity")}</b></div>
      <div><span class="eyebrow">Original loan</span><b data-k="originalLoan">{_slot(binds, "originalLoan")}</b></div>
      <div><span class="eyebrow">Principal paid</span><b data-k="principalPaid">{_slot(binds, "principalPaid")}</b></div>
      <div><span class="eyebrow">Interest paid</span><b data-k="interestPaid">{_slot(binds, "interestPaid")}</b></div>
    </div>
    <div class="meter" aria-hidden="true"><span class="eq" id="bar-equity" style="width:{state['equityPct']:.2f}%"></span><span class="bal" id="bar-balance" style="width:{max(0, 100 - state['equityPct']):.2f}%"></span></div>
    <p class="fine">Payoff progress · <b data-k="principalShare">{_slot(binds, "principalShare")}</b> of the original loan · <span data-k="paymentsMade">{_slot(binds, "paymentsMade")}</span> payments illustrated</p>
    <label class="slider" for="extra">Extra monthly principal <output data-k="extraLabel">{_slot(binds, "extraLabel")}</output></label>
    <input id="extra" type="range" min="0" max="2000" step="25" value="{int(extra)}" aria-label="Extra monthly principal">
    <p class="fine">Illustrated payoff <b data-k="payoffWhen">{_slot(binds, "payoffWhen")}</b> · <span data-k="interestBadge">{_slot(binds, "interestBadge")}</span></p>
  </div>
</div>

<div class="modal" id="detail-modal" hidden>
  <div class="modal-card" role="dialog" aria-labelledby="detail-title">
    <button type="button" class="modal-close" data-close="detail-modal" aria-label="Close">×</button>
    <p class="hero-kicker" id="detail-title">Details</p>
    <p class="hero-value" id="detail-amount"></p>
    <p class="fine" id="detail-copy"></p>
    <button type="button" class="btn wide" id="detail-cta">Ask {esc(advisor["first_name"])} about this</button>
    <p id="detail-status" class="status" hidden></p>
  </div>
</div>

<div class="modal" id="message-modal" hidden>
  <div class="modal-card" role="dialog" aria-labelledby="message-title">
    <button type="button" class="modal-close" data-close="message-modal" aria-label="Close">×</button>
    <p class="hero-kicker" id="message-title">Ask {esc(advisor["first_name"])}</p>
    <p class="topic-pill" id="message-topic">General</p>
    <label class="message-label" for="message-note">A short note
      <textarea id="message-note" maxlength="1000" rows="4" placeholder="What would you like to ask?"></textarea>
    </label>
    <button type="button" class="btn wide" id="send-message">Send</button>
    <p class="fine message-fallback">Or <a href="tel:{esc(advisor["phone_tel"])}" data-cta="call_advisor">call {esc(advisor["phone_display"])}</a> · <a href="{esc(mailto)}">email {esc(advisor["first_name"])}</a></p>
    <p id="message-status" class="status" hidden></p>
  </div>
</div>

<div class="modal" id="pulse-modal" hidden>
  <div class="modal-card" role="dialog" aria-labelledby="pulse-title">
    <button type="button" class="modal-close" data-close="pulse-modal" aria-label="Close">×</button>
    <p class="hero-kicker" id="pulse-title">{esc(homeowner["zip"])} market pulse</p>
    <div class="pulse-stats">{pulse_details}</div>
    <p class="fine">{esc(pulse.get("summary") or binds.get("zipPulse") or "")}</p>
    <button type="button" class="btn wide" data-close="pulse-modal">Got it</button>
  </div>
</div>"""
    title = f"{BRAND['product_name']} · {homeowner['address']}"
    return document(title, body, scripts=("dashboard.js",))


def intro_email_inner(homeowner: dict, start_href: str, touch: dict, unsubscribe_href: str = "") -> str:
    colors = BRAND["colors"]
    advisor = officer_for_homeowner(homeowner)
    serif = BRAND["fonts"]["display_stack"].replace('"', "'")
    sans = BRAND["fonts"]["sans_stack"].replace('"', "'")
    first = homeowner.get("first_name") or "there"
    return f"""<div class="mail">
<table role="presentation" width="100%" style="width:100%;background:{colors["paper"]};border-collapse:collapse;">
  <tr><td style="background:{colors["navy"]};padding:22px 24px;text-align:center;">
    <div style="font-family:{serif};font-weight:400;font-size:32px;line-height:1;color:{colors["paper"]};letter-spacing:-.03em;">{esc(BRAND["product_name"])}</div>
  </td></tr>
  <tr><td style="padding:36px 24px 12px;background:{colors["navy"]};text-align:center;color:{colors["paper"]};">
    <p style="margin:0 0 10px;font-family:{sans};font-size:14px;color:{colors["gold_soft"]};">Hi {esc(first)}</p>
    <h1 style="font-family:{serif};font-weight:400;font-size:42px;line-height:1.02;letter-spacing:-.03em;margin:0;color:{colors["paper"]};">{esc(touch["headline"])}</h1>
    <p style="margin:16px 0 0;font-family:{sans};font-size:16px;color:{colors["gold_soft"]};">{esc(touch["line"])}</p>
    <div style="margin-top:22px;">
      <a class="cta" href="{esc(start_href)}" style="display:inline-block;background:{colors["accent"]};color:{colors["cream"]};text-decoration:none;font-family:{sans};font-weight:700;font-size:18px;padding:16px 28px;border-radius:999px;">See your home's value</a>
    </div>
  </td></tr>
  <tr><td style="padding:22px 24px;background:{colors["paper"]};" data-region="advisor">
    {_email_advisor_card(advisor, colors, serif, sans, asset_base=base_url())}
    <span data-region-end="advisor"></span>
  </td></tr>
  <tr><td style="padding:8px 24px 22px;background:{colors["paper_deep"]};" data-region="compliance">
    {_email_compliance_footer(advisor, colors, sans, unsubscribe_href, asset_base=base_url())}
    <span data-region-end="compliance"></span>
  </td></tr>
</table>
</div>"""


def page_unsubscribe(homeowner: dict, *, resubscribed: bool = False) -> str:
    first = homeowner.get("first_name") or "there"
    token = homeowner.get("token") or ""
    reason = (homeowner.get("suppressed_reason") or "").strip()
    if resubscribed:
        title = "You're subscribed again"
        lede = "HomeWorth monthly estimates can reach this inbox again."
        action = ""
    elif homeowner.get("email_suppressed") and reason in {"bounce", "complaint"}:
        title = "This inbox is paused"
        lede = (
            "HomeWorth stopped sending because mail could not be delivered or a spam report was received. "
            "Ask your loan officer if you want these emails restored."
        )
        action = ""
    else:
        title = "You're unsubscribed"
        lede = "HomeWorth will stop sending monthly estimates and intro emails to this address."
        action = f"""<form method="post" action="/unsubscribe/{esc(token)}/resubscribe">
      <button class="btn" type="submit">Resubscribe</button>
    </form>"""
    advisor = officer_for_homeowner(homeowner)
    body = f"""{_header(eyebrow="Email preferences", show_demo_nav=False, brand_href="/start")}
<main class="wrap narrow">
  <p class="eyebrow">HomeWorth</p>
  <h1>{esc(title)}</h1>
  <p class="lede">Hi {esc(first)}. {esc(lede)}</p>
  {action}
  <footer class="legal" data-region="compliance">
    <p>{esc(BRAND["compliance"]["body"])}</p>
    <p>{esc(advisor["name"])} · NMLS #{esc(advisor["nmls"])}</p>
    <p>{esc(advisor["company"])} · NMLS #{esc(advisor["company_nmls"])}</p>
    <p class="ehl">{_equal_housing()} {esc(advisor["equal_housing"])}</p>
    <span data-region-end="compliance"></span>
  </footer>
</main>"""
    return document(f"{BRAND['product_name']} · email preferences", body)


def page_intro_preview(homeowner: dict, touch_number: int, html: str) -> str:
    body = f"""{_header(eyebrow="Intro email")}
<main class="wrap">
  <div class="preview-bar">
    <div>
      <p class="eyebrow">Touch {esc(touch_number)} of 5</p>
      <h1 style="font-size:40px">See your home's value</h1>
    </div>
  </div>
  <div class="stage"><div class="frame desk" id="frame">{html}</div></div>
</main>"""
    return document(f"{BRAND['product_name']} · intro touch {touch_number}", body)


def page_start(homeowner: dict | None = None, ref: str = "") -> str:
    advisor = officer_for_homeowner(homeowner)
    token = (homeowner or {}).get("token") or ""
    boot = json.dumps(
        {
            "token": token,
            "ref": ref or "",
            "name": full_name(homeowner) if homeowner else "",
            "email": (homeowner or {}).get("email") or "",
            "address": (homeowner or {}).get("address") or "",
            "city": (homeowner or {}).get("city") or "",
            "state": (homeowner or {}).get("state") or "",
            "zip": (homeowner or {}).get("zip") or "",
            "fullAddress": full_address(homeowner) if homeowner and homeowner.get("address") else "",
            "mapsEnabled": bool(google_maps_api_key()),
        }
    ).replace("<", "\\u003c")
    maps_key = google_maps_api_key()
    extra_head = entity_graph_html(
        url=f"{SITE}/start",
        service_type="Homeowner equity dashboard",
    )
    if maps_key:
        extra_head += (
            '<script src="https://maps.googleapis.com/maps/api/js?key='
            f'{esc(maps_key)}&libraries=places" async defer></script>'
        )
    body = f"""<div class="digest-shell" id="top">
<label id="hw-haptic-label" class="hw-haptic" aria-hidden="true"><input id="hw-haptic-switch" type="checkbox" switch tabindex="-1" aria-hidden="true"></label>
<main class="digest start-shell">
  <header class="digest-top">
    <a class="digest-brand" href="#top">{_mark(28)} <span>{esc(BRAND["product_name"])}</span></a>
  </header>

  <section class="start-hero" id="step-home">
    <h1>See your home's value</h1>
    <button type="button" class="btn wide start-choice" data-step="manual">Enter loan details</button>
    <button type="button" class="btn secondary wide start-choice" data-step="upload">Upload Mortgage statement</button>
  </section>

  <section class="start-card" id="step-manual" hidden>
    <h1>See your home's value</h1>
    <form id="manual-form" class="start-form">
      <label>Property address
        <span class="hw-address-field">
          <input id="manual-address" name="full_address" autocomplete="off" autocapitalize="words" spellcheck="false" required placeholder="123 Main St, City, ST 00000" role="combobox" aria-autocomplete="list" aria-expanded="false" aria-controls="manual-address-suggest">
          <ul id="manual-address-suggest" class="hw-suggest" role="listbox" hidden></ul>
        </span>
      </label>
      <label>Current loan balance
        <input name="mortgage_balance" inputmode="decimal" required placeholder="$">
      </label>
      <label>Interest rate
        <input name="rate" inputmode="decimal" required placeholder="%">
      </label>
      <label>Monthly principal &amp; interest <span class="fine">optional</span>
        <input name="monthly_pi" inputmode="decimal" placeholder="$">
      </label>
      <label>Name
        <input name="name" autocomplete="name" required>
      </label>
      <label>Email
        <input type="email" name="email" autocomplete="email" required>
      </label>
      <button type="button" class="btn wide" id="manual-continue">Continue</button>
    </form>
  </section>

  <section class="start-card" id="step-upload" hidden>
    <h1>Upload your mortgage statement</h1>
    <form id="upload-form" class="start-form">
      <label class="upload-drop">PDF or photo
        <input id="statement-file" type="file" name="file" accept=".pdf,image/*" required>
      </label>
      <button type="submit" class="btn wide">Read statement</button>
    </form>
    <p class="fine" id="upload-status"></p>
    <button type="button" class="btn secondary wide" data-step="manual">Enter details instead</button>
  </section>

  <section class="start-card" id="step-confirm" hidden>
    <h1>Looks right?</h1>
    <form id="confirm-form" class="start-form">
      <label>Property address
        <span class="hw-address-field">
          <input id="confirm-address" name="full_address" autocomplete="off" autocapitalize="words" spellcheck="false" required role="combobox" aria-autocomplete="list" aria-expanded="false" aria-controls="confirm-address-suggest">
          <ul id="confirm-address-suggest" class="hw-suggest" role="listbox" hidden></ul>
        </span>
      </label>
      <label>Current loan balance
        <input name="mortgage_balance" inputmode="decimal" required>
      </label>
      <label>Interest rate
        <input name="rate" inputmode="decimal" required>
      </label>
      <label>Monthly principal &amp; interest
        <input name="monthly_pi" inputmode="decimal">
      </label>
      <label>Name
        <input name="name" required>
      </label>
      <label>Email
        <input type="email" name="email" required>
      </label>
      <button type="submit" class="btn wide">See my home's value</button>
    </form>
    <p class="fine" id="confirm-status"></p>
  </section>

  <p class="fine start-discover">After the equity check, local pages cover a <a class="geo-inline-link" href="/brooklyn/heloc">Brooklyn HELOC</a>, <a class="geo-inline-link" href="/brooklyn/dscr-loans">Brooklyn DSCR loans</a>, <a class="geo-inline-link" href="/brooklyn/self-employed-mortgages">self-employed mortgages</a>, and an <a class="geo-inline-link" href="/brooklyn/investment-property-heloc">investment-property HELOC</a>. Neighborhood and regional context starts on <a class="geo-inline-link" href="/brooklyn">Brooklyn</a>, <a class="geo-inline-link" href="/guides">guides</a>, and <a class="geo-inline-link" href="/markets">markets</a>.</p>
  <footer class="legal digest-legal" data-region="compliance">
    <p>{esc(advisor["name"])} · NMLS #{esc(advisor["nmls"])}</p>
    <p>{esc(advisor["company"])} · NMLS #{esc(advisor["company_nmls"])}</p>
    <p class="ehl">{_equal_housing()} {esc(advisor["equal_housing"])}</p>
    <p>{esc(BRAND["compliance"]["body"])}</p>
    <p><a class="geo-footer-link" href="/guides">Guides</a> · <a class="geo-footer-link" href="/markets">Markets</a> · <a class="geo-footer-link" href="/brooklyn">Brooklyn neighborhoods</a></p>
    <span data-region-end="compliance"></span>
  </footer>
  <script type="application/json" id="hw-start-boot">{boot}</script>
</main>
</div>"""
    return document(
        f"{BRAND['product_name']} · See your home's value",
        body,
        scripts=("start.js",),
        extra_head=extra_head,
    )


def page_not_found() -> str:
    body = f"""{_header(eyebrow="HomeWorth", brand_href="/start", show_demo_nav=False)}
<main class="wrap narrow">
  <h1>This report link is not available.</h1>
  <p>Open your HomeWorth invite, or start with your address to see an estimate.</p>
  <p><a class="btn" href="/start">See your home's value</a></p>
</main>"""
    return document(f"{BRAND['product_name']} · report not found", body)
