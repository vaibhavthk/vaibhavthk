#!/usr/bin/env python3
"""
TEAM DEXTER — profile README asset generator.

Generates every SVG in assets/ from one place, so the whole README can be
re-themed or restyled by editing this file and running:

    python3 scripts/generate_assets.py

Design system: "Miami Slice" (Dexter, reinterpreted for an offensive-security
profile). Night-ink base, blood red for evidence and podium finishes, Miami
teal for live/terminal accents, bone white for reading. Serif display type
(Georgia stack) against ui-monospace case-file labels. Every asset is
self-contained, animated via SMIL/CSS inside the SVG, and respects
prefers-reduced-motion.
"""

from pathlib import Path
from html import escape

OUT = Path(__file__).resolve().parent.parent / "assets"

# ---------------------------------------------------------------- tokens
INK    = "#07090D"   # page black (Miami night)
INK2   = "#0B1016"   # raised panel
INK3   = "#101722"   # panel edge / grid line source
BLOOD  = "#C41E3A"   # primary accent — blood
BLOODD = "#571020"   # deep blood
BLOODB = "#FF3B4E"   # bright blood — flashes
TEAL   = "#1AA9A9"   # Miami teal — live data
TEALD  = "#0C5355"   # deep teal
BONE   = "#EAE4D6"   # primary text
MUTED  = "#9AA4AE"   # secondary text
FAINT  = "#76828F"   # tertiary text
LINE   = "#EAE4D622"  # hairlines
LINE2  = "#EAE4D614"

SERIF = "Georgia, 'Iowan Old Style', 'Palatino Linotype', 'Times New Roman', serif"
MONO  = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
SANS  = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"

W = 1200  # canonical canvas width for every full-bleed asset


def esc(s: str) -> str:
    return escape(s, quote=True)


def fonts_css(p: str) -> str:
    return (
        f".{p}-serif {{ font-family: {SERIF}; }}\n"
        f".{p}-mono  {{ font-family: {MONO}; }}\n"
        f".{p}-sans  {{ font-family: {SANS}; }}\n"
    )


def motion_css(p: str, extra: str = "") -> str:
    """Shared animation grammar: entrance rise, line draw, reduced-motion kill."""
    return f"""
    .{p}-in   {{ animation: {p}-in 1.1s cubic-bezier(.16,1,.3,1) both; }}
    .{p}-d1   {{ animation-delay: .18s; }}
    .{p}-d2   {{ animation-delay: .38s; }}
    .{p}-d3   {{ animation-delay: .58s; }}
    .{p}-d4   {{ animation-delay: .78s; }}
    .{p}-draw {{ stroke-dasharray: 1300; stroke-dashoffset: 1300;
                 animation: {p}-draw 1.9s cubic-bezier(.65,0,.35,1) .45s forwards; }}
    @keyframes {p}-in   {{ from {{ opacity: 0; transform: translateY(14px); }} to {{ opacity: 1; transform: none; }} }}
    @keyframes {p}-draw {{ to {{ stroke-dashoffset: 0; }} }}
    @media (prefers-reduced-motion: reduce) {{
      .{p}-in, .{p}-d1, .{p}-d2, .{p}-d3, .{p}-d4 {{ animation: none; }}
      .{p}-draw {{ animation: none; stroke-dashoffset: 0; }}
      {extra}
    }}
    """


def svg_doc(w: int, h: int, aria: str, body: str, style: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
        f'width="{w}" height="{h}" role="img" aria-label="{esc(aria)}">\n'
        f"<style>{style}</style>\n{body}\n</svg>\n"
    )


def sheen(id_: str, p: str, w: float, dur: str = "7s", begin: str = "1.6s",
          c1: str = BONE, c2: str = "#FFFFFF") -> str:
    """Lightning sweep across display text (Dexter title-card glint)."""
    return f"""
    <linearGradient id="{id_}" gradientUnits="userSpaceOnUse" x1="-{int(w)}" y1="0" x2="0" y2="0">
      <stop offset="0" stop-color="{c1}"/><stop offset=".5" stop-color="{c2}"/><stop offset="1" stop-color="{c1}"/>
      <animateTransform attributeName="gradientTransform" type="translate"
        values="0 0; {int(w*1.6)} 0; {int(w*1.6)} 0" keyTimes="0;.42;1"
        dur="{dur}" begin="{begin}" repeatCount="indefinite"/>
    </linearGradient>"""


def chip(p: str, text: str, x: float, y: float, fs: float = 12,
         color: str = MUTED, border: str = LINE, bg: str = None,
         cls: str = "") -> tuple:
    """Rounded label chip drawn at x,y. Returns (svg, width)."""
    pad = fs * 0.9
    wch = fs * 0.60
    w = len(text) * wch + pad * 2
    fill = f' fill="{bg}"' if bg else ' fill="none"'
    svg = (f'<g class="{cls}">'
           f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{fs*1.9:.1f}" rx="{fs*0.95:.1f}"'
           f'{fill} stroke="{border}" stroke-width="1"/>'
           f'<text x="{x + w/2:.1f}" y="{y + fs*1.38:.1f}" text-anchor="middle" '
           f'class="{p}-mono" font-size="{fs}" fill="{color}">{esc(text)}</text></g>')
    return svg, w


def chips_row(p: str, items: list, x: float, y: float, gap: float = 10, **kw) -> str:
    out, cx = [], x
    for it in items:
        s, w = chip(p, it, cx, y, **kw)
        out.append(s)
        cx += w + gap
    return "\n".join(out)


def chips_block(p: str, items: list, x: float, y: float, max_w: float,
                fs: float = 12, gap: float = 10, line_gap: float = 12,
                base_cls: str = "", **kw) -> tuple:
    """Word-wrapped chip cloud. Returns (svg, bottom_y)."""
    out, cx, cy = [], x, y
    for i, it in enumerate(items):
        pad = fs * 0.9
        w = len(it) * fs * 0.60 + pad * 2
        if cx + w > x + max_w:
            cx = x
            cy += fs * 1.9 + line_gap
        cls = f"{base_cls} {p}-d{(i % 4) + 1}".strip() if base_cls else ""
        s, _ = chip(p, it, cx, cy, fs, cls=cls, **kw)
        out.append(s)
        cx += w + gap
    return "\n".join(out), cy + fs * 1.9


def blood_drop(x: float, y: float, s: float, fill: str, opacity: float = 1.0) -> str:
    """Blood-drop glyph centered-ish at (x, y)."""
    op = f' opacity="{opacity}"' if opacity != 1.0 else ""
    return (f'<g transform="translate({x},{y}) scale({s})">'
            f'<path d="M 0 0 C -7 12 -12 18 -12 25 A 12 12 0 1 0 12 25 C 12 18 7 12 0 0 Z"'
            f' fill="{fill}"{op}/></g>')


