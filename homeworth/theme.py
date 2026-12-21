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
button, input {{ font: inherit; color: inherit; }}
:focus-visible {{ outline: 2px solid var(--accent); outline-offset: 3px; }}
h1, h2, .brand b, .yours, .num, .reward, .verdict, .flow b, .card .who {{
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
.slider label {{ display: flex; justify-content: space-between; font-weight: 700; color: var(--navy); }}
.slider output {{ font-variant-numeric: tabular-nums; }}

.btn {{
  display: inline-flex; justify-content: center; align-items: center; text-align: center;
  text-decoration: none; border: 0; cursor: pointer; border-radius: 999px;
  padding: 12px 16px; background: var(--accent); color: var(--cream); font-weight: 700;
  min-height: 44px;
}}
.btn:hover {{ background: var(--accent-dark); color: var(--cream); }}
.btn.secondary {{ background: var(--card); color: var(--navy); border: 1px solid var(--line-strong); }}
.btn.secondary:hover {{ background: var(--paper-deep); }}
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

@media (max-width: 860px) {{
  .cards, .quad, .flow {{ grid-template-columns: 1fr; }}
  .flow .arrow {{ display: none; }}
  .rewards, .pair {{ grid-template-columns: 1fr; }}
}}
@media (prefers-reduced-motion: reduce) {{
  .frame {{ transition: none; }}
}}
"""
