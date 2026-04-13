#!/usr/bin/env python3
"""Build a tri-fold brochure HTML reference for Beyblade X bits."""

import base64
import json
import os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

TYPE_COLORS = {
    "Attack":  {"bg": "#dc2626"},
    "Defense": {"bg": "#2563eb"},
    "Stamina": {"bg": "#16a34a"},
    "Balance": {"bg": "#ca8a04"},
}

LINE_COLORS = {"XGS": "#a855f7", "Basic": "#6b7280", "Unique": "#06b6d4", "Custom": "#f97316"}


def load_image_base64(path):
    if not path or not os.path.exists(os.path.join(SCRIPT_DIR, path)):
        return None
    with open(os.path.join(SCRIPT_DIR, path), "rb") as f:
        data = f.read()
    ext = path.lower()
    if ext.endswith((".jpg", ".jpeg")):
        mime = "image/jpeg"
    elif ext.endswith(".webp"):
        mime = "image/webp"
    else:
        mime = "image/png"
    return f"data:{mime};base64,{base64.b64encode(data).decode()}"


def make_placeholder_svg(abbr, type_name):
    color = TYPE_COLORS[type_name]["bg"]
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="80" height="80" viewBox="0 0 80 80">
  <rect width="80" height="80" rx="10" fill="{color}" opacity="0.15"/>
  <text x="40" y="46" text-anchor="middle" font-family="system-ui,sans-serif" font-size="26" font-weight="bold" fill="{color}">{abbr}</text>
</svg>'''
    return f"data:image/svg+xml;base64,{base64.b64encode(svg.encode()).decode()}"


# Cache images so we only base64-encode each once
_img_cache = {}

def get_image_uri(bit):
    path = bit.get("image")
    if path not in _img_cache:
        _img_cache[path] = load_image_base64(path) or make_placeholder_svg(bit["abbr"], bit["type"])
    return _img_cache[path]


def bit_card(bit):
    img_uri = get_image_uri(bit)
    line_color = LINE_COLORS.get(bit["line"], "#6b7280")
    gear = '<span class="g16">16G</span>' if bit["gears"] == 16 else ""
    return f'''<div class="bit" data-type="{bit['type'].lower()}">
  <img src="{img_uri}" alt="{bit['name']}">
  <div class="bi">
    <span class="ab">{bit['abbr']}{gear}</span>
    <span class="nm">{bit['name']}</span>
    <span class="ds">{bit['desc']}</span>
    <span class="ln" style="color:{line_color};border-color:{line_color}">{bit['line']}</span>
  </div>
</div>'''


def bit_card_square(bit):
    """Compact square card for print grid layout."""
    img_uri = get_image_uri(bit)
    gear = '<span class="g16">16G</span>' if bit["gears"] == 16 else ""
    return f'''<div class="sq" data-type="{bit['type'].lower()}">
  <div class="sq-hdr"><span class="nm">{bit['name']}</span><span class="ab">{bit['abbr']}</span></div>
  <div class="sq-img-wrap">{gear}<img src="{img_uri}" alt="{bit['name']}"></div>
  <span class="ds">{bit['desc']}</span>
</div>'''


def type_header(type_name, count):
    c = TYPE_COLORS[type_name]
    return f'<div class="type-hdr" style="background:{c["bg"]}">{type_name} <span class="cnt">{count}</span></div>'


def type_panel(type_name, bits):
    c = TYPE_COLORS[type_name]
    cards = "\n".join(bit_card(b) for b in bits)
    return f'''<div class="panel type-panel" data-type="{type_name.lower()}">
  <div class="panel-hdr" style="background:{c['bg']}">{type_name} <span class="cnt">{len(bits)}</span></div>
  <div class="panel-body">{cards}</div>