# ============================================================ HERO BANNER
def hero() -> str:
    p = "hb"
    h = 480
    aria = ("Vaibhav Pratap Singh — offensive security, AI-driven red teaming, "
            "CTF champion. Rank 1 of 300+ teams, IIT Jodhpur CTF 2026. "
            "Founder and lead of Team Dexter. Ex-I4C, Ministry of Home Affairs.")

    style = fonts_css(p) + motion_css(p, extra="""
      .hb-sheen-t { animation: none; }
      .hb-pulse  { animation: hb-pulse 3.2s ease-in-out infinite; }
      @keyframes hb-pulse { 0%,100% { opacity:.5 } 50% { opacity:1 } }
      .hb-drip   { animation: none !important; }
    """) + f"""
    .hb-sheen {{ fill: url(#hb-sheen); }}
    .hb-pulse {{ animation: hb-pulse 3.2s ease-in-out infinite; }}
    .hb-drip  {{ animation: hb-drip 4.6s cubic-bezier(.65,0,.35,1) infinite; }}
    @keyframes hb-drip {{ 0% {{ transform: translateY(0); opacity: 0; }}
                          18% {{ opacity: 1; }} 70% {{ transform: translateY(46px); opacity: 1; }}
                          92% {{ transform: translateY(58px); opacity: 0; }} 100% {{ opacity: 0; }} }}
    """

    body = f"""
<defs>
  <linearGradient id="hb-bg" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#05070B"/><stop offset=".55" stop-color="{INK}"/><stop offset="1" stop-color="{INK2}"/>
  </linearGradient>
  <radialGradient id="hb-moon" cx="76%" cy="24%" r="34%">
    <stop offset="0" stop-color="{BLOOD}" stop-opacity=".34"/>
    <stop offset=".45" stop-color="{BLOODD}" stop-opacity=".16"/>
    <stop offset="1" stop-color="{BLOODD}" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="hb-teal" cx="12%" cy="88%" r="46%">
    <stop offset="0" stop-color="{TEALD}" stop-opacity=".42"/><stop offset="1" stop-color="{TEALD}" stop-opacity="0"/>
  </radialGradient>
  <pattern id="hb-grid" width="30" height="30" patternUnits="userSpaceOnUse">
    <path d="M30 0H0V30" fill="none" stroke="{TEAL}" stroke-opacity=".05"/>
  </pattern>
  <linearGradient id="hb-slide" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#20303A" stop-opacity=".9"/><stop offset="1" stop-color="#0D141B" stop-opacity=".95"/>
  </linearGradient>
  <linearGradient id="hb-smear" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{BLOODB}" stop-opacity=".95"/><stop offset=".6" stop-color="{BLOOD}" stop-opacity=".85"/>
    <stop offset="1" stop-color="{BLOODD}" stop-opacity=".95"/>
  </linearGradient>
  <filter id="hb-glow" x="-60%" y="-60%" width="220%" height="220%">
    <feGaussianBlur stdDeviation="7" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  {sheen("hb-sheen", p, 640)}
  <clipPath id="hb-clip"><rect width="{W}" height="{h}" rx="20"/></clipPath>
</defs>
<g clip-path="url(#hb-clip)">
  <rect width="{W}" height="{h}" fill="url(#hb-bg)"/>
  <rect width="{W}" height="{h}" fill="url(#hb-grid)"/>
  <rect width="{W}" height="{h}" fill="url(#hb-moon)"/>
  <rect width="{W}" height="{h}" fill="url(#hb-teal)"/>

  <!-- hairline frame -->
  <rect x="14" y="14" width="{W-28}" height="{h-28}" rx="14" fill="none" stroke="{LINE}" stroke-width="1"/>

  <!-- skyline silhouette (Miami, abstracted) -->
  <g opacity=".55">
    <rect x="700" y="258" width="26" height="98" fill="{INK3}"/>
    <rect x="734" y="232" width="18" height="124" fill="#0C1219"/>
    <rect x="758" y="276" width="30" height="80" fill="{INK3}"/>
    <rect x="796" y="218" width="22" height="138" fill="#0C1219"/>
    <rect x="826" y="262" width="16" height="94" fill="{INK3}"/>
    <rect x="850" y="240" width="28" height="116" fill="#0C1219"/>
    <rect x="886" y="286" width="34" height="70" fill="{INK3}"/>
    <rect x="928" y="226" width="20" height="130" fill="#0C1219"/>
    <rect x="956" y="270" width="26" height="86" fill="{INK3}"/>
    <rect x="990" y="248" width="18" height="108" fill="#0C1219"/>
    <rect x="1016" y="290" width="30" height="66" fill="{INK3}"/>
    <rect x="1054" y="236" width="22" height="120" fill="#0C1219"/>
    <rect x="1084" y="274" width="16" height="82" fill="{INK3}"/>
    <rect x="1108" y="252" width="30" height="104" fill="#0C1219"/>
  </g>

  <!-- left column -->
  <g class="{p}-in">
    <text class="{p}-mono" x="56" y="86" font-size="13" letter-spacing="4" fill="{TEAL}">
      <tspan fill="{BLOOD}">CASE FILE Nº 66135555</tspan>   ·   OPEN</text>
    <rect x="56" y="100" width="330" height="1" fill="{LINE}"/>
  </g>

  <g class="{p}-in {p}-d1">
    <text class="{p}-serif" x="52" y="176" font-size="76" font-weight="400" letter-spacing="-1" fill="{BONE}">
      VAIBHAV <tspan fill="url(#hb-sheen)">PRATAP</tspan></text>
    <text class="{p}-serif" x="52" y="256" font-size="76" font-weight="400" letter-spacing="-1" fill="{BONE}">SINGH
      <tspan class="hb-drip" fill="{BLOOD}">.</tspan></text>
  </g>

  <g class="{p}-in {p}-d2">
    <text class="{p}-mono" x="56" y="300" font-size="14" letter-spacing="2" fill="{MUTED}">
      OFFENSIVE SECURITY · AUTONOMOUS RED TEAMS · DECEPTION ENGINEERING</text>
    <text class="{p}-mono" x="56" y="326" font-size="14" letter-spacing="2" fill="{MUTED}">
      CTF — FOUNDER &amp; LEAD, <tspan fill="{BONE}">TEAM DEXTER</tspan></text>
  </g>

  <g class="{p}-in {p}-d3">
    <rect x="56" y="356" width="500" height="1" fill="{LINE}"/>
    <text class="{p}-mono" x="56" y="384" font-size="12" letter-spacing="2" fill="{FAINT}">
      B.TECH CSE — GLA UNIVERSITY, MATHURA (2024–2028)</text>
    <text class="{p}-mono" x="56" y="406" font-size="12" letter-spacing="2" fill="{FAINT}">
      EX-I4C — MINISTRY OF HOME AFFAIRS, GOVT. OF INDIA</text>
  </g>

  <!-- right column: the blood slide -->
  <g class="{p}-in {p}-d2" transform="rotate(-4 940 250)">
    <rect x="800" y="120" width="290" height="252" rx="10" fill="{BLOODD}" opacity=".55"/>
    <rect x="812" y="132" width="266" height="228" rx="6" fill="url(#hb-slide)"
          stroke="{TEAL}" stroke-opacity=".35" stroke-width="1.5"/>
    <rect x="812" y="132" width="266" height="228" rx="6" fill="none" stroke="{BONE}" stroke-opacity=".14"/>
    <text class="{p}-mono" x="830" y="160" font-size="10" letter-spacing="2.5" fill="{TEAL}">SLIDE Nº 01</text>
    <rect x="830" y="170" width="230" height="1" fill="{LINE}"/>
    <text class="{p}-serif" x="828" y="216" font-size="30" fill="{BONE}">RANK <tspan fill="{BLOODB}">1</tspan> / 300+</text>
    <text class="{p}-mono" x="830" y="240" font-size="11" letter-spacing="2" fill="{MUTED}">IIT JODHPUR CTF — NATIONAL</text>
    <path d="M 930 262 C 923 274 918 280 918 287 A 12 12 0 1 0 942 287 C 942 280 937 274 930 262 Z"
          fill="url(#hb-smear)" filter="url(#hb-glow)"/>
    <path d="M 962 270 C 957 279 953 284 953 289 A 9 9 0 1 0 971 289 C 971 284 967 279 962 270 Z"
          fill="{BLOOD}" opacity=".65"/>
    <text class="{p}-mono" x="830" y="330" font-size="10" letter-spacing="2" fill="{FAINT}">EVIDENCE: NATIONAL PODIUM · 6 EVENTS</text>
    <text class="{p}-mono" x="830" y="348" font-size="10" letter-spacing="2" fill="{FAINT}">CHAIN OF CUSTODY: TEAM DEXTER</text>
  </g>

  <!-- base rule -->
  <g class="{p}-in {p}-d4">
    <rect x="56" y="440" width="1088" height="1" fill="{LINE2}"/>
    <text class="{p}-mono" x="56" y="462" font-size="10" letter-spacing="3" fill="{FAINT}">MIAMI SLICE — PROFILE EDITION</text>
    <text class="{p}-mono" x="1144" y="462" font-size="10" letter-spacing="3" fill="{FAINT}" text-anchor="end">GITHUB.COM/VAIBHAVTHK</text>
  </g>
</g>"""
    return svg_doc(W, h, aria, body, style)


