"""HomeWorth CSS, generated from the brand tokens so colors stay in one place."""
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
  background:
    radial-gradient(1100px 420px at -10% -20%, rgba(196,92,38,.10), transparent 55%),
    radial-gradient(900px 380px at 110% -10%, rgba(36,92,73,.08), transparent 50%),
    var(--paper);
  color: var(--ink);
  font-family: var(--sans);
  font-size: 16px;
  line-height: 1.5;
}}
a {{ color: inherit; }}
button, input {{ font: inherit; color: inherit; }}
:focus-visible {{ outline: 2px solid var(--accent); outline-offset: 3px; }}

.top {{
  display: flex; align-items: center; justify-content: space-between; gap: 16px;
  padding: 16px 22px; background: var(--ink); color: var(--cream);
}}
.brand {{ display: flex; align-items: center; gap: 12px; text-decoration: none; }}
.brand b {{
  font-family: var(--display); font-weight: 560; font-size: 26px; letter-spacing: -0.03em; line-height: 1;
}}
.brand small {{ display: block; color: #d9cfc2; font-size: 12px; letter-spacing: .01em; margin-top: 2px; }}
.top nav {{ display: flex; gap: 14px; align-items: center; font-size: 13px; }}
.top nav a {{ color: #f3eadf; text-decoration: none; border-bottom: 1px solid transparent; }}
.top nav a:hover {{ border-bottom-color: #e7b79a; }}
.pill {{
  display: inline-flex; align-items: center; gap: 6px;
  border-radius: 999px; padding: 3px 9px; font-size: 11px; letter-spacing: .12em;
  text-transform: uppercase; font-weight: 600; background: var(--accent-soft); color: var(--accent-dark);
}}
.pill.sage {{ background: var(--sage-soft); color: var(--sage); }}
.pill.ink {{ background: #efe8dc; color: var(--ink-soft); }}
.pill.on-dark {{ background: transparent; color: #f0d2c2; border: 1px solid #8a624c; }}

.wrap {{ width: min(1080px, calc(100% - 32px)); margin: 0 auto; padding: 28px 0 72px; }}
.wrap.narrow {{ width: min(980px, calc(100% - 32px)); }}
.lede {{ max-width: 64ch; }}
h1 {{
  font-family: var(--display); font-weight: 560; font-size: clamp(36px, 5vw, 56px);
  letter-spacing: -0.035em; line-height: 1.02; margin: 8px 0 10px;
}}
h2 {{
  font-family: var(--display); font-weight: 560; font-size: 30px; letter-spacing: -0.03em;
  margin: 0; line-height: 1.1;
}}
h3 {{ margin: 0; font-size: 16px; font-weight: 600; }}
.eyebrow {{
  margin: 0; font-size: 11px; letter-spacing: .16em; text-transform: uppercase;
  color: var(--muted); font-weight: 600;
}}
.muted {{ color: var(--muted); }}
.fine {{ color: var(--muted); font-size: 13px; line-height: 1.45; }}

.cards {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin: 22px 0; }}
.card, .module, .panel {{
  background: var(--card); border: 1px solid var(--line); border-radius: 20px;
  box-shadow: 0 1px 0 rgba(28,25,21,.03), 0 16px 40px rgba(28,25,21,.04);
}}
.card {{ padding: 16px 16px 18px; display: flex; flex-direction: column; }}
.card .actions {{ margin-top: auto; padding-top: 8px; }}
.card .who {{ font-weight: 600; font-size: 18px; margin: 8px 0 2px; }}
.num {{
  font-family: var(--display); font-weight: 560; font-size: clamp(34px, 4vw, 46px);
  letter-spacing: -0.04em; line-height: .95; margin: 8px 0 4px; font-variant-numeric: lining-nums;
  overflow-wrap: anywhere;
}}
.num.mid {{ font-size: clamp(28px, 3vw, 36px); }}
.stat .eyebrow {{ margin-bottom: 4px; }}

.bar {{ display: flex; height: 14px; border-radius: 999px; overflow: hidden; background: var(--paper-deep); }}
.bar span {{ display: block; height: 100%; }}
.bar .eq {{ background: var(--sage); }}
.bar .bal {{ background: #c8b8a4; }}
.legend {{ display: flex; gap: 16px; flex-wrap: wrap; margin-top: 8px; font-size: 13px; color: var(--ink-soft); }}
.swatch {{ width: 9px; height: 9px; border-radius: 99px; display: inline-block; margin-right: 6px; font-style: normal; }}
.nowrap {{ white-space: nowrap; }}
.swatch.eq {{ background: var(--sage); }}
.swatch.bal {{ background: #c8b8a4; }}

.module {{ padding: 20px 20px 18px; margin: 14px 0; }}
.mod-head {{ display: flex; gap: 14px; align-items: flex-start; margin-bottom: 16px; }}
.idx {{
  font-family: var(--display); font-size: 22px; color: var(--accent); width: 36px; flex: none;
}}
.split {{ display: grid; grid-template-columns: 1.15fr .85fr; gap: 18px; }}
.kv {{ display: grid; gap: 8px; }}
.kv div, .rows div {{
  display: flex; justify-content: space-between; gap: 12px; padding: 8px 0;
  border-bottom: 1px solid var(--line); font-size: 15px;
}}
.kv span, .rows span {{ color: var(--muted); }}
.kv b, .rows b {{ font-weight: 600; text-align: right; }}

.slider {{ margin-top: 8px; }}
.slider label {{ display: flex; justify-content: space-between; gap: 12px; font-size: 14px; font-weight: 600; }}
.slider output {{ font-family: var(--display); font-size: 28px; font-weight: 560; }}
input[type=range] {{ width: 100%; margin: 8px 0 0; accent-color: var(--accent); }}
.choices {{ display: flex; gap: 8px; margin: 8px 0 12px; }}
.choice {{
  flex: 1; border: 1px solid var(--line); border-radius: 12px; padding: 8px 6px; text-align: center;
  background: var(--cream); font-size: 13px; font-weight: 600; cursor: pointer;
}}
.choice input {{ margin-right: 4px; accent-color: var(--accent-dark); }}
.tiers {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin: 8px 0 14px; }}
.tier {{
  border: 1px solid var(--line); border-radius: 14px; padding: 10px; background: var(--cream); text-align: left;
}}
.tier.on {{ border-color: var(--accent); background: var(--accent-soft); }}
.tier b {{ display: block; font-family: var(--display); font-size: 22px; font-weight: 560; letter-spacing: -0.03em; }}
.note {{
  margin: 12px 0 0; padding: 12px 14px; background: var(--paper); border-radius: 14px; font-size: 14px;
}}
.chiprow {{ display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 10px; }}

.actions {{ display: flex; flex-direction: column; gap: 8px; }}
.btn {{
  display: inline-flex; justify-content: center; align-items: center; text-align: center;
  text-decoration: none; border: 0; cursor: pointer; border-radius: 999px;
  padding: 12px 16px; background: var(--accent-dark); color: var(--cream); font-weight: 600;
  min-height: 44px;
}}
.btn:hover {{ background: #732f10; }}
.btn.secondary {{ background: transparent; color: var(--ink); border: 1px solid var(--line); }}
.btn.secondary:hover {{ background: var(--paper); }}
.btn.light {{ background: var(--cream); color: var(--ink); }}
.status {{
  margin: 8px 0 0; padding: 12px 14px; border-radius: 14px; background: var(--sage-soft); color: var(--sage);
  font-size: 14px;
}}

.advisor {{
  display: grid; grid-template-columns: 1.2fr .8fr; gap: 18px; align-items: center;
  padding: 20px; margin-top: 16px;
}}
.advisor h2 {{ font-size: 34px; }}
.ehl {{ display: flex; align-items: center; gap: 8px; font-size: 13px; color: var(--ink-soft); margin: 8px 0 0; }}

footer.legal {{
  margin-top: 22px; padding-top: 8px; color: var(--muted); font-size: 12px; line-height: 1.55;
}}
footer.legal p {{ margin: 0 0 6px; }}

.panel {{ padding: 16px 18px 8px; margin: 18px 0; }}
.panel h2 {{ font-size: 28px; margin-bottom: 6px; }}
table.grid {{ width: 100%; border-collapse: collapse; font-size: 14px; }}
table.grid th {{ text-align: left; font-size: 11px; letter-spacing: .12em; text-transform: uppercase; color: var(--muted); font-weight: 600; }}
table.grid th, table.grid td {{ padding: 10px 8px 10px 0; border-bottom: 1px solid var(--line); vertical-align: top; }}
table.grid td.numcell {{ font-variant-numeric: tabular-nums; white-space: nowrap; }}

.stage {{ display: flex; justify-content: center; padding: 8px 0 40px; }}
.frame {{ width: 680px; max-width: 100%; transition: width .2s ease; }}
.frame.phone {{ width: 390px; }}
.preview-bar {{
  display: flex; justify-content: space-between; gap: 12px; align-items: center; flex-wrap: wrap;
  margin: 18px 0;
}}
.seg {{ display: inline-flex; padding: 4px; background: var(--card); border: 1px solid var(--line); border-radius: 999px; }}
.seg button {{
  border: 0; background: transparent; border-radius: 999px; padding: 8px 14px; cursor: pointer; font-weight: 600;
}}
.seg button.on {{ background: var(--ink); color: var(--cream); }}

.mail {{
  background: #fff; color: #1c1915; border-radius: 18px; overflow: hidden;
  box-shadow: 0 18px 50px rgba(28,25,21,.12); font-family: Georgia, "Iowan Old Style", serif;
}}
.mail table {{ width: 100%; border-collapse: collapse; }}
.mail a.cta {{
  display: inline-block; background: #8C3E16; color: #FBF6EE; text-decoration: none;
  font-family: "Outfit", "Avenir Next", sans-serif; font-weight: 600; font-size: 16px;
  padding: 14px 22px; border-radius: 999px;
}}

@media (max-width: 860px) {{
  .cards, .split, .advisor, .tiers {{ grid-template-columns: 1fr; }}
  .top {{ align-items: flex-start; }}
}}
@media (prefers-reduced-motion: reduce) {{
  .frame {{ transition: none; }}
}}
"""