</div>'''


def build_html(bits):
    groups = {}
    for b in bits:
        groups.setdefault(b["type"], []).append(b)

    attack_panel = type_panel("Attack", groups.get("Attack", []))
    defense_panel = type_panel("Defense", groups.get("Defense", []))
    stamina_panel = type_panel("Stamina", groups.get("Stamina", []))
    balance_panel = type_panel("Balance", groups.get("Balance", []))

    # Flat grid for print layout — one row per type
    all_bits_print = ""
    for t in ["Attack", "Defense", "Stamina", "Balance"]:
        for b in groups.get(t, []):
            all_bits_print += bit_card_square(b) + "\n"
        # Attack has 6 bits — put the key in slot 7
        if t == "Attack":
            all_bits_print += '''<div class="sq-key">
  <div class="key-hdr">TIPS</div>
  <div class="key-body">
    <div class="tip-line"><span style="color:#dc2626">Atk</span> &gt; <span style="color:#16a34a">Sta</span> &gt; <span style="color:#2563eb">Def</span> &gt; <span style="color:#dc2626">Atk</span></div>
    <div class="tip-line"><b>Flat</b> = fast</div>
    <div class="tip-line"><b>Ball</b> = spin</div>
    <div class="tip-line"><b>Needle</b> = hold</div>
    <div class="tip-line"><b>Point</b> = all</div>
  </div>
</div>\n'''

    # Character banner spanning the 3 remaining cells of row 5
    banner_uri = load_image_base64("images/chars-banner.jpg") or ""
    all_bits_print += f'''<div class="sq-banner">
  <img src="{banner_uri}" alt="Multi, X &amp; Robin">