# ============================================================ SECTION TITLES
def title(num: str, label: str, heading: str, tag: str) -> str:
    p = f"t{num}"
    h = 120
    aria = f"Section {num} — {label}: {heading}"
    style = fonts_css(p) + motion_css(p) + f"""
    .{p}-sheen {{ fill: url(#{p}-sheen); }}
    """
    body = f"""
<defs>
  <linearGradient id="{p}-line" gradientUnits="userSpaceOnUse" x1="40" y1="0" x2="1160" y2="0">
    <stop offset="0" stop-color="{BLOOD}"/><stop offset=".55" stop-color="{BLOOD}" stop-opacity=".35"/>
    <stop offset="1" stop-color="{BLOOD}" stop-opacity="0"/>
  </linearGradient>
  {sheen(f"{p}-sheen", p, 460, dur="6.5s", begin="1.2s", c1=BONE, c2="#FFFFFF")}
</defs>
<rect width="{W}" height="{h}" fill="{INK}"/>
<g class="{p}-in">
  <text class="{p}-mono" x="40" y="38" font-size="12" letter-spacing="3.5" fill="{TEAL}">
    <tspan fill="{BLOOD}">{num}</tspan>   {esc(label.upper())}</text>
</g>
<g class="{p}-in {p}-d1">
  <text class="{p}-serif" x="38" y="86" font-size="42" font-weight="400" letter-spacing="-.5" fill="{BONE}">
    {esc(heading.split(' ', 1)[0])} <tspan class="{p}-sheen" font-style="italic">{esc(heading.split(' ', 1)[1])}</tspan></text>
</g>
<g class="{p}-in {p}-d2">
  <text class="{p}-mono" x="1160" y="86" font-size="11" letter-spacing="2.5" fill="{FAINT}" text-anchor="end">{esc(tag.upper())}</text>
</g>
<rect class="{p}-draw" x="40" y="104" width="1120" height="1" fill="none"
      stroke="url(#{p}-line)" stroke-width="1.4"/>
"""
    return svg_doc(W, h, aria, body, style)


