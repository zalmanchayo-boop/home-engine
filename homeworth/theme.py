"""HomeWorth CSS, generated from the brand tokens."""
from __future__ import annotations

from .brand import BRAND


def render_css() -> str:
    colors = BRAND["colors"]
    fonts = BRAND["fonts"]
    variables = "".join(f"--{name.replace('_', '-')}:{value};" for name, value in colors.items())
    return f"""
:root {{{variables}
  --display:{fonts["display_stack"]};
  --sans:{fonts["sans_stack"]};
}}
* {{ box-sizing: border-box; }}
[hidden] {{ display: none !important; }}
[data-region-end] {{ display: none; }}
html {{ -webkit-text-size-adjust: 100%; }}
body {{
  margin: 0;
  background: var(--paper);
  color: var(--ink);
  font-family: var(--sans);
  font-size: 16px;
  line-height: 1.45;
}}
a {{ color: inherit; }}
button, input, textarea {{ font: inherit; color: inherit; }}
:focus-visible {{ outline: 2px solid var(--accent); outline-offset: 3px; }}
h1, h2, .brand b, .yours, .num, .reward, .verdict, .flow b, .card .who,
.hero-value, .advisor-name, .cash-amount, .tile b, .refi-card b, .digest-brand span {{
  font-family: var(--display);
  font-weight: 400;
  font-style: normal;
  letter-spacing: -0.03em;
  line-height: 1.05;
  font-variant-numeric: tabular-nums lining-nums;
  color: var(--navy);
}}
h1 {{ font-size: clamp(34px, 5vw, 52px); line-height: 1.02; margin: 6px 0 14px; }}
h2 {{ font-size: 30px; line-height: 1.05; margin: 0; }}
h3 {{ font-family: var(--display); font-weight: 400; letter-spacing: -0.03em; color: var(--navy); font-size: 26px; line-height: 1.1; margin: 0 0 8px; }}

.top {{
  display: flex; align-items: center; justify-content: space-between; gap: 16px;
  padding: 16px 22px; background: var(--paper); color: var(--navy);
  border-bottom: 1px solid var(--line);
}}
.brand {{ display: flex; align-items: center; gap: 12px; text-decoration: none; color: var(--navy); }}
.brand b {{ font-size: 26px; line-height: 1; }}
.brand small {{ display: block; color: var(--muted); font-family: var(--sans); font-size: 12px; letter-spacing: 0; margin-top: 3px; font-weight: 500; }}
.top nav {{ display: flex; gap: 14px; align-items: center; font-size: 14px; font-weight: 600; }}
.top nav a {{ color: var(--navy); text-decoration: none; }}
.pill {{
  display: inline-flex; align-items: center;
  border-radius: 999px; padding: 3px 9px; font-size: 11px; letter-spacing: .12em;
  text-transform: uppercase; font-weight: 700; background: var(--gold-soft); color: var(--gold-ink);
}}
.pill.on-dark {{ background: transparent; color: var(--navy); border: 1px solid var(--line-strong); }}

.wrap {{ width: min(1080px, calc(100% - 32px)); margin: 0 auto; padding: 28px 0 72px; }}
.wrap.narrow {{ width: min(720px, calc(100% - 28px)); }}
.lede {{ max-width: 46ch; color: var(--muted); }}
.eyebrow {{
  margin: 0; font-size: 12px; letter-spacing: .14em; text-transform: uppercase;
  color: var(--muted); font-weight: 700;
}}
.fine {{ color: var(--muted); font-size: 14px; }}
.ask {{ margin: 16px 0 8px; font-weight: 700; color: var(--navy); }}

.cards {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin: 22px 0; }}
.card, .module, .panel {{
  background: var(--card);
  border: 1px solid var(--line);
  border-radius: 22px;
}}
.card {{ padding: 16px 16px 18px; display: flex; flex-direction: column; }}
.card .actions {{ margin-top: auto; padding-top: 8px; }}
.card .who {{ font-size: 26px; margin: 8px 0 2px; }}
.module {{ padding: 18px 18px 16px; margin: 12px 0; }}
.num {{
  font-size: clamp(34px, 5vw, 48px);
  line-height: 1;
  margin: 4px 0;
}}
.num.mid {{ font-size: clamp(28px, 4vw, 36px); line-height: 1.02; }}
.yours {{ font-size: clamp(44px, 8vw, 68px); line-height: 1; margin: 0; }}

.meter, .timeline {{
  display: flex; height: 22px; border-radius: 999px; overflow: hidden;
  background: var(--paper-deep); margin: 12px 0 8px;
}}
.meter span, .timeline span {{ display: block; height: 100%; }}
.meter .eq {{ background: var(--gold); }}
.meter .bal {{ background: var(--navy); }}
.timeline span {{ background: var(--accent); border-radius: 999px; }}
.pair, .quad, .flow {{
  display: grid; gap: 10px; margin-top: 12px;
}}
.pair {{ grid-template-columns: 1fr 1fr; }}
.quad {{ grid-template-columns: repeat(4, 1fr); }}
.flow {{ grid-template-columns: 1fr auto 1fr auto 1fr; align-items: center; }}
.quad b {{
  display: block; font-family: var(--sans); font-weight: 600; font-size: 20px;
  font-variant-numeric: tabular-nums lining-nums; color: var(--navy); letter-spacing: 0;
}}
.flow b {{ display: block; font-size: clamp(22px, 3vw, 28px); line-height: 1.05; }}
.quad span, .flow .eyebrow {{ display: block; }}
.arrow {{ color: var(--gold-ink); font-size: 22px; text-align: center; }}

.rewards {{ display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin: 12px 0; }}
.reward {{
  margin: 0; background: var(--accent-soft); color: var(--navy);
  border-radius: 16px; padding: 12px 14px;
  font-size: 26px; line-height: 1.05;
}}
.reward.gold {{ background: var(--gold-soft); color: var(--navy); }}
.verdict {{
  margin: 12px 0; padding: 14px 16px; border-radius: 16px;
  background: var(--navy); color: var(--paper);
  font-size: 28px; line-height: 1.08;
}}
.goldchip {{
  display: inline-flex; align-items: center; border-radius: 999px;
  background: var(--gold-soft); color: var(--gold-ink);
  padding: 6px 12px; font-size: 13px; font-weight: 700;
}}
.rowhead {{ display: flex; justify-content: space-between; gap: 10px; align-items: center; flex-wrap: wrap; }}

.chips {{ display: flex; flex-wrap: wrap; gap: 8px; margin: 10px 0; }}
.chip {{
  border: 1px solid var(--line-strong); background: var(--card); color: var(--navy);
  border-radius: 999px; padding: 10px 14px; font-weight: 700; cursor: pointer; min-height: 44px;
}}
.chip.on {{ background: var(--accent); color: var(--cream); border-color: var(--accent); }}
.chip:hover {{ border-color: var(--navy); }}
.step {{
  width: 44px; height: 44px; border-radius: 999px; border: 1px solid var(--line-strong);
  background: var(--card); color: var(--navy); font-size: 22px; cursor: pointer; font-weight: 700;
}}
.tune {{ display: grid; grid-template-columns: 44px 1fr 44px; gap: 8px; align-items: center; }}
input[type=range] {{ width: 100%; accent-color: var(--accent); }}
.slider {{ display: block; margin: 12px 0 6px; }}
.slider label, label.slider {{ display: flex; justify-content: space-between; font-weight: 700; color: var(--navy); }}
.slider output {{ font-variant-numeric: tabular-nums; }}

.btn {{
  display: inline-flex; justify-content: center; align-items: center; text-align: center;
  text-decoration: none; border: 0; cursor: pointer; border-radius: 999px;
  padding: 12px 16px; background: var(--accent); color: var(--cream); font-weight: 700;
  min-height: 44px;
}}
.btn:hover {{ background: var(--accent-dark); color: var(--cream); }}
.btn.secondary, .btn.ghost {{ background: var(--card); color: var(--navy); border: 1px solid var(--line-strong); }}
.btn.secondary:hover, .btn.ghost:hover {{ background: var(--paper-deep); color: var(--navy); }}
.btn.wide {{ width: 100%; margin-top: 14px; min-height: 52px; font-size: 17px; }}
.actions {{ display: flex; flex-direction: column; gap: 8px; }}
.status {{
  margin: 8px 0 0; padding: 12px 14px; border-radius: 14px;
  background: var(--gold-soft); color: var(--navy); font-weight: 700;
}}

.advisor h2 {{ font-size: 32px; }}
.advisor .chip {{ background: var(--accent); color: var(--cream); border-color: var(--accent); }}
.advisor .chip:hover {{ background: var(--accent-dark); color: var(--cream); }}
.ehl {{ display: flex; align-items: center; gap: 8px; font-size: 13px; color: var(--muted); margin: 8px 0 0; }}
footer.legal {{ margin-top: 18px; color: var(--muted); font-size: 12px; line-height: 1.5; }}
footer.legal p {{ margin: 0 0 6px; }}
.wrap footer.legal {{ margin-top: 28px; }}
.geo-footer-link {{ color: var(--muted); font-weight: 600; text-decoration: none; }}
.geo-footer-link:hover {{ color: var(--navy); }}

.geo-wrap {{ padding-top: 14px; }}
.geo-lede {{ max-width: 62ch; }}
.geo-wrap .pill, .geo-wrap .goldchip {{ color: var(--navy); }}
.geo-top nav a, .geo-crumbs a {{
  display: inline-flex; align-items: center; min-height: 44px; padding: 0 4px;
}}
.geo-crumbs {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; color: var(--muted); font-size: 13px; font-weight: 600; margin: 0 0 10px; }}
.geo-crumbs a {{ color: var(--accent); text-decoration: none; }}
.geo-hero h1 {{ font-size: clamp(30px, 4.4vw, 44px); margin: 4px 0 10px; }}
.geo-lead, .geo-intro p, .geo-section-lead, .geo-compare p {{ max-width: 68ch; }}
.geo-lead {{ margin: 10px 0 12px; }}
.geo-intro {{ margin: 8px 0 4px; }}
.geo-intro p {{ margin: 0 0 10px; }}
.geo-glance {{
  display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px;
  background: var(--card); border: 1px solid var(--line); border-radius: 18px;
  padding: 12px; margin: 0 0 12px;
}}
.geo-glance b {{
  display: block; margin-top: 4px; color: var(--navy); font-size: 15px; line-height: 1.3; font-weight: 700;
}}
.geo-cta-actions {{ display: flex; flex-wrap: wrap; gap: 10px; margin: 12px 0 8px; }}
.geo-hero-ctas {{ margin-top: 4px; }}
.geo-hub-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px; margin: 22px 0; }}
.geo-hub-card h2 {{ font-size: 28px; margin: 10px 0 8px; }}
.geo-hub-card p {{ margin: 0 0 8px; }}
.geo-section {{ margin: 22px 0 8px; }}
.geo-section h2, .geo-compare h2 {{ margin-bottom: 10px; }}
.geo-section-lead {{ margin: 0 0 12px; color: var(--ink-soft); }}
.geo-scan-grid, .geo-steps {{
  display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin: 0; padding: 0;
}}
.geo-steps {{ grid-template-columns: repeat(2, 1fr); list-style: none; }}
.geo-scan-card {{
  background: var(--card); border: 1px solid var(--line); border-radius: 18px;
  padding: 14px 14px 12px;
}}
.geo-scan-card h3, .geo-scan-card b {{
  display: block; font-family: var(--display); font-weight: 400; letter-spacing: -.03em;
  color: var(--navy); font-size: 22px; line-height: 1.15; margin: 0 0 6px;
}}
.geo-scan-card p {{ margin: 0; font-size: 15px; }}
.geo-example-label {{
  margin: 0 0 6px; color: var(--gold-ink); font-size: 12px; font-weight: 700;
  letter-spacing: .08em; text-transform: uppercase;
}}
.geo-example-card {{ border-color: var(--gold-soft); }}
.geo-step-num {{
  display: inline-flex; align-items: center; justify-content: center;
  width: 28px; height: 28px; border-radius: 999px; margin-bottom: 8px;
  background: var(--gold-soft); color: var(--navy); font-weight: 700; font-size: 13px;
}}
.geo-compare {{ margin: 16px 0; }}
.geo-faq-list {{ display: grid; gap: 8px; }}
.geo-faq {{
  background: var(--card); border: 1px solid var(--line); border-radius: 16px;
  padding: 0; margin: 0;
}}
.geo-faq summary {{
  cursor: pointer; list-style: none; display: flex; justify-content: space-between;
  gap: 12px; align-items: center; padding: 14px 16px; min-height: 48px;
  color: var(--navy); font-weight: 700;
}}
.geo-faq summary::-webkit-details-marker {{ display: none; }}
.geo-faq summary::after {{
  content: "+"; flex: none; width: 28px; height: 28px; border-radius: 999px;
  display: inline-flex; align-items: center; justify-content: center;
  background: var(--gold-soft); color: var(--navy); font-size: 20px; line-height: 1;
}}
.geo-faq[open] summary::after {{ content: "–"; }}
.geo-faq p {{ margin: 0; padding: 0 16px 16px; }}
.geo-related {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin: 12px 0 8px; }}
.geo-related-card {{
  display: flex; flex-direction: column; gap: 6px; text-decoration: none;
  background: var(--card); border: 1px solid var(--line); border-radius: 18px; padding: 14px 16px;
}}
.geo-related-card b {{ font-family: var(--display); font-weight: 400; font-size: 24px; color: var(--navy); letter-spacing: -.03em; }}
.geo-related-card span {{ color: var(--muted); font-size: 14px; }}
.geo-inline-link {{
  color: var(--accent); font-weight: 600; text-decoration: underline;
  text-underline-offset: 2px; text-decoration-thickness: 1px;
}}
.geo-inline-link:hover {{ color: var(--navy); }}
.start-discover {{ margin: 16px 0 8px; }}
.start-discover .geo-inline-link {{ color: var(--accent); }}
.guide-answer {{
  max-width: 68ch; margin: 8px 0 12px; font-size: 18px; line-height: 1.45; color: var(--ink);
}}
.guide-qa p {{ max-width: 68ch; }}
.guide-table-wrap {{ overflow-x: auto; margin: 8px 0 4px; }}
.guide-table {{ min-width: 0; }}
.guide-table th, .guide-table td {{ white-space: normal; padding-right: 12px; }}
.hw-review-proof {{
  background: var(--paper);
  color: var(--navy);
  border: 1px solid var(--line);
  border-radius: 18px;
  padding: 14px 16px 12px;
  margin: 14px 0 8px;
}}
.hw-review-kicker {{
  margin: 0 0 6px; font-size: 11px; letter-spacing: .14em; text-transform: uppercase;
  font-weight: 700; color: var(--muted);
}}
.hw-review-rating {{
  margin: 0 0 4px; font-family: var(--display); font-size: 24px; line-height: 1.15;
  color: var(--navy); font-weight: 400;
}}
.hw-review-rating b {{ font-weight: 400; }}
.hw-review-star {{ color: var(--gold); }}
.hw-review-sources {{ margin: 0 0 8px; font-size: 13px; color: var(--muted); }}
.hw-review-links {{ display: flex; flex-wrap: wrap; gap: 8px 14px; margin: 0 0 8px; }}
.hw-review-links a {{ color: var(--accent); font-weight: 700; font-size: 14px; text-decoration: none; }}
.hw-review-links a:hover {{ text-decoration: underline; }}
.hw-review-advisor {{ margin: 0; font-size: 12px; line-height: 1.45; color: var(--muted); }}
.geo-footer-nav {{ margin-top: 8px; }}
.geo-compliance {{ margin-top: 22px; }}
.geo-compliance p {{ margin: 0 0 6px; }}
.geo-compliance a.nowrap {{ white-space: nowrap; }}
.geo-cta h2 {{ margin: 6px 0 8px; }}
@media (max-width: 860px) {{
  .geo-hub-grid, .geo-related, .geo-glance, .geo-scan-grid, .geo-steps {{ grid-template-columns: 1fr; }}
  .top {{ flex-wrap: wrap; }}
  .top nav {{ flex-wrap: wrap; justify-content: flex-end; }}
  .geo-top .pill {{ display: none; }}
  .geo-top nav {{ width: 100%; justify-content: flex-start; }}
  .geo-hero h1 {{ font-size: clamp(28px, 8vw, 34px); margin-bottom: 8px; }}
  .geo-hero .goldchip {{ display: none; }}
  .geo-section {{ margin: 16px 0 6px; }}
  .geo-crumbs a {{ min-height: 32px; }}
  .geo-top {{ padding-top: 12px; padding-bottom: 10px; }}
  .geo-glance {{ padding: 10px; gap: 8px; }}
  .geo-lead {{ margin: 8px 0 10px; }}
  .geo-hero-ctas .btn {{ width: 100%; }}
  .guide-table {{ font-size: 13px; }}
  .guide-table th, .guide-table td {{ padding: 8px 8px 8px 0; }}
  .hw-review-rating {{ font-size: 22px; }}
  .hw-review-proof {{ padding: 12px 14px 10px; }}
}}

.panel {{ padding: 16px 18px 8px; margin: 18px 0; }}
.panel h2 {{ margin-bottom: 4px; }}
table.grid {{ width: 100%; border-collapse: collapse; font-size: 14px; }}
table.grid th {{ text-align: left; font-size: 11px; letter-spacing: .12em; text-transform: uppercase; color: var(--muted); font-weight: 700; }}
table.grid th, table.grid td {{ padding: 10px 8px 10px 0; border-bottom: 1px solid var(--line); vertical-align: top; }}
table.grid td.numcell {{ font-variant-numeric: tabular-nums; white-space: nowrap; }}

.stage {{ display: flex; justify-content: center; padding: 8px 0 40px; }}
.frame {{ width: 640px; max-width: 100%; transition: width .2s ease; }}
.frame.phone {{ width: 390px; }}
.preview-bar {{ display: flex; justify-content: space-between; gap: 12px; align-items: center; flex-wrap: wrap; margin: 18px 0; }}
.seg {{ display: inline-flex; padding: 4px; background: var(--card); border: 1px solid var(--line); border-radius: 999px; }}
.seg button {{ border: 0; background: transparent; border-radius: 999px; padding: 8px 14px; cursor: pointer; font-weight: 700; color: var(--navy); }}
.seg button.on {{ background: var(--navy); color: var(--paper); }}
.mail {{
  background: var(--card); border-radius: 18px; overflow: hidden;
  border: 1px solid var(--line); box-shadow: 0 16px 40px rgba(45,58,80,.08);
}}
.mail table {{ width: 100%; border-collapse: collapse; }}
.mail a.cta {{ border-radius: 999px; }}

.hw-haptic {{
  position: fixed; left: 0; top: 0; width: 1px; height: 1px; margin: 0; padding: 0;
  overflow: hidden; opacity: 0; z-index: 0;
}}
.hw-haptic input {{
  position: absolute; width: 1px; height: 1px; margin: 0; opacity: 0;
}}
.nowrap {{ white-space: nowrap; }}

.digest-shell {{ min-height: 100vh; background: var(--paper); }}
.digest {{
  width: min(430px, 100%);
  margin: 0 auto;
  padding: 18px 16px 48px;
}}
.digest-top {{ text-align: center; padding: 6px 8px 10px; }}
.digest-brand {{
  display: inline-flex; align-items: center; gap: 8px; text-decoration: none;
  color: var(--navy); margin-bottom: 14px;
}}
.digest-brand span {{ font-size: 26px; }}
.digest-address {{
  margin: 0; font-family: var(--display); font-size: 28px; color: var(--navy); letter-spacing: -.03em;
}}
.digest-city {{ margin: 4px 0 0; color: var(--muted); font-size: 14px; }}

.advisor-strip {{
  display: grid; grid-template-columns: 48px 1fr auto; gap: 10px; align-items: center;
  background: var(--card); border: 1px solid var(--line); border-radius: 18px;
  padding: 10px 12px; margin: 8px 0 14px;
}}
.advisor-avatar {{
  width: 48px; height: 48px; border-radius: 999px; background: var(--navy); color: var(--gold);
  display: flex; align-items: center; justify-content: center;
  font-family: var(--display); font-size: 24px;
}}
.advisor-name {{ margin: 2px 0 0; font-size: 22px; }}
.advisor-actions {{ display: flex; gap: 8px; }}
.icon-btn {{
  width: 42px; height: 42px; border-radius: 999px; border: 1px solid var(--line);
  background: var(--accent-soft); color: var(--accent); display: inline-flex;
  align-items: center; justify-content: center; cursor: pointer; text-decoration: none;
}}

.hero-card, .worth-card, .cash-card, .ask-card, .block, .pmi-card, .checkin-card, .share-card {{
  background: var(--card); border: 1px solid var(--line); border-radius: 24px;
  padding: 22px 18px 18px; margin: 0 0 14px; text-align: center;
}}
.pmi-card h2, .checkin-card p, .share-card p {{
  font-family: var(--display); font-weight: 400; letter-spacing: -.03em; color: var(--navy);
}}
.pmi-card h2 {{ font-size: 28px; margin: 6px 0 10px; }}
.pmi-card .fine, .share-card .fine {{ max-width: 36ch; margin: 8px auto 12px; }}
.pmi-ask-label {{ margin-top: 8px; }}
.pmi-toggle, .checkin-pills, .upgrade-pills {{ justify-content: center; }}
.checkin-card p, .share-card p {{ margin: 0 0 12px; font-size: 28px; }}
.checkin-pills .chip {{ min-height: 48px; }}
.tune-note {{ margin: 4px 0 8px; }}
.text-link {{
  display: inline-block; margin: 8px 0 0; border: 0; background: transparent;
  color: var(--accent); font-weight: 700; cursor: pointer; min-height: 44px;
}}
.upgrade-label {{ margin: 4px 0 0; }}
.topic-pill {{
  display: inline-flex; margin: 8px 0 12px; padding: 6px 12px; border-radius: 999px;
  background: var(--gold-soft); color: var(--gold-ink); font-weight: 700; font-size: 13px;
}}
.message-label {{ display: grid; gap: 8px; text-align: left; font-weight: 700; color: var(--navy); }}
.message-label textarea {{
  width: 100%; min-height: 120px; border: 1px solid var(--line-strong); border-radius: 16px;
  padding: 12px 14px; background: var(--paper); resize: vertical;
}}
.message-fallback {{ margin-top: 12px; }}
.message-fallback a {{ color: var(--accent); font-weight: 700; text-decoration: none; }}
.hero-kicker {{ margin: 0; color: var(--muted); font-size: 15px; }}
.hero-value {{
  margin: 8px 0 6px; font-size: clamp(48px, 14vw, 68px); line-height: .95; color: var(--navy);
}}
.gain-badge {{
  display: inline-flex; margin: 4px 0 12px; padding: 6px 12px; border-radius: 999px;
  background: var(--gold-soft); color: var(--gold-ink); font-weight: 700; font-size: 14px;
}}
.chart-wrap {{ position: relative; margin: 16px 0 8px; }}
#value-chart {{ width: 100%; height: 180px; display: block; touch-action: none; }}
.chart-hint {{ margin: 4px 0 0; color: var(--muted); font-size: 12px; }}
.chart-tip {{
  position: absolute; top: 8px; transform: translateX(-50%);
  background: var(--navy); color: var(--paper); border-radius: 10px;
  padding: 6px 8px; font-size: 12px; pointer-events: none; white-space: nowrap;
}}
.pulse {{
  width: 100%; margin-top: 10px; border: 1px solid var(--gold); background: var(--gold-soft);
  color: var(--navy); border-radius: 16px; padding: 12px 14px; font-weight: 700; cursor: pointer;
}}
.worth-note {{ max-width: 34ch; margin: 8px auto 14px; }}

.block {{ text-align: left; }}
.block h2 {{ font-size: 28px; margin-bottom: 14px; text-align: center; }}
.tile-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }}
.tile, .refi-card {{
  background: var(--paper); border: 1px solid var(--line); border-radius: 18px;
  padding: 14px 12px; text-align: left; cursor: pointer; min-height: 128px;
}}
.tile-label {{ display: block; color: var(--muted); font-size: 13px; font-weight: 600; }}
.tile b, .refi-card b {{ display: block; font-size: 32px; margin: 8px 0 6px; color: var(--gold-ink); }}
.tile-more {{ color: var(--accent); font-size: 13px; font-weight: 700; }}
.refi-row {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 8px; }}
.refi-card {{ min-height: 148px; padding: 12px 10px; }}
.refi-card b {{ font-size: 22px; color: var(--navy); }}
.refi-rate {{ display: block; color: var(--muted); font-size: 13px; margin-bottom: 6px; }}
.refi-card .tile-more {{ display: block; line-height: 1.25; }}
.refi-breakeven {{
  display: block; margin: 0 0 6px; color: var(--gold-ink); font-size: 12px; font-weight: 700;
}}
.market-card {{ text-align: center; }}
.market-card h2 {{ margin-bottom: 10px; }}
.temp-pill {{
  display: inline-flex; margin: 0 0 10px; padding: 6px 12px; border-radius: 999px;
  background: var(--gold-soft); color: var(--gold-ink); font-weight: 700; font-size: 14px;
}}
.market-note {{ max-width: 36ch; margin: 0 auto 12px; }}
.market-card .pulse-stats {{ text-align: left; }}
.market-card .btn {{ margin-top: 8px; }}
.refi-asof {{ margin: 12px 0 0; text-align: center; }}
.pulse-stats {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10px; text-align: left; margin: 12px 0; }}
.pulse-stats b {{ display: block; font-family: var(--display); font-size: 24px; color: var(--navy); }}

.cash-nav {{ display: grid; grid-template-columns: 44px 1fr 44px; gap: 6px; align-items: center; }}
.cash-arrow {{
  width: 44px; height: 44px; border-radius: 12px; border: 1px solid var(--line);
  background: var(--paper-deep); color: var(--navy); font-size: 28px; cursor: pointer;
}}
.cash-amount {{ margin: 0; font-size: 52px; color: var(--gold-ink); }}
.cash-title {{ margin: 4px 0; font-weight: 700; color: var(--navy); }}
.dots {{ display: flex; justify-content: center; gap: 6px; margin: 12px 0; }}
.dot {{
  width: 8px; height: 8px; border-radius: 999px; border: 0; background: var(--line-strong); padding: 0; cursor: pointer;
}}
.dot.on {{ background: var(--navy); width: 16px; }}
.cash-checks {{ list-style: none; padding: 0; margin: 0 0 14px; text-align: left; }}
.cash-checks li {{ display: grid; grid-template-columns: 22px 1fr; gap: 8px; margin: 0 0 10px; color: var(--ink-soft); font-size: 14px; }}
.check {{ color: var(--gold-ink); font-weight: 700; }}
.comps {{ padding-bottom: 16px; }}
.comp-row {{
  display: flex; gap: 12px; overflow-x: auto; scroll-snap-type: x mandatory;
  padding: 2px 2px 8px; -webkit-overflow-scrolling: touch;
}}
.comp-card {{
  flex: 0 0 78%; scroll-snap-align: start; text-decoration: none; color: inherit;
  background: var(--paper); border: 1px solid var(--line); border-radius: 18px; overflow: hidden;
}}
.comp-card img, .comp-fallback {{
  display: block; width: 100%; height: 156px; object-fit: cover; background: var(--paper-deep);
}}
.comp-fallback {{
  display: flex; align-items: center; justify-content: center; color: var(--muted); font-size: 13px;
}}
.comp-body {{ padding: 12px 12px 14px; }}
.comp-body b {{
  display: block; font-family: var(--display); font-size: 28px; color: var(--navy);
  margin: 6px 0 2px; letter-spacing: -.03em;
}}
.comp-addr, .comp-body .fine, .comp-body .tile-more {{ display: block; }}
.comp-body .tile-more {{ margin-top: 6px; }}
.sold-pill {{
  display: inline-flex; border-radius: 999px; padding: 3px 8px;
  background: var(--gold-soft); color: var(--gold-ink); font-size: 11px; font-weight: 700;
}}
.ask-card p {{ margin: 0 0 10px; font-family: var(--display); font-size: 28px; color: var(--navy); }}
.digest-legal {{ text-align: center; }}

.modal {{
  position: fixed; inset: 0; background: rgba(13,16,24,.46);
  display: flex; align-items: flex-end; justify-content: center; z-index: 20; padding: 12px;
}}
.modal[hidden] {{ display: none; }}
.modal-card {{
  width: min(430px, 100%); background: var(--card); border-radius: 24px 24px 18px 18px;
  padding: 22px 18px 20px; position: relative; max-height: calc(100vh - 24px); overflow: auto;
  text-align: center;
}}
.modal-close {{
  position: absolute; right: 12px; top: 10px; border: 0; background: transparent;
  font-size: 28px; color: var(--muted); cursor: pointer;
}}
.ruler {{
  position: relative; height: 92px; margin: 8px 0 12px; overflow: hidden;
  background: var(--paper); border: 1px solid var(--line); border-radius: 16px;
  touch-action: none; cursor: grab;
}}
.ruler-track {{ position: absolute; top: 0; left: 50%; height: 100%; }}
.ruler-tick {{
  position: absolute; top: 18px; width: 1px; background: var(--line-strong); height: 18px;
}}
.ruler-tick.major {{ height: 32px; background: var(--navy); }}
.ruler-tick span {{
  position: absolute; top: 38px; left: 50%; transform: translateX(-50%);
  font-size: 11px; color: var(--muted); white-space: nowrap;
}}
.ruler-needle {{
  position: absolute; left: 50%; top: 8px; width: 2px; height: 48px;
  background: var(--accent); transform: translateX(-50%);
}}
.range-row {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin: 8px 0 12px; }}
.range-row b {{ display: block; font-family: var(--display); font-size: 26px; color: var(--navy); }}
.expert {{
  display: grid; grid-template-columns: 22px 1fr; gap: 10px; text-align: left;
  background: var(--paper); border: 1px solid var(--line); border-radius: 14px; padding: 12px;
  font-size: 14px; color: var(--ink-soft);
}}
.calc-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10px; text-align: left; margin: 12px 0; }}
.calc-grid b {{ display: block; font-family: var(--display); font-size: 24px; color: var(--navy); }}

.start-shell {{ padding-top: 12px; }}
.start-hero, .start-card {{
  background: var(--card); border: 1px solid var(--line); border-radius: 24px;
  padding: 28px 18px 22px; margin: 0 0 14px; text-align: center;
}}
.start-hero h1, .start-card h1 {{
  font-family: var(--sans); font-weight: 700; letter-spacing: -0.04em;
  font-size: clamp(42px, 12vw, 58px); margin: 0 0 22px; color: var(--navy);
}}
.start-choice {{ margin: 0 0 10px; }}
.start-form {{ display: grid; gap: 12px; text-align: left; }}
.start-form label {{ display: grid; gap: 6px; font-weight: 700; color: var(--navy); font-size: 15px; }}
.start-form input {{
  min-height: 56px; border: 1px solid var(--line-strong); border-radius: 16px;
  padding: 12px 14px; background: var(--paper); font-size: 16px; width: 100%;
}}
.upload-drop {{
  border: 1px dashed var(--line-strong); border-radius: 18px; padding: 18px 14px;
  background: var(--paper);
}}
.hw-address-field {{ position: relative; display: block; }}
.hw-suggest {{
  position: absolute; left: 0; right: 0; top: calc(100% + 6px); z-index: 40;
  margin: 0; padding: 6px 0; list-style: none;
  background: var(--paper); color: var(--navy);
  border: 1px solid var(--line); border-radius: 16px;
  box-shadow: 0 12px 32px rgba(45, 58, 80, 0.14);
  max-height: min(280px, 50vh); overflow: auto;
  -webkit-overflow-scrolling: touch;
}}
.hw-suggest li {{
  padding: 12px 14px; min-height: 48px; cursor: pointer;
  font-family: var(--sans); font-size: 15px; font-weight: 600; line-height: 1.35;
}}
.hw-suggest li:hover, .hw-suggest li[aria-selected="true"] {{
  background: var(--accent-soft); color: var(--accent);
}}
.pac-container {{
  z-index: 10000 !important; margin-top: 6px;
  border: 1px solid var(--line) !important; border-radius: 16px !important;
  background: var(--paper) !important;
  box-shadow: 0 12px 32px rgba(45, 58, 80, 0.14) !important;
  font-family: var(--sans) !important;
  max-width: calc(100vw - 24px);
  overflow: hidden;
}}
.pac-container:after {{ display: none !important; }}
.pac-item {{
  padding: 12px 14px !important; min-height: 48px;
  border-top: 1px solid var(--line) !important;
  color: var(--navy) !important; font-size: 15px !important;
  line-height: 1.35 !important; cursor: pointer;
}}
.pac-item:first-child {{ border-top: 0 !important; }}
.pac-item:hover, .pac-item-selected {{ background: var(--accent-soft) !important; }}
.pac-item-query {{ color: var(--navy) !important; font-size: 15px !important; font-weight: 700; }}
.pac-matched {{ color: var(--accent) !important; }}
.pac-icon {{ display: none !important; }}

.admin-form {{
  display: grid; gap: 10px; margin: 12px 0 8px;
}}
.admin-form label {{ display: grid; gap: 4px; font-weight: 600; color: var(--navy); font-size: 14px; }}
.admin-form input[type=text], .admin-form input[type=email], .admin-form input[type=password],
.admin-form input[type=file], .admin-form input:not([type]), .admin-form select,
.admin-card select {{
  min-height: 44px; border: 1px solid var(--line-strong); border-radius: 12px;
  padding: 10px 12px; background: var(--card); width: 100%; max-width: 100%;
}}
.admin-form input[type=file] {{ overflow: hidden; }}
.check-row {{
  display: flex !important; align-items: center; gap: 8px;
  font-weight: 600; color: var(--navy); font-size: 14px;
}}
.check-row input {{ width: 18px; height: 18px; min-height: 18px; }}
.admin-card form {{ display: grid; gap: 8px; }}
.admin-cards {{ grid-template-columns: 1fr; }}
.admin-card .who {{ font-size: 28px; }}
.admin-usage .quad {{ margin-top: 12px; }}
@media (min-width: 860px) {{
  .admin-cards {{ grid-template-columns: 1fr 1fr; }}
  .admin-form {{ grid-template-columns: 1fr 1fr; }}
  .admin-form button, .admin-form .fine, .admin-form .check-row {{ grid-column: 1 / -1; }}
}}

@media (max-width: 860px) {{
  .cards, .quad, .flow {{ grid-template-columns: 1fr; }}
  .flow .arrow {{ display: none; }}
  .rewards, .pair {{ grid-template-columns: 1fr; }}
}}
@media (max-width: 420px) {{
  .refi-card {{ min-height: 168px; padding: 10px 8px; }}
  .refi-card b {{ font-size: 18px; }}
  .refi-breakeven {{ font-size: 11px; line-height: 1.25; }}
  .tile b {{ font-size: 28px; }}
}}
@media (min-width: 720px) {{
  .modal {{ align-items: center; }}
  .modal-card {{ border-radius: 24px; }}
}}
@media (prefers-reduced-motion: reduce) {{
  .frame {{ transition: none; }}
}}
"""