</div>\n'''

    total = sum(len(v) for v in groups.values())

    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Beyblade X — Bit Reference (Tri-Fold)</title>
<style>
/* ═══ RESET ═══ */
*, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}

/* ═══ SCREEN ═══ */
body {{
  font-family: "Segoe UI", system-ui, -apple-system, sans-serif;
  background: #0f0f14;
  color: #e8e8f0;
  line-height: 1.25;
}}

.page {{
  display: flex;
  max-width: 1100px;
  margin: 20px auto;
  gap: 0;
  background: #16161e;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 4px 24px rgba(0,0,0,0.5);
}}
.page + .page {{ margin-top: 24px; }}
.page-label {{
  text-align: center;
  color: #555;
  font-size: 12px;
  margin: 8px 0 -12px;
  text-transform: uppercase;
  letter-spacing: 2px;
}}

/* ═══ PANELS ═══ */
.panel {{
  flex: 1;
  min-width: 0;
  padding: 14px 12px;
  border-right: 1px dashed #2a2a3a;
}}
.panel:last-child {{ border-right: none; }}

/* Title panel */
.title-panel {{
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  gap: 16px;
  background: linear-gradient(180deg, #1a1a28, #12121a);
}}
.title-panel h1 {{
  font-size: 22px;
  font-weight: 900;
  letter-spacing: -0.5px;
  background: linear-gradient(135deg, #ef4444, #eab308, #22c55e, #3b82f6);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  line-height: 1.2;
}}
.title-panel .sub {{ color: #888; font-size: 11px; }}
.legend-box {{
  text-align: left;
  width: 100%;
  padding: 10px;
  background: rgba(255,255,255,0.03);
  border-radius: 8px;
}}
.legend-box h3 {{
  font-size: 11px;
  color: #888;
  margin-bottom: 6px;
  text-transform: uppercase;
  letter-spacing: 1px;
}}
.legend-row {{
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 4px;
  font-size: 11px;
  color: #ccc;
}}
.legend-row .ld {{
  width: 10px; height: 10px;
  border-radius: 50%;
  flex-shrink: 0;
}}

/* Tips panel */
.tips-panel {{
  display: flex;
  flex-direction: column;
  gap: 12px;
  background: linear-gradient(180deg, #1a1a28, #12121a);
}}
.tips-panel h2 {{
  font-size: 14px;
  font-weight: 800;
  color: #ccc;
  text-align: center;
  padding-top: 4px;
}}
.tip-block {{
  padding: 8px;
  background: rgba(255,255,255,0.03);
  border-radius: 6px;
}}
.tip-block h3 {{
  font-size: 10px;
  text-transform: uppercase;
  letter-spacing: 1px;
  color: #888;
  margin-bottom: 4px;
}}
.tip-block p {{
  font-size: 11px;
  color: #bbb;
  line-height: 1.4;
}}
.matchup {{
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 11px;
  color: #bbb;
  margin-bottom: 3px;
}}
.matchup .arrow {{ color: #666; }}

/* Type panels */
.panel-hdr {{
  color: #fff;
  font-size: 13px;
  font-weight: 700;
  padding: 4px 10px;
  border-radius: 6px;
  margin-bottom: 6px;
  display: flex;
  align-items: center;
  gap: 6px;
}}
.type-hdr {{
  color: #fff;
  font-size: 13px;
  font-weight: 700;
  padding: 4px 10px;
  border-radius: 6px;
  margin-bottom: 4px;
  display: flex;
  align-items: center;
  gap: 6px;
  break-after: avoid;
}}
.cnt {{
  font-size: 10px;
  background: rgba(255,255,255,0.2);
  padding: 0 5px;
  border-radius: 8px;
}}
.panel-body {{
  display: flex;
  flex-direction: column;
  gap: 3px;
}}

/* ═══ BIT CARDS ═══ */
.bit {{
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 4px;
  border-radius: 6px;
  background: rgba(255,255,255,0.04);
  border: 1px solid rgba(255,255,255,0.06);
  margin-bottom: 3px;
  break-inside: avoid;
}}
.bit img {{
  width: 40px;
  height: 40px;
  object-fit: contain;
  border-radius: 5px;
  background: rgba(255,255,255,0.05);
  flex-shrink: 0;
}}
.bi {{
  display: flex;
  flex-direction: column;
  min-width: 0;
}}
.ab {{
  font-size: 16px;
  font-weight: 800;
  line-height: 1;
  display: flex;
  align-items: center;
  gap: 3px;
}}
.nm {{
  font-size: 10px;
  font-weight: 600;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}}
.ds {{
  font-size: 9px;
  color: #999;
  line-height: 1.2;
}}
.g16 {{
  font-size: 7px;
  font-weight: 700;
  background: linear-gradient(135deg, #f59e0b, #d97706);
  color: #000;
  padding: 0 4px;
  border-radius: 3px;
  line-height: 1.4;
}}
.ln {{
  display: inline-block;
  font-size: 7px;
  font-weight: 600;
  border: 1px solid;
  padding: 0 3px;
  border-radius: 2px;
  width: fit-content;
  margin-top: 1px;
  opacity: 0.7;
}}

/* Print layout — hidden on screen */
.print-layout {{ display: none; }}

/* ═══════════════════ PRINT ═══════════════════ */
@media print {{
  @page {{
    size: letter landscape;
    margin: 0.4in 0.5in;
  }}
  body {{
    background: #fff !important;
    color: #1a1a1a !important;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }}

  /* Hide screen layout */
  .page-label, .page {{ display: none !important; }}

  /* Show print layout */
  .print-layout {{
    display: block !important;
  }}
  .print-header {{
    text-align: center;
    margin-bottom: 6px;
  }}
  .print-header h1 {{
    font-size: 22px;
    font-weight: 900;
    background: linear-gradient(135deg, #ef4444, #eab308, #22c55e, #3b82f6);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin-bottom: 1px;
  }}
  .print-legend {{
    font-size: 9px;
    color: #444;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 3px;
    font-weight: 600;
  }}
  .pl-swatch {{
    display: inline-block;
    width: 8px;
    height: 8px;
    border-radius: 2px;
    margin-left: 4px;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }}

  /* Key cell — single cell, styled to match bit cards */
  .sq-key {{
    display: flex;
    flex-direction: column;
    align-items: stretch;
    border-radius: 6px;
    border: 1.5px solid #888;
    background: #fff !important;
    overflow: hidden;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }}
  .key-hdr {{
    background: linear-gradient(135deg, #333, #111);
    color: #fff;
    font-size: 11px;
    font-weight: 900;
    text-align: center;
    padding: 3px 0;
    letter-spacing: 2px;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }}
  .key-body {{
    display: flex;
    flex-direction: column;
    justify-content: center;
    flex: 1;
    gap: 2px;
    padding: 4px 6px;
  }}
  .tip-line {{
    font-size: 11px;
    font-weight: 700;
    color: #222;
    line-height: 1.3;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }}

  /* Character banner — spans 3 cells, height locked to row */
  .sq-banner {{
    grid-column: span 3;
    border-radius: 6px;
    overflow: hidden;
    border: 1.5px solid #ddd;
    max-height: 100%;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }}
  .sq-banner img {{
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: center 20%;
    display: block;
  }}

  /* Square grid — fill the page with safe margins */
  .print-layout {{
    display: flex !important;
    flex-direction: column;
    height: 100vh;
    padding: 0.35in 0.4in;
    box-sizing: border-box;
  }}
  .print-grid {{
    display: grid;
    grid-template-columns: repeat(7, 1fr);
    grid-template-rows: repeat(5, 1fr);
    gap: 5px;
    flex: 1;
    min-height: 0;
  }}

  .sq {{
    display: flex;
    flex-direction: column;
    aspect-ratio: 1;
    border-radius: 6px;
    border: 1.5px solid #ccc;
    text-align: center;
    overflow: hidden;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }}
  .sq-hdr {{
    width: 100%;
    padding: 5px 4px;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 4px;
    flex-shrink: 0;
    -webkit-print-color-adjust: exact !important;
    print-color-adjust: exact !important;
  }}
  .sq .nm {{
    font-size: 13px;
    font-weight: 700;
    color: #fff;
    line-height: 1;
    text-shadow: 0 0 3px rgba(0,0,0,0.6), 0 1px 1px rgba(0,0,0,0.4);
  }}
  .sq .ab {{
    font-size: 14px;
    font-weight: 900;
    line-height: 1;
    color: #fff;
    text-shadow: 0 0 3px rgba(0,0,0,0.6), 0 1px 1px rgba(0,0,0,0.4);
  }}
  .sq-img-wrap {{
    position: relative;
    flex: 1;
    min-height: 0;
    width: calc(100% - 12px);
    margin: 3px auto 0;
  }}
  .sq-img-wrap img {{
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: center top;
    border-radius: 3px;
  }}
  .sq-img-wrap .g16 {{
    position: absolute;
    top: 2px;
    right: 2px;
    font-size: 8px;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }}
  .sq .ds {{
    font-size: 10px;
    color: #555;
    line-height: 1.2;
    padding: 2px 5px 4px;
    flex-shrink: 0;
  }}
  .sq .g16 {{
    font-size: 8px;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }}

  /* Type color-coding */
  .sq[data-type="attack"] {{ background: #fef2f2 !important; border-color: #f87171; }}
  .sq[data-type="attack"] .sq-hdr {{ background: linear-gradient(135deg, #ef4444, #dc2626); }}
  .sq[data-type="defense"] {{ background: #eff6ff !important; border-color: #60a5fa; }}
  .sq[data-type="defense"] .sq-hdr {{ background: linear-gradient(135deg, #60a5fa, #2563eb); }}
  .sq[data-type="stamina"] {{ background: #f0fdf4 !important; border-color: #4ade80; }}
  .sq[data-type="stamina"] .sq-hdr {{ background: linear-gradient(135deg, #4ade80, #16a34a); }}
  .sq[data-type="balance"] {{ background: #fefce8 !important; border-color: #facc15; }}
  .sq[data-type="balance"] .sq-hdr {{ background: linear-gradient(135deg, #facc15, #ca8a04); }}
}}
</style>
</head>
<body>

<p class="page-label">Front Side</p>
<div class="page">
  <div class="panel title-panel">
    <h1>BEYBLADE X<br>BIT REFERENCE</h1>
    <p class="sub">{total} bits &bull; Fold me into thirds!</p>
    <div class="legend-box">
      <h3>Type</h3>
      <div class="legend-row"><span class="ld" style="background:#dc2626"></span> Attack &mdash; fast, aggressive</div>
      <div class="legend-row"><span class="ld" style="background:#2563eb"></span> Defense &mdash; holds center</div>
      <div class="legend-row"><span class="ld" style="background:#16a34a"></span> Stamina &mdash; spins longest</div>
      <div class="legend-row"><span class="ld" style="background:#ca8a04"></span> Balance &mdash; mix of everything</div>
    </div>
    <div class="legend-box">
      <h3>System Line</h3>
      <div class="legend-row"><span class="ld" style="background:#a855f7"></span> XGS &mdash; starter bits</div>
      <div class="legend-row"><span class="ld" style="background:#6b7280"></span> Basic &mdash; standard</div>
      <div class="legend-row"><span class="ld" style="background:#06b6d4"></span> Unique &mdash; special</div>
    </div>
    <div class="legend-box">
      <h3>Gears</h3>
      <div class="legend-row">12 teeth = standard</div>
      <div class="legend-row"><span class="g16">16G</span> = 16-gear for X-Dash</div>
    </div>
  </div>

  {attack_panel}
  {defense_panel}
</div>

<p class="page-label">Back Side</p>
<div class="page">
  {stamina_panel}
  {balance_panel}

  <div class="panel tips-panel">
    <h2>Quick Tips</h2>
    <div class="tip-block">
      <h3>What beats what?</h3>
      <div class="matchup"><span style="color:#dc2626">Attack</span> <span class="arrow">&gt;</span> <span style="color:#16a34a">Stamina</span></div>
      <div class="matchup"><span style="color:#16a34a">Stamina</span> <span class="arrow">&gt;</span> <span style="color:#2563eb">Defense</span></div>
      <div class="matchup"><span style="color:#2563eb">Defense</span> <span class="arrow">&gt;</span> <span style="color:#dc2626">Attack</span></div>
      <div class="matchup"><span style="color:#ca8a04">Balance</span> <span class="arrow">=</span> can beat any!</div>
    </div>
    <div class="tip-block">
      <h3>X-Dash</h3>
      <p>Only <span class="g16">16G</span> bits can do the X-Dash! The bit hits the rail and launches forward for a huge attack.</p>
    </div>
    <div class="tip-block">
      <h3>Flat vs Ball vs Needle</h3>
      <p><b>Flat</b> = goes crazy fast<br>
         <b>Ball</b> = spins forever<br>
         <b>Needle</b> = stays in one spot<br>
         <b>Point</b> = a little of everything</p>
    </div>
    <div class="tip-block">
      <h3>Height matters</h3>
      <p><b>High</b> bits (HN, HT) are easier to knock over.<br>
         <b>Low</b> bits (LF, LR) are harder to hit but scrape the stadium.</p>
    </div>
    <div class="tip-block">
      <h3>Top picks</h3>
      <p><b>Best attack:</b> GF (Gear Flat)<br>
         <b>Best stamina:</b> B (Ball) or G (Glide)<br>
         <b>Best defense:</b> N (Needle)<br>
         <b>Best all-around:</b> P (Point)</p>
    </div>
  </div>
</div>

<!-- Print-only: square grid layout -->
<div class="print-layout">
  <div class="print-header">
    <h1>BEYBLADE X &mdash; BIT REFERENCE</h1>
    <div class="print-legend">
      <span class="pl-swatch" style="background:linear-gradient(135deg,#ef4444,#dc2626)"></span>Attack
      <span class="pl-swatch" style="background:linear-gradient(135deg,#60a5fa,#2563eb)"></span>Defense
      <span class="pl-swatch" style="background:linear-gradient(135deg,#4ade80,#16a34a)"></span>Stamina
      <span class="pl-swatch" style="background:linear-gradient(135deg,#facc15,#ca8a04)"></span>Balance
      &nbsp;&nbsp;<span class="g16">16G</span> = X-Dash
    </div>
  </div>
  <div class="print-grid">
    {all_bits_print}
  </div>
</div>

</body>
</html>'''


def main():
    with open(os.path.join(SCRIPT_DIR, "bits.json")) as f:
        bits = json.load(f)
    html = build_html(bits)
    out_path = os.path.join(SCRIPT_DIR, "beyblade-x-bit-reference.html")
    with open(out_path, "w") as f:
        f.write(html)
    print(f"Built {out_path} ({os.path.getsize(out_path) // 1024} KB)")


if __name__ == "__main__":
    main()