# ============================================================ DOSSIER
def dossier() -> str:
    p = "ds"
    h = 560
    aria = ("Subject dossier. Vaibhav Pratap Singh, aka vaibhavthk, DIGITALHACK, "
            "founder and lead of Team Dexter. Role: cybersecurity engineer, offensive "
            "security, AI-driven red teaming, CTF competitor. Government record: "
            "cybersecurity intern at the Indian Cyber Crime Coordination Centre, "
            "Ministry of Home Affairs, June to July 2026. Education: B.Tech CSE, "
            "GLA University, Mathura, 2024 to 2028. Field record: rank 1 of 300+ at "
            "IIT Jodhpur CTF; 3rd at SURGE CTF; 6+ national CTF events; 23 AI agents "
            "in production; 38+ browser tools shipped; 92 percent attacker detection rate.")

    style = fonts_css(p) + motion_css(p, extra="") + f"""
    .{p}-panel {{ fill: url(#{p}-pv); }}
    """

    rows = [
        ("ROLE", "Cybersecurity Engineer — Offensive Security"),
        ("FOCUS", "AI-driven red teaming · Deception middleware · OSINT"),
        ("GOV. RECORD", "I4C, Ministry of Home Affairs (Jun–Jul 2026)"),
        ("EDUCATION", "B.Tech CSE, GLA University, Mathura (2024–2028)"),
        ("BASE", "Mathura, UP, India"),
    ]
    rows_svg = []
    ry = 262
    for label, val in rows:
        rows_svg.append(
            f'<text class="{p}-mono" x="56" y="{ry}" font-size="11" letter-spacing="2.5" fill="{FAINT}">{label}</text>'
            f'<text class="{p}-sans" x="230" y="{ry}" font-size="14" fill="{BONE}">{esc(val)}</text>')
        ry += 46

    stats = [
        ("RANK 1", "IIT JODHPUR CTF · 300+ TEAMS", BLOODB),
        ("3RD", "SURGE CTF — BMU, NATIONAL", BONE),
        ("6+", "NATIONAL CTF EVENTS · CAPTAIN", BONE),
        ("23", "AI AGENTS IN PRODUCTION", BONE),
        ("38+", "BROWSER TOOLS SHIPPED", BONE),
        ("92%", "ATTACKER DETECTION RATE", TEAL),
    ]
    cells = []
    for i, (num, cap, col) in enumerate(stats):
        cx = 656 + (i % 2) * 244
        cy = 150 + (i // 2) * 118
        cells.append(
            f'<g class="{p}-in {p}-d{(i % 4) + 1}">'
            f'<rect x="{cx}" y="{cy}" width="228" height="102" rx="8" fill="{INK3}" fill-opacity=".5" stroke="{LINE2}"/>'
            f'<text class="{p}-serif" x="{cx + 18}" y="{cy + 52}" font-size="30" fill="{col}">{num}</text>'
            f'<text class="{p}-mono" x="{cx + 18}" y="{cy + 78}" font-size="9" letter-spacing="1" fill="{MUTED}">{esc(cap)}</text></g>')

    body = f"""
<defs>
  <linearGradient id="{p}-bg" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{INK}"/><stop offset="1" stop-color="{INK2}"/>
  </linearGradient>
  <radialGradient id="{p}-glow" cx="10%" cy="0%" r="60%">
    <stop offset="0" stop-color="{BLOODD}" stop-opacity=".35"/><stop offset="1" stop-color="{BLOODD}" stop-opacity="0"/>
  </radialGradient>
  <clipPath id="{p}-clip"><rect width="{W}" height="{h}" rx="18"/></clipPath>
</defs>
<g clip-path="url(#{p}-clip)">
  <rect width="{W}" height="{h}" fill="url(#{p}-bg)"/>
  <rect width="{W}" height="{h}" fill="url(#{p}-glow)"/>
  <rect x="14" y="14" width="{W-28}" height="{h-28}" rx="12" fill="none" stroke="{LINE}" stroke-width="1"/>

  <g class="{p}-in">
    <text class="{p}-mono" x="56" y="72" font-size="12" letter-spacing="3.5" fill="{TEAL}">SUBJECT IDENTIFICATION</text>
    <rect x="56" y="86" width="560" height="1" fill="{LINE}"/>
  </g>
  <g class="{p}-in {p}-d1">
    <text class="{p}-serif" x="54" y="150" font-size="44" fill="{BONE}">Vaibhav Pratap Singh</text>
    <text class="{p}-mono" x="56" y="182" font-size="12" letter-spacing="2" fill="{MUTED}">AKA  <tspan fill="{BONE}">vaibhavthk</tspan>  ·  <tspan fill="{BONE}">DIGITALHACK</tspan>  ·  FOUNDER &amp; LEAD, <tspan fill="{BLOOD}">TEAM DEXTER</tspan></text>
  </g>
  <g class="{p}-in {p}-d2">
    <rect x="56" y="210" width="560" height="1" fill="{LINE2}"/>
    {"".join(rows_svg[:2])}
  </g>
  <g class="{p}-in {p}-d3">
    {"".join(rows_svg[2:])}
  </g>

  <g class="{p}-in {p}-d1">
    <text class="{p}-mono" x="656" y="72" font-size="12" letter-spacing="3.5" fill="{TEAL}">FIELD RECORD</text>
    <rect x="656" y="86" width="488" height="1" fill="{LINE}"/>
  </g>
  {"\n".join(cells)}
</g>"""
    return svg_doc(W, h, aria, body, style)


# ============================================================ RECORD (blood slides)
def record() -> str:
    p = "rc"
    h = 600
    slides = [
        ("01", "RANK 1", "IIT JODHPUR CTF", "NATIONAL — 300+ TEAMS · 2026", True),
        ("02", "3RD", "SURGE CTF — BMU", "NATIONAL PODIUM · 2026", True),
        ("03", "11TH", "ROOTACCESS CTF", "NATIONAL · 2026", False),
        ("04", "29TH", "UNI6CTF 1.0", "NATIONAL · 2026", False),
        ("05", "34TH", "IIIT LUCKNOW CTF", "OF 300+ TEAMS · 2026", False),
        ("06", "41ST", "HACKZERO '26", "NATIONAL · 2026", False),
    ]
    aria = ("The record — CTF finishes preserved as blood slides: rank 1 at IIT Jodhpur "
            "CTF (1 of 300+ teams); 3rd at SURGE CTF, BMU; 11th at RootAccess CTF; "
            "29th at UNI6CTF 1.0; 34th at IIIT Lucknow CTF (34 of 300+); 41st at "
            "HackZero '26. All led by Team Dexter. Writeups archived on GitHub.")

    style = fonts_css(p) + motion_css(p, extra="") + f"""
    .{p}-smear {{ animation: {p}-smear 6s ease-in-out infinite alternate; }}
    @keyframes {p}-smear {{ from {{ opacity:.75 }} to {{ opacity:1 }} }}
    """

    cards = []
    for i, (num, rank, event, sub, podium) in enumerate(slides):
        col, row = i % 3, i // 3
        x = 56 + col * 372
        y = 60 + row * 236 + (col * 8)  # slight stagger — evidence laid on a table
        accent = BLOODB if podium else BONE
        cards.append(f"""
<g class="{p}-in {p}-d{(i % 3) + 1}">
  <rect x="{x+6}" y="{y+6}" width="340" height="188" rx="10" fill="{BLOODD}" opacity=".38"/>
  <rect x="{x}" y="{y}" width="340" height="188" rx="8" fill="{INK2}" stroke="{LINE}" stroke-width="1"/>
  <rect x="{x}" y="{y}" width="340" height="188" rx="8" fill="none" stroke="{TEAL}" stroke-opacity=".22"/>
  <text class="{p}-mono" x="{x+20}" y="{y+30}" font-size="10" letter-spacing="2.5" fill="{TEAL}">SLIDE Nº {num}</text>
  <rect x="{x+20}" y="{y+40}" width="300" height="1" fill="{LINE2}"/>
  <text class="{p}-serif" x="{x+18}" y="{y+96}" font-size="40" fill="{accent}">{rank}</text>
  <text class="{p}-mono" x="{x+20}" y="{y+126}" font-size="12.5" letter-spacing="1.5" fill="{BONE}">{esc(event)}</text>
  <text class="{p}-mono" x="{x+20}" y="{y+146}" font-size="10" letter-spacing="1.5" fill="{FAINT}">{esc(sub)}</text>
  <g class="{p}-smear">
    <circle cx="{x+306}" cy="{y+92}" r="26" fill="{BLOOD}" opacity=".14"/>
    {blood_drop(x + 306, y + 74, 0.72, BLOOD, 0.95 if podium else 0.75)}
  </g>
  <text class="{p}-mono" x="{x+20}" y="{y+172}" font-size="9" letter-spacing="2" fill="{FAINT}">CHAIN OF CUSTODY — TEAM DEXTER</text>
</g>""")

    body = f"""
<rect width="{W}" height="{h}" fill="{INK}"/>
<rect width="{W}" height="{h}" fill="url(#{p}-wash)"/>
{"".join(cards)}
<g class="{p}-in {p}-d3">
  <rect x="56" y="548" width="1088" height="1" fill="{LINE2}"/>
  <text class="{p}-mono" x="56" y="576" font-size="11" letter-spacing="2" fill="{MUTED}">EVERY FINISH CAPTAINED BY <tspan fill="{BLOOD}">TEAM DEXTER</tspan> — ATTACK-CHAIN WRITEUPS ARCHIVED AT <tspan fill="{TEAL}">github.com/vaibhavthk/dexter-writeups</tspan></text>
</g>
<defs>
  <radialGradient id="{p}-wash" cx="85%" cy="10%" r="70%">
    <stop offset="0" stop-color="{BLOODD}" stop-opacity=".22"/><stop offset="1" stop-color="{BLOODD}" stop-opacity="0"/>
  </radialGradient>
</defs>"""
    return svg_doc(W, h, aria, body, style)


# ============================================================ PROJECT CARDS
def _v_agents(p) -> str:
    nodes = [(0, 0, BLOODB, 5.5)]
    import math
    for ring in (1, 2):
        n = 6 * ring
        for k in range(n):
            ang = k * math.pi * 2 / n + (0.4 if ring == 2 else 0)
            r = 46 if ring == 1 else 82
            nodes.append((math.cos(ang) * r, math.sin(ang) * r * 0.78, TEAL if ring == 1 else BONE, 3 if ring == 1 else 2.2))
    lines = "".join(
        f'<line x1="{940+nx*0.62}" y1="{215+ny*0.62}" x2="940" y2="215" stroke="{LINE}" stroke-width=".8"/>'
        for nx, ny, _, _ in nodes[1:])
    dots = "".join(
        f'<circle cx="{940+nx*0.62}" cy="{215+ny*0.62}" r="{r}" fill="{c}" opacity=".9"/>'
        for nx, ny, c, r in nodes)
    return (f'{lines}{dots}'
            f'<text class="{p}-mono" x="940" y="272" font-size="9" letter-spacing="2" fill="{FAINT}" text-anchor="middle">GHOST PROTOCOL — 23 AGENTS</text>')


def _v_mirror(p) -> str:
    return f"""
  <rect x="856" y="150" width="128" height="74" rx="6" fill="{INK3}" stroke="{LINE2}" stroke-dasharray="4 4"/>
  <text class="{p}-mono" x="920" y="180" font-size="9" letter-spacing="1.5" fill="{FAINT}" text-anchor="middle">REAL BACKEND</text>
  <text class="{p}-mono" x="920" y="198" font-size="9" letter-spacing="1.5" fill="{FAINT}" text-anchor="middle">(NEVER TOUCHED)</text>
  <rect x="1006" y="150" width="128" height="74" rx="6" fill="{BLOODD}" fill-opacity=".5" stroke="{BLOOD}" stroke-width="1.2"/>
  <text class="{p}-mono" x="1070" y="180" font-size="9" letter-spacing="1.5" fill="{BONE}" text-anchor="middle">MIRROR WORLD</text>
  <text class="{p}-mono" x="1070" y="198" font-size="9" letter-spacing="1.5" fill="{BLOODB}" text-anchor="middle">ATTACKER TRAPPED</text>
  <path d="M 800 240 C 830 240 838 187 854 187" fill="none" stroke="{FAINT}" stroke-width="1.2" stroke-dasharray="3 3"/>
  <path d="M 800 240 C 860 240 950 240 1004 187" fill="none" stroke="{BLOOD}" stroke-width="1.6"/>
  <polygon points="1004,187 994,183 996,194" fill="{BLOOD}"/>
  <circle cx="800" cy="240" r="4" fill="{BONE}"/>
  <text class="{p}-mono" x="790" y="262" font-size="9" letter-spacing="1.5" fill="{MUTED}">ATTACKER</text>
  <circle cx="940" cy="252" r="3" fill="{TEAL}" class="{p}-blink"/>
  <text class="{p}-mono" x="952" y="256" font-size="9" letter-spacing="1.5" fill="{TEAL}">SOC ALERT — REAL TIME</text>"""


def _v_browser(p) -> str:
    tiles = ""
    for r in range(3):
        for c in range(8):
            x = 806 + c * 42
            y = 172 + r * 42
            hot = (r == 1 and c == 5)
            tiles += (f'<rect x="{x}" y="{y}" width="34" height="34" rx="4" '
                      f'fill="{BLOODD}" fill-opacity="{0.85 if hot else 0.28}" '
                      f'stroke="{BLOOD if hot else LINE2}" stroke-width="{1.2 if hot else 1}"/>')
    return f"""
  <rect x="790" y="128" width="374" height="188" rx="10" fill="{INK2}" stroke="{LINE}"/>
  <rect x="790" y="128" width="374" height="26" rx="10" fill="{INK3}"/>
  <rect x="790" y="144" width="374" height="10" fill="{INK3}"/>
  <circle cx="808" cy="141" r="4" fill="{BLOOD}"/>
  <circle cx="824" cy="141" r="4" fill="{FAINT}"/>
  <circle cx="840" cy="141" r="4" fill="{FAINT}" opacity=".5"/>
  <text class="{p}-mono" x="960" y="145" font-size="9.5" letter-spacing="1.5" fill="{FAINT}" text-anchor="middle">dexterhide.vercel.app</text>
  {tiles}
  <text class="{p}-mono" x="960" y="338" font-size="9" letter-spacing="2" fill="{FAINT}" text-anchor="middle">38+ TOOLS — ZERO BACKEND, ZERO TRACE</text>"""


def _v_leaderboard(p) -> str:
    rows = [("#1", 1.0, BLOODB), ("#2", .72, BONE), ("#3", .58, BONE), ("#4", .46, FAINT), ("#5", .36, FAINT)]
    bars = ""
    for i, (rk, wf, col) in enumerate(rows):
        y = 158 + i * 36
        bars += (f'<text class="{p}-mono" x="806" y="{y+13}" font-size="11" fill="{col}">{rk}</text>'
                 f'<rect x="{836}" y="{y}" width="{290*wf:.0f}" height="16" rx="3" fill="{col}" opacity=".85"/>'
                 f'<text class="{p}-mono" x="{836+290*wf+10:.0f}" y="{y+13}" font-size="9" letter-spacing="1.5" fill="{FAINT}">team dexter</text>')
    return (f'<polygon points="1148,150 1156,168 1140,168" fill="{BLOODB}"/>'
            f'{bars}'
            f'<text class="{p}-mono" x="960" y="342" font-size="9" letter-spacing="2" fill="{FAINT}" text-anchor="middle">DYNAMIC SCORING — FIRST BLOOD BONUS</text>')


def _v_anomaly(p) -> str:
    import random
    random.seed(4)
    pts = ""
    for _ in range(46):
        import math
        a = random.random() * math.pi * 2
        r = random.random() ** 0.5 * 78
        pts += f'<circle cx="{940+math.cos(a)*r*1.25:.0f}" cy="{225+math.sin(a)*r*0.8:.0f}" r="2.4" fill="{BONE}" opacity=".8"/>'
    out = ""
    for ox, oy in ((1052, 168), (872, 282), (1102, 258)):
        out += f'<circle cx="{ox}" cy="{oy}" r="3.6" fill="{BLOODB}"/>'
    return f"""
  <ellipse cx="940" cy="225" rx="104" ry="70" fill="none" stroke="{TEAL}" stroke-opacity=".5" stroke-dasharray="5 5" stroke-width="1.2"/>
  {pts}{out}
  <text class="{p}-mono" x="838" y="322" font-size="9" letter-spacing="1.5" fill="{MUTED}">BOUNDARY OF NORMAL</text>
  <text class="{p}-mono" x="1060" y="160" font-size="9" letter-spacing="1.5" fill="{BLOODB}">ZERO-DAY</text>
  <text class="{p}-mono" x="940" y="352" font-size="9" letter-spacing="2" fill="{FAINT}" text-anchor="middle">TRAINED ON BENIGN TRAFFIC ONLY</text>"""


def project_card(idx, kicker, name, facts, stack, evidence, link_label, link_url, visual) -> str:
    p = f"pr{idx}"
    h = 400
    facts_svg = "".join(
        f'<text class="{p}-sans" x="56" y="{188 + i*30}" font-size="14" fill="{MUTED}">'
        f'<tspan fill="{BLOOD}" class="{p}-mono" font-size="12">›</tspan>  {esc(f)}</text>'
        for i, f in enumerate(facts))
    stack_svg = chips_row(p, stack, 56, 300, fs=11.5, color=BONE, border=LINE,
                          bg="#0D141B", cls=f"{p}-chip")
    aria = f"{name}. " + " ".join(facts) + " Stack: " + ", ".join(stack) + "."

    style = fonts_css(p) + motion_css(p, extra=".{}-chip {{}}".format(p)) + f"""
    .{p}-chip {{ animation: {p}-in .7s cubic-bezier(.34,1.56,.64,1) both; }}
    .{p}-chip:nth-child(1) {{ animation-delay:.5s }} .{p}-chip:nth-child(2) {{ animation-delay:.58s }}
    .{p}-chip:nth-child(3) {{ animation-delay:.66s }} .{p}-chip:nth-child(4) {{ animation-delay:.74s }}
    .{p}-chip:nth-child(5) {{ animation-delay:.82s }} .{p}-chip:nth-child(6) {{ animation-delay:.9s }}
    @keyframes {p}-in {{ from {{ opacity:0; transform: translateY(8px) }} to {{ opacity:1; transform:none }} }}
    .{p}-blink {{ animation: {p}-blink 1.6s ease-in-out infinite; }}
    @keyframes {p}-blink {{ 0%,100% {{ opacity:.3 }} 50% {{ opacity:1 }} }}
    """

    body = f"""
<defs>
  <linearGradient id="{p}-bg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{INK2}"/><stop offset="1" stop-color="{INK}"/>
  </linearGradient>
  <pattern id="{p}-grid" width="26" height="26" patternUnits="userSpaceOnUse">
    <path d="M26 0H0V26" fill="none" stroke="{TEAL}" stroke-opacity=".05"/>
  </pattern>
  <radialGradient id="{p}-glow" cx="84%" cy="30%" r="55%">
    <stop offset="0" stop-color="{BLOODD}" stop-opacity=".6"/><stop offset="1" stop-color="{BLOODD}" stop-opacity="0"/>
  </radialGradient>
  <clipPath id="{p}-clip"><rect width="{W}" height="{h}" rx="18"/></clipPath>
</defs>
<g clip-path="url(#{p}-clip)">
  <rect width="{W}" height="{h}" fill="url(#{p}-bg)"/>
  <rect x="740" width="460" height="{h}" fill="url(#{p}-grid)"/>
  <rect width="{W}" height="{h}" fill="url(#{p}-glow)"/>
  <rect x="14" y="14" width="{W-28}" height="{h-28}" rx="12" fill="none" stroke="{LINE}" stroke-width="1"/>

  <g class="{p}-in {p}-d1">
    <text class="{p}-mono" x="56" y="66" font-size="12" letter-spacing="2.6" fill="{TEAL}">{esc(kicker)}</text>
  </g>
  <g class="{p}-in {p}-d1">
    <text class="{p}-serif" x="54" y="122" font-size="44" letter-spacing="-.5" fill="{BONE}">{esc(name)}</text>
  </g>
  <g class="{p}-in {p}-d2">
    {facts_svg}
  </g>
  <g class="{p}-in {p}-d3">
    {stack_svg}
  </g>
  <g class="{p}-in">
    {visual(p)}
  </g>
  <g class="{p}-in {p}-d4">
    <rect x="56" y="352" width="1088" height="1" fill="{LINE2}"/>
    <text class="{p}-mono" x="56" y="376" font-size="10" letter-spacing="1.8" fill="{FAINT}">{esc(evidence)}</text>
    <a href="{link_url}" target="_blank">
      <text class="{p}-mono" x="1144" y="376" font-size="10" letter-spacing="1.5" fill="{TEAL}" text-anchor="end">{esc(link_label)}  ↗</text>
    </a>
  </g>
</g>"""
    return svg_doc(W, h, aria, body, style)


def projects() -> list:
    return [
        ("01", "01 · AUTONOMOUS RED TEAMS", "DEXTER AI PENTEST",
         ["23 specialized AI agents over 120+ integrated security tools",
          "41 operation templates — web, network, AD, cloud, OSINT, CTF",
          "Ghost Protocol: full engagements end-to-end, zero manual intervention"],
         ["LangGraph", "MCP", "SQLite", "MITRE ATT&CK"],
         "EVIDENCE: 50+ LAB ENGAGEMENTS · 6 ATTACK CATEGORIES",
         "github.com/vaibhavthk/DEXTER-AI-PENTEST-V2",
         "https://github.com/vaibhavthk/DEXTER-AI-PENTEST-V2", _v_agents),
        ("02", "02 · ACTIVE DEFENSE", "GHOSTMIRROR",
         ["Detect → Deceive → Track → Trap: attackers routed into a mirrored fake backend",
          "WRAITH threat scoring — IP reputation 25% · anomaly 35% · behavior 40%",
          "92% attacker detection rate, zero false positives across 100+ attack scenarios"],
         ["FastAPI", "Gemini", "SQLite", "Next.js 14"],
         "EVIDENCE: SOC ALERTS IN REAL TIME · MITRE MAPPING · HONEYTOKENS",
         "github.com/vaibhavthk/GHOSTMIRROR",
         "https://github.com/vaibhavthk/GHOSTMIRROR", _v_mirror),
        ("03", "03 · BROWSER ARSENAL", "DEXTERHIDE",
         ["38+ client-side tools — recon, DNS, threat intel, CVE, dorks, crypto",
          "Zero backend, zero trace — speed and privacy by architecture",
          "Field-tested across 6+ national CTFs, including the IIT Jodhpur win"],
         ["Client-side", "Vercel"],
         "EVIDENCE: DEPLOYED LIVE — USED IN NATIONAL COMPETITION",
         "dexterhide.vercel.app  ↗",
         "https://dexterhide.vercel.app", _v_browser),
        ("04", "04 · COMPETITION INFRASTRUCTURE", "DEXTER PLAYZ",
         ["CTF platform — challenge management, dynamic scoring, first-blood bonuses",
          "JWT auth with refresh sessions · real-time leaderboard",
          "Seeded challenges across 7 categories · Docker Compose deploy"],
         ["JWT", "Docker", "FastAPI", "Vite"],
         "EVIDENCE: PRODUCTION-READY — INSPIRED BY CTFD, PICOCTF, HTB",
         "github.com/vaibhavthk/ctf-platform  ↗",
         "https://github.com/vaibhavthk/ctf-platform", _v_leaderboard),
        ("05", "05 · ANOMALY DETECTION", "ZERO-DAY RADAR",
         ["Learns normal traffic only — flags deviations without labeled attacks",
          "Isolation Forest (primary) · One-Class SVM · Local Outlier Factor",
          "Leakage-safe pipeline — ROC, confusion matrix, score distributions"],
         ["Python", "scikit-learn"],
         "EVIDENCE: UNSUPERVISED — BOUNDARY OF NORMALITY BY DESIGN",
         "github.com/vaibhavthk/zeroday  ↗",
         "https://github.com/vaibhavthk/zeroday", _v_anomaly),
    ]


# ============================================================ ARSENAL
def arsenal() -> str:
    p = "ar"
    h = 470
    aria = ("Arsenal. Offense: web app pentesting, network exploitation, privilege "
            "escalation, OSINT, red teaming, autonomous orchestration. AI and LLM: "
            "LangGraph orchestration, MCP protocol, LLM tool-calling, MITRE ATT&CK "
            "correlation, threat scoring. Languages: Python, Bash, Java. Frameworks: "
            "FastAPI, Next.js, Prisma, SQLite, Docker. Tools: Nmap, Burp Suite, "
            "Metasploit, SQLMap, Gobuster, Hydra, John, Wireshark, Nuclei, Linux CLI. "
            "Labs: TryHackMe top 35% with 50+ rooms, HackTheBox, 6+ national CTFs.")

    style = fonts_css(p) + motion_css(p, extra="")

    groups_l = [
        ("OFFENSE", ["Web App Pentesting", "Network Exploitation", "Privilege Escalation",
                     "OSINT", "Red Teaming", "Autonomous Orchestration"], BLOOD),
        ("AI / LLM", ["LangGraph", "MCP Protocol", "LLM Tool-Calling",
                      "MITRE ATT&CK Correlation", "Threat Scoring"], TEAL),
        ("LANGUAGES", ["Python", "Bash", "Java"], BONE),
    ]
    groups_r = [
        ("FRAMEWORKS & DATA", ["FastAPI", "Next.js", "Prisma", "SQLite", "Docker"], BONE),
        ("TOOLS", ["Nmap", "Burp Suite", "Metasploit", "SQLMap", "Gobuster",
                   "Hydra", "John", "Wireshark", "Nuclei", "Linux CLI"], BONE),
        ("LABS & RANKS", ["TryHackMe — Top 35% · 50+ rooms", "HackTheBox", "6+ National CTFs"], TEAL),
    ]

    def group_block(x, y, label, items, accent):
        head = (f'<g class="{p}-in">'
                f'<text class="{p}-mono" x="{x}" y="{y}" font-size="12" letter-spacing="3" fill="{accent}">{esc(label)}</text>'
                f'<rect x="{x}" y="{y+12}" width="520" height="1" fill="{LINE}"/></g>')
        chips, bottom = chips_block(p, items, x, y + 30, 520, fs=12,
                                    color=MUTED, border=LINE, bg="#0D141B",
                                    base_cls=f"{p}-in")
        return head + chips, bottom

    left_svg, ly = "", 96
    left_parts = []
    for label, items, accent in groups_l:
        s, ly = group_block(56, ly, label, items, accent)
        left_parts.append(s)
        ly += 46
    right_svg = ""
    ry = 96
    right_parts = []
    for label, items, accent in groups_r:
        s, ry = group_block(624, ry, label, items, accent)
        right_parts.append(s)
        ry += 46

    body = f"""
<defs>
  <radialGradient id="{p}-wash" cx="50%" cy="0%" r="80%">
    <stop offset="0" stop-color="{TEALD}" stop-opacity=".14"/><stop offset="1" stop-color="{TEALD}" stop-opacity="0"/>
  </radialGradient>
  <clipPath id="{p}-clip"><rect width="{W}" height="{h}" rx="18"/></clipPath>
</defs>
<g clip-path="url(#{p}-clip)">
  <rect width="{W}" height="{h}" fill="{INK}"/>
  <rect width="{W}" height="{h}" fill="url(#{p}-wash)"/>
  <rect x="14" y="14" width="{W-28}" height="{h-28}" rx="12" fill="none" stroke="{LINE}" stroke-width="1"/>
  <text class="{p}-mono" x="56" y="56" font-size="11" letter-spacing="2.5" fill="{FAINT}">LOADOUT — VERIFIED IN LABS AND NATIONAL ARENAS</text>
  <rect x="596" y="40" width="1" height="390" fill="{LINE2}"/>
  {"".join(left_parts)}
  {"".join(right_parts)}
</g>"""
    return svg_doc(W, h, aria, body, style)


# ============================================================ CERTS
def certs() -> str:
    p = "ct"
    h = 330
    plates = [
        ("COWA", "OFFENSIVE WEB APP SECURITY", True),
        ("CRTOM", "RED TEAM OPERATIONS MANAGER", True),
        ("DSPM", "DATA SECURITY POSTURE MANAGEMENT", True),
        ("CNMP+", "NMAP RECON & EXPLOIT DISCOVERY", True),
        ("MSAC+", "RED TEAMING — EXPLOIT DEV (ASM & C)", False),
        ("OCFI", "DFIR — DIGITAL FORENSICS", False),
    ]
    aria = ("Credentials. COWA offensive web app security; CRTOM red team operations "
            "manager; DSPM data security posture management; CNMP+ NMAP recon and "
            "exploit discovery — verified. In progress: MSAC+ red teaming exploit "
            "development with assembly and C; OCFI DFIR digital forensics.")

    style = fonts_css(p) + motion_css(p, extra="")

    cells = []
    for i, (code, name, done) in enumerate(plates):
        x = 56 + (i % 3) * 372
        y = 66 + (i // 3) * 120
        col, lab = (BLOOD, "VERIFIED") if done else (TEAL, "IN PROGRESS")
        cells.append(f"""
<g class="{p}-in {p}-d{(i % 3) + 1}">
  <rect x="{x}" y="{y}" width="340" height="102" rx="8" fill="{INK2}" stroke="{LINE}" stroke-width="1"/>
  <rect x="{x}" y="{y}" width="4" height="102" rx="2" fill="{col}"/>
  <text class="{p}-serif" x="{x+24}" y="{y+44}" font-size="26" fill="{BONE}">{code}</text>
  <text class="{p}-mono" x="{x+24}" y="{y+68}" font-size="9.5" letter-spacing="1.6" fill="{MUTED}">{esc(name)}</text>
  <rect x="{x+232}" y="{y+22}" width="88" height="22" rx="11" fill="none" stroke="{col}" stroke-width="1"/>
  <text class="{p}-mono" x="{x+276}" y="{y+37}" font-size="8.5" letter-spacing="1.8" fill="{col}" text-anchor="middle">{lab}</text>
</g>""")

    body = f"""
<rect width="{W}" height="{h}" fill="{INK}"/>
<rect width="{W}" height="{h}" fill="url(#{p}-wash)"/>
{"".join(cells)}
<g class="{p}-in {p}-d3">
  <rect x="56" y="300" width="1088" height="1" fill="{LINE2}"/>
  <text class="{p}-mono" x="56" y="322" font-size="10" letter-spacing="2" fill="{FAINT}">CREDENTIALS CROSS-CHECKED AGAINST ISSUING BODIES — FULL LIST ON THE PORTFOLIO SITE</text>
</g>
<defs>
  <radialGradient id="{p}-wash" cx="20%" cy="100%" r="70%">
    <stop offset="0" stop-color="{BLOODD}" stop-opacity=".18"/><stop offset="1" stop-color="{BLOODD}" stop-opacity="0"/>
  </radialGradient>
</defs>"""
    return svg_doc(W, h, aria, body, style)


# ============================================================ FOOTER
def footer() -> str:
    p = "ft"
    h = 300
    aria = ("Open channel. Contact Vaibhav Pratap Singh: vaibhavps3107@gmail.com, "
            "github.com/vaibhavthk, linkedin.com/in/vaibhavthk, "
            "tryhackme.com/p/DIGITALHACK, dexterhide.vercel.app. Offense informs defense.")

    style = fonts_css(p) + motion_css(p) + f"""
    .{p}-sheen {{ fill: url(#{p}-sheen); }}
    """

    contacts = [
        ("EMAIL", "vaibhavps3107@gmail.com", "mailto:vaibhavps3107@gmail.com"),
        ("GITHUB", "github.com/vaibhavthk", "https://github.com/vaibhavthk"),
        ("LINKEDIN", "in/vaibhavthk", "https://www.linkedin.com/in/vaibhavthk"),
        ("TRYHACKME", "p/DIGITALHACK", "https://tryhackme.com/p/DIGITALHACK"),
        ("ARSENAL", "dexterhide.vercel.app", "https://dexterhide.vercel.app"),
    ]
    rows = []
    for i, (label, val, url) in enumerate(contacts):
        x = 70 + (i % 3) * 380
        y = 196 + (i // 3) * 44
        rows.append(
            f'<g class="{p}-in {p}-d{(i % 3) + 1}">'
            f'<circle cx="{x}" cy="{y-4}" r="3" fill="{BLOOD}"/>'
            f'<text class="{p}-mono" x="{x+14}" y="{y}" font-size="10" letter-spacing="2.5" fill="{FAINT}">{label}</text>'
            f'<a href="{url}" target="_blank"><text class="{p}-mono" x="{x+118}" y="{y}" font-size="12.5" fill="{TEAL}">{esc(val)}</text></a></g>')

    body = f"""
<defs>
  <linearGradient id="{p}-bg" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{INK}"/><stop offset="1" stop-color="#05070B"/>
  </linearGradient>
  <radialGradient id="{p}-moon" cx="85%" cy="15%" r="40%">
    <stop offset="0" stop-color="{BLOODD}" stop-opacity=".3"/><stop offset="1" stop-color="{BLOODD}" stop-opacity="0"/>
  </radialGradient>
  {sheen(f"{p}-sheen", p, 420, dur="6s", begin="1s", c1=BONE, c2="#FFFFFF")}
</defs>
<rect width="{W}" height="{h}" fill="url(#{p}-bg)"/>
<rect width="{W}" height="{h}" fill="url(#{p}-moon)"/>
<rect x="14" y="14" width="{W-28}" height="{h-28}" rx="12" fill="none" stroke="{LINE}" stroke-width="1"/>

<g class="{p}-in">
  <text class="{p}-mono" x="56" y="78" font-size="12" letter-spacing="3.5" fill="{TEAL}">OPEN CHANNEL</text>
</g>
<g class="{p}-in {p}-d1">
  <text class="{p}-serif" x="54" y="142" font-size="58" letter-spacing="-1" fill="{BONE}">Offense informs <tspan class="{p}-sheen" font-style="italic">defense.</tspan></text>
</g>
<g class="{p}-in {p}-d2">
  <rect x="56" y="168" width="1088" height="1" fill="{LINE2}"/>
</g>
{"".join(rows)}
<g class="{p}-in {p}-d3">
  <text class="{p}-mono" x="56" y="278" font-size="10" letter-spacing="3" fill="{FAINT}">CASE FILE — VAIBHAV PRATAP SINGH · TEAM DEXTER</text>
  <text class="{p}-mono" x="1144" y="278" font-size="10" letter-spacing="3" fill="{FAINT}" text-anchor="end">GITHUB.COM/VAIBHAVTHK</text>
</g>"""
    return svg_doc(W, h, aria, body, style)


# ============================================================ MAIN
def main():
    OUT.mkdir(parents=True, exist_ok=True)

    assets = {"hero-banner.svg": hero()}
    titles = [
        ("01", "Dossier", "Subject profile", "Case Nº 66135555", "title-01-dossier.svg"),
        ("02", "The record", "Trophies under glass", "Evidence locker", "title-02-record.svg"),
        ("03", "Operations", "Shipped systems", "Weapons cache", "title-03-operations.svg"),
        ("04", "Arsenal", "Tools of the trade", "Loadout", "title-04-arsenal.svg"),
        ("05", "Evidence locker", "Commit activity", "Daily sweep", "title-05-evidence.svg"),
        ("06", "Credentials", "Clearance plates", "Verified", "title-06-credentials.svg"),
        ("07", "Open channel", "Reach the operator", "Secure line", "title-07-contact.svg"),
    ]
    for num, label, heading, tag, fname in titles:
        assets[fname] = title(num, label, heading, tag)

    assets["dossier.svg"] = dossier()
    assets["record.svg"] = record()
    for idx, kick, name, facts, stack, evidence, link_label, link_url, visual in projects():
        assets[f"project-{idx}-{name.lower().replace(' ', '-')}.svg"] = project_card(
            idx, kick, name, facts, stack, evidence, link_label, link_url, visual)
    assets["arsenal.svg"] = arsenal()
    assets["certs.svg"] = certs()
    assets["footer.svg"] = footer()

    for name, svg in assets.items():
        (OUT / name).write_text(svg, encoding="utf-8")
        print(f"  wrote assets/{name}")
    print(f"\n{len(assets)} assets generated → {OUT}")


if __name__ == "__main__":
    main()
