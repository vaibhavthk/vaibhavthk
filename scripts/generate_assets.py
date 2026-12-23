#!/usr/bin/env python3
"""
TEAM DEXTER — GitHub profile asset generator
=============================================
Regenerates every SVG used by the profile README:
    hero banner, 10 section titles, dossier, kill feed, 3 project cards,
    weapons cache, credentials, footer, contribution-snake placeholder.

Usage:
    python3 scripts/generate_assets.py            -> writes to ./assets
    python3 scripts/generate_assets.py -o mydir   -> writes to mydir

Design system: classified-dossier, blood-red on near-black.
No external fonts, no external deps. Pure Python. Seeded (deterministic).
"""
import argparse
import os
import random

# ---------------------------------------------------------------- tokens ---
W = 1280
BG      = "#05070B"
PANEL   = "#0B0F16"
PANEL2  = "#10141C"
BORDER  = "#212836"
RED     = "#E10600"
BRIGHT  = "#FF3B30"
GOLD    = "#FFC53D"
GREEN   = "#3FB950"
BLUE    = "#58A6FF"
TEXT    = "#F0F4F9"
MUTED   = "#98A4B3"
DIM     = "#5A6472"
MONO = "'Cascadia Code','SF Mono',Consolas,Menlo,'Courier New',monospace"
SANS = "'Segoe UI',Roboto,'Helvetica Neue',Arial,sans-serif"
BRAND = "TEAM DEXTER // INTELLIGENCE DIVISION"

CHAR_W = 0.60   # mono char width factor (of font size)
SANS_W = 0.58

def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def t(x, y, s, size=14, fill=TEXT, mono=False, weight="normal",
      anchor="start", ls=None, opacity=1.0):
    fam = MONO if mono else SANS
    lsa = f' letter-spacing="{ls}"' if ls else ""
    opa = "" if opacity >= 1 else f' opacity="{opacity}"'
    return (f'<text x="{x}" y="{y}" font-family="{fam}" font-size="{size}" '
            f'fill="{fill}" font-weight="{weight}" text-anchor="{anchor}"{lsa}{opa}>'
            f'{esc(s)}</text>')

def tw(s, size, mono=False, bold=False):
    f = CHAR_W if mono else SANS_W
    if bold:
        f *= 1.06
    return len(s) * size * f

def line(x1, y1, x2, y2, stroke=BORDER, sw=1, opacity=1.0, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    o = "" if opacity >= 1 else f' opacity="{opacity}"'
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{sw}"{d}{o}/>'

def rect(x, y, w, h, fill=PANEL, rx=0, stroke=None, sw=1, opacity=1.0):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    o = "" if opacity >= 1 else f' opacity="{opacity}"'
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"{s}{o}/>'

def brackets(x, y, w, h, color=RED, L=22, sw=3, opacity=0.85):
    p = []
    for cx, cy, dx, dy in ((x, y, 1, 1), (x + w, y, -1, 1), (x, y + h, 1, -1), (x + w, y + h, -1, -1)):
        p.append(f'<path d="M {cx + dx*L} {cy} L {cx} {cy} L {cx} {cy + dy*L}" '
                 f'fill="none" stroke="{color}" stroke-width="{sw}" opacity="{opacity}"/>')
    return "".join(p)

def chip(x, y, label, color, size=12.5):
    """Pill chip with status dot. Returns (svg, width)."""
    w = tw(label, size, mono=True) * 1.12 + 44
    s = (rect(x, y, w, 24, fill=PANEL2, rx=12, stroke=color, sw=1, opacity=0.95)
         + f'<circle cx="{x + 16}" cy="{y + 12}" r="3.5" fill="{color}"/>'
         + t(x + 27, y + 16.5, label, size, TEXT, mono=True))
    return s, w

def stamp(cx, cy, label, rot=-7, w=None, h=40, size=17, ls=3):
    w = w or (tw(label, size, mono=True) + len(label) * ls + 34)
    return (f'<g transform="translate({cx},{cy}) rotate({rot})">'
            f'<rect x="{-w/2}" y="{-h/2}" width="{w}" height="{h}" fill="none" '
            f'stroke="{BRIGHT}" stroke-width="2.5" opacity="0.9"/>'
            + t(0, 6, label, size, BRIGHT, mono=True, weight="bold", anchor="middle", ls=ls)
            + '</g>')

def redacted(x, y, w, h=16):
    return rect(x, y, w, h, fill="#161B24", rx=3)

def vignette():
    return ('<radialGradient id="vig" cx="50%" cy="40%" r="78%">'
            '<stop offset="52%" stop-color="#000000" stop-opacity="0"/>'
            '<stop offset="100%" stop-color="#000000" stop-opacity="0.55"/>'
            '</radialGradient>')

def glow(id_="glow", color=RED):
    return (f'<radialGradient id="{id_}">'
            f'<stop offset="0%" stop-color="{color}" stop-opacity="0.28"/>'
            f'<stop offset="45%" stop-color="{color}" stop-opacity="0.10"/>'
            f'<stop offset="100%" stop-color="{color}" stop-opacity="0"/>'
            f'</radialGradient>')

def dots_pattern():
    return ('<pattern id="dots" width="26" height="26" patternUnits="userSpaceOnUse">'
            '<circle cx="2" cy="2" r="1.1" fill="#141A26"/></pattern>')

def rain(w, h, n_cols=44, seed=7):
    rnd = random.Random(seed)
    glyphs = "01{}[]<>/*#$%&@!?XKZ="
    out = []
    for _ in range(n_cols):
        x = rnd.randint(14, w - 14)
        n = rnd.randint(3, 15)
        fs = rnd.choice([11, 12, 13])
        op = rnd.uniform(0.035, 0.085)
        y0 = rnd.randint(-30, int(h * 0.55))
        col = []
        for j in range(n):
            col.append(t(x, y0 + j * 15, rnd.choice(glyphs), fs, RED, mono=True,
                         opacity=round(op + j * 0.003, 3)))
        col.append(t(x, y0 + n * 15, rnd.choice(glyphs), fs, BRIGHT, mono=True, opacity=0.13))
        out.append("".join(col))
    return "".join(out)

def svg_doc(w, h, body, desc="", extra_defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img">'
            f'<desc>{esc(desc)}</desc><defs>{vignette()}{glow()}{dots_pattern()}{extra_defs}</defs>'
            + rect(0, 0, w, h, fill=BG)
            + body
            + f'<rect width="{w}" height="{h}" fill="url(#vig)" x="0" y="0" rx="0"/>'
            + '</svg>')

def panel_bg(w, h, x=0, y=0, wv=None, hv=None):
    wv = w if wv is None else wv
    hv = h if hv is None else hv
    return (rect(x, y, wv, hv, fill="url(#dots)", opacity=0.9)
            + rain(w, h, n_cols=30, seed=hash(wv) % 999))

# ------------------------------------------------------------- glyphs ------
def skull(cx, cy, s=1.0, opacity=1.0):
    """CoD-Ghost-style skull balaclava emblem."""
    body = (
        f'<circle cx="0" cy="0" r="150" fill="url(#glow)"/>'
        f'<circle cx="0" cy="0" r="104" fill="none" stroke="{RED}" stroke-width="2" opacity="0.35"/>'
        f'<circle cx="0" cy="0" r="117" fill="none" stroke="{RED}" stroke-width="1" opacity="0.18"/>'
        # skull plate
        f'<ellipse cx="0" cy="-24" rx="66" ry="58" fill="#E8EDF4"/>'
        f'<rect x="-36" y="6" width="72" height="58" rx="20" fill="#E8EDF4"/>'
        # slanted eye sockets (angry, Ghost-style)
        f'<path d="M -46 -30 L -14 -18 L -18 -2 L -44 -12 Z" fill="{BG}"/>'
        f'<path d="M 46 -30 L 14 -18 L 18 -2 L 44 -12 Z" fill="{BG}"/>'
        # nose
        f'<path d="M 0 -8 L 9 12 L -9 12 Z" fill="{BG}"/>'
        # teeth grid
        + "".join(line(dx, 26, dx, 62, stroke=BG, sw=4) for dx in (-24, -12, 0, 12, 24))
        + line(-36, 44, 36, 44, stroke=BG, sw=4)
        # red brow slit accents
        + line(-58, -52, -22, -44, stroke=RED, sw=3, opacity=0.9)
        + line(58, -52, 22, -44, stroke=RED, sw=3, opacity=0.9)
    )
    return f'<g transform="translate({cx},{cy}) scale({s})" opacity="{opacity}">{body}</g>'

def mirror_glyph(cx, cy, s=1.0, opacity=1.0):
    body = (
        f'<circle cx="0" cy="0" r="150" fill="url(#glow)"/>'
        f'<ellipse cx="0" cy="0" rx="74" ry="96" fill="none" stroke="{BRIGHT}" stroke-width="3" opacity="0.5"/>'
        # solid diamond above the "mirror line"
        f'<path d="M 0 -66 L 30 -12 L 0 44 L -30 -12 Z" fill="{RED}" opacity="0.92"/>'
        # mirrored, hollow echo below
        f'<path d="M 0 66 L 30 12 L 0 -44 L -30 12 Z" fill="none" stroke="{BRIGHT}" '
        f'stroke-width="2.5" stroke-dasharray="7 7" opacity="0.55"/>'
        + line(-92, 0, 92, 0, stroke=TEXT, sw=1.5, opacity=0.35)
    )
    return f'<g transform="translate({cx},{cy}) scale({s})" opacity="{opacity}">{body}</g>'

def crosshair_glyph(cx, cy, s=1.0, opacity=1.0):
    ticks = "".join(
        f'<line x1="{dx1}" y1="{dy1}" x2="{dx2}" y2="{dy2}" stroke="{RED}" stroke-width="4"/>'
        for dx1, dy1, dx2, dy2 in ((0, -84, 0, -52), (0, 52, 0, 84), (-84, 0, -52, 0), (52, 0, 84, 0)))
    body = (
        f'<circle cx="0" cy="0" r="150" fill="url(#glow)"/>'
        f'<circle cx="0" cy="0" r="62" fill="none" stroke="{BRIGHT}" stroke-width="3" opacity="0.55"/>'
        f'<circle cx="0" cy="0" r="40" fill="none" stroke="{RED}" stroke-width="2" opacity="0.5"/>'
        f'<circle cx="0" cy="0" r="7" fill="{RED}"/>'
        + ticks
        + f'<circle cx="0" cy="0" r="88" fill="none" stroke="{RED}" stroke-width="1.5" opacity="0.25"/>'
    )
    return f'<g transform="translate({cx},{cy}) scale({s})" opacity="{opacity}">{body}</g>'

def omega(cx, cy, size, opacity=0.08, fill=TEXT):
    return t(cx, cy, "Ω", size, fill, mono=True, anchor="middle", opacity=opacity)

# --------------------------------------------------------------- assets ----
def hero(out):
    h = 470
    b = panel_bg(W, h)
    b += f'<ellipse cx="1010" cy="215" rx="330" ry="280" fill="url(#glow)"/>'
    b += omega(1015, 330, 300, 0.06)
    b += skull(1010, 215, 1.05)
    b += stamp(1052, 54, "TOP SECRET", rot=-6)
    b += t(1052, 100, "// CLASSIFIED", 12, MUTED, mono=True, anchor="middle", ls=2)

    x = 64
    b += t(x, 74, "root@team-dexter:~$ ./initialize --operator vaibhavthk", 14, MUTED, mono=True)
    b += t(x, 100, "[OK] GHOST PROTOCOL ONLINE — 23 AGENTS ON STANDBY", 14, GREEN, mono=True)
    b += t(x, 178, "VAIBHAV PRATAP SINGH", 55, TEXT, weight="bold", ls=1)
    b += t(x, 216, "OFFENSIVE SECURITY  //  AI-DRIVEN RED TEAMING  //  CTF OPERATOR",
            16.5, BRIGHT, mono=True, ls=1.5)
    b += line(x, 244, x + 660, 244, stroke=BORDER, sw=1)

    chips_row1 = [("EX-I4C · MHA · GOVT. OF INDIA", GOLD), ("RANK 1 — IIT JODHPUR CTF", RED)]
    chips_row2 = [("FOUNDER & LEAD — TEAM DEXTER", BLUE), ("TRYHACKME TOP 35% GLOBAL", GREEN)]
    cx0 = x
    for label, color in chips_row1:
        s, cw = chip(cx0, 276, label, color)
        b += s
        cx0 += cw + 14
    cx0 = x
    for label, color in chips_row2:
        s, cw = chip(cx0, 312, label, color)
        b += s
        cx0 += cw + 14

    b += t(x, 372, "I break into systems before criminals do.", 19, TEXT)
    b += t(x, 398, "Ex-Government cybercrime unit. National CTF champion. Builder of autonomous red teams.",
           14, MUTED, mono=True)

    ticker = ("KNOWN AFFILIATIONS // DEXTER · MR. ROBOT · GOD OF WAR · BREAKING BAD · DARK · "
              "THE LAST OF US · COD:MODERN WARFARE · THE BOYS · SUITS")
    b += line(0, 424, W, 424, stroke=BORDER, sw=1)
    b += t(W / 2, 449, ticker, 12.5, MUTED, mono=True, anchor="middle", ls=1)
    open(f"{out}/hero-banner.svg", "w").write(
        svg_doc(W, h, b, "Vaibhav Pratap Singh — offensive security operator, AI-driven red teaming, CTF champion, ex-I4C Ministry of Home Affairs. Team Dexter founder."))

TITLES = [
    ("01", "TARGET DOSSIER",        "FILE NO. VPS-3107 // CLEARANCE: LEVEL-5"),
    ("02", "THE DARK PASSENGER",    "CODENAME: DEXTER // STATUS: PERMANENTLY AWAKE"),
    ("03", "OPERATION LOG",         "EVERY OPERATION DEBRIEFED. NOTHING REDACTED. ALMOST."),
    ("04", "KILL FEED",             "6+ NATIONAL EVENTS // ALL CONFIRMED"),
    ("05", "THE ARSENAL",           "3 PRODUCTION-GRADE SYSTEMS // 0 TOYS"),
    ("06", "WEAPONS CACHE",         "DON'T BE SORRY. BE BETTER."),
    ("07", "THE LAB REPORT",        "CHEMISTRY, SORRY — CODE. PURITY: 99.1%"),
    ("08", "CREDENTIALS & CLEARANCE", "VERIFIED & PENDING // NO FAKE BADGES"),
    ("09", "RULES OF ENGAGEMENT",   "THE DOCTRINE I FIGHT BY"),
    ("10", "OPEN A SECURE CHANNEL", "SIGNALS MONITORED 24/7 // PGP ON REQUEST"),
]

def titles(out):
    h = 88
    for num, name, note in TITLES:
        b = rect(0, 0, W, h, fill=PANEL, opacity=0.66)
        b += rect(48, 20, 52, 46, fill=RED, rx=4, opacity=0.96)
        b += t(74, 52, num, 23, "#FFFFFF", mono=True, weight="bold", anchor="middle")
        b += t(120, 53, name, 29, TEXT, weight="bold", ls=2.5)
        b += t(1232, 50, note, 13, MUTED, mono=True, anchor="end")
        b += (f'<defs><linearGradient id="rule{num}" x1="0" y1="0" x2="1" y2="0">'
              f'<stop offset="0%" stop-color="{RED}"/><stop offset="100%" stop-color="{RED}" stop-opacity="0"/>'
              f'</linearGradient></defs>')
        b += rect(48, 78, 1184, 2.5, fill=f"url(#rule{num})", rx=1)
        b += t(1232, 70, "// TEAM DEXTER", 11, DIM, mono=True, anchor="end")
        slug = name.lower().replace(" & ", "-").replace(" ", "-").replace("---", "-")
        open(f"{out}/title-{num}-{slug}.svg", "w").write(
            svg_doc(W, h, b, f"Section {num} — {name}"))

def dossier(out):
    h = 450
    b = panel_bg(W, h, wv=W, hv=h)
    b += rect(48, 34, 1184, 384, fill=PANEL, rx=10, stroke=BORDER, sw=1)
    b += brackets(48, 34, 1184, 384)
    b += t(74, 66, "THREAT ASSESSMENT REPORT", 17, BRIGHT, mono=True, weight="bold", ls=3)
    b += t(1206, 66, "REF: I4C/2026/CLASSIFIED", 12.5, MUTED, mono=True, anchor="end")
    b += line(74, 82, 1206, 82, stroke=BORDER, sw=1)

    rows = [
        ("SUBJECT",       "VAIBHAV PRATAP SINGH", None),
        ("CODENAMES",     "vaibhavthk  ·  DIGITALHACK  ·  \u201CTEAM DEXTER\u201D", None),
        ("CLASSIFICATION", "OFFENSIVE SECURITY OPERATOR // AI-DRIVEN RED TEAMING", None),
        ("THREAT LEVEL",  None, "bars"),
        ("CURRENT STATUS", "ACTIVE — B.TECH CSE '28 · GLA UNIVERSITY, MATHURA (27.49°N, 77.67°E)", None),
        ("FIELD RECORD",  "EX-I4C — INDIAN CYBER CRIME COORDINATION CENTRE (MHA), GOVT. OF INDIA", None),
        ("KNOWN WEAKNESSES", None, "redacted"),
        ("DISPOSITION",   "\u201CEVERYONE HAS A DARK PASSENGER. MINE SHIPS PRODUCTION CODE.\u201D", None),
    ]
    y = 118
    for label, value, special in rows:
        b += t(340, y, label, 14, MUTED, mono=True, anchor="end", ls=1.5)
        if special == "bars":
            for i in range(5):
                b += rect(370 + i * 34, y - 14, 26, 18, fill=RED if i < 4 else BRIGHT, rx=3)
            b += t(556, y, "CRITICAL — CONFIRMED AT IIT JODHPUR (1 OF 300+)", 15.5, GOLD, mono=True)
        elif special == "redacted":
            b += redacted(370, y - 14, 300)
            b += t(686, y, "— ALLEGEDLY: COFFEE, SLEEP, FLAG{...}", 15.5, DIM, mono=True)
        else:
            b += t(370, y, value, 15.5, TEXT, mono=True)
        y += 36
    b += line(74, 386, 1206, 386, stroke=BORDER, sw=1)
    b += t(74, 408, "IF YOU ARE READING THIS, THE SUBJECT ALREADY KNOWS.", 12, MUTED, mono=True, ls=1)
    b += stamp(1058, 122, "EYES ONLY", rot=-5, size=15)
    open(f"{out}/dossier.svg", "w").write(
        svg_doc(W, h, b, "Classified threat assessment: subject Vaibhav Pratap Singh, critical threat level, ex-I4C field record."))

def killfeed(out):
    h = 356
    b = panel_bg(W, h)
    b += rect(48, 30, 1184, 300, fill=PANEL, rx=10, stroke=BORDER, sw=1)
    b += brackets(48, 30, 1184, 300)
    b += t(74, 62, "MATCH REPORT — NATIONAL CTF LADDER · 2026 SEASON", 15, BRIGHT,
           mono=True, weight="bold", ls=2)
    b += t(1206, 62, "ALL EVENTS LED AS TEAM DEXTER", 12.5, MUTED, mono=True, anchor="end")
    b += line(74, 78, 1206, 78, stroke=BORDER, sw=1)

    rows = [
        ("IIT JODHPUR CTF — NATIONAL",             "RANK 1 / 300+", "HEADSHOT",      GOLD),
        ("SURGE CTF — BML MUNJAL UNIVERSITY",      "RANK 3",        "ELIMINATED",    BRIGHT),
        ("ROOTACCESS \u2018REVELATION 5.0\u2019 — IEST SHIBPUR", "RANK 11",       "CONFIRMED KILL", BRIGHT),
        ("UNI6CTF 1.0",                            "RANK 29",       "IN THE BOX",    MUTED),
        ("IIIT LUCKNOW CTF",                       "RANK 34 / 300+","IN THE BOX",    MUTED),
        ("HACKZERO '26",                           "RANK 41",       "IN THE BOX",    MUTED),
    ]
    y = 112
    for event, rank, status, color in rows:
        b += t(88, y, event, 15, TEXT, mono=True)
        event_end = 88 + tw(event, 15, mono=True)
        rank_x = 880
        dots_n = max(3, int((rank_x - 12 - event_end) / (15 * CHAR_W)))
        b += t(event_end, y, "." * dots_n, 15, DIM, mono=True)
        b += t(rank_x, y, rank, 15, color, mono=True, weight="bold")
        b += t(1194, y, f"[ {status} ]", 14, color, mono=True, anchor="end")
        y += 36
    b += line(74, 300, 1206, 300, stroke=BORDER, sw=1)
    b += t(74, 320, "ATTACK-CHAIN WRITEUPS PUBLISHED:", 12.5, MUTED, mono=True, ls=1)
    b += t(420, 320, "github.com/vaibhavthk/dexter-writeups", 13.5, GREEN, mono=True)
    open(f"{out}/kill-feed.svg", "w").write(
        svg_doc(W, h, b, "CTF kill feed: Rank 1 of 300+ at IIT Jodhpur CTF, Rank 3 SURGE CTF, Rank 11 RootAccess Revelation 5.0, led as Team Dexter."))

def project_card(out, idx, tag, title, sub, chips, lines, footer, glyph, fname, desc):
    h = 330
    b = panel_bg(W, h)
    b += rect(48, 30, 1184, 272, fill=PANEL, rx=10, stroke=BORDER, sw=1)
    b += brackets(48, 30, 1184, 272)
    b += rect(48, 30, 6, 272, fill=RED, rx=3)
    b += glyph(1042, 168, 0.62, 0.9)
    b += t(78, 66, tag, 13, RED, mono=True, weight="bold", ls=2)
    b += t(78, 104, title, 30, TEXT, weight="bold", ls=1)
    b += t(78, 132, sub, 14, MUTED, mono=True)
    x = 78
    for label in chips:
        s, cw = chip(x, 152, label, RED)
        b += s
        x += cw + 12
    y = 208
    for ln in lines:
        b += t(78, y, "> " + ln, 13.5, TEXT, mono=True)
        y += 27
    b += line(74, 262, 1206, 262, stroke=BORDER, sw=1)
    b += t(78, 286, footer, 12.5, MUTED, mono=True, ls=1)
    b += t(1206, 286, BRAND, 11, DIM, mono=True, anchor="end")
    open(f"{out}/{fname}", "w").write(svg_doc(W, h, b, desc))

def projects(out):
    project_card(
        out, 1, "PROJECT 01 // GHOST PROTOCOL", "DEXTER AI PENTEST V2",
        "ELITE AUTONOMOUS RED TEAM PLATFORM — ONE COMMAND, THE ENTIRE KILL CHAIN",
        ["23 AI AGENTS", "120+ TOOLS", "41 OP TEMPLATES", "60-TEST SUITE"],
        ["GHOST PROTOCOL: silent autonomous mode — HUNT / ARENA / RAID / SIEGE triggers, zero manual intervention",
         "50+ lab engagements across 6 attack categories · automatic CTF flag capture · MITRE ATT&CK correlation",
         "agents literally named Kratos, Ghost & Joel · SQLite memory · native MCP for Claude Desktop, Cursor, VS Code"],
        "LANGGRAPH ORCHESTRATION · LRU+TTL CACHE · DOCKER · REAL EXECUTION ENGINE V2.1",
        skull, "project-dexter.svg",
        "Dexter AI Pentest V2: autonomous red team platform, 23 AI agents, 120+ tools, 41 operation templates, Ghost Protocol.")
    project_card(
        out, 2, "PROJECT 02 // THE OTHER SIDE", "GHOSTMIRROR",
        "AI-POWERED ACTIVE DECEPTION MIDDLEWARE — \u201CTHE BEST DEFENSE IS NOT A WALL. IT'S A MAZE.\u201D",
        ["92% DETECTION", "0 FALSE POSITIVES", "100+ SCENARIOS"],
        ["attackers breach a wall and find a mirror: a fake backend world built to waste their time",
         "WRAITH threat engine — IP reputation 25% · anomaly detection 35% · behavioral analysis 40%",
         "honeytokens (/.env, /backup.sql, /admin) → real-time MITRE-mapped SOC alerts · Next.js 14 dashboard"],
        "FASTAPI · GOOGLE GEMINI · SQLITE · NEXT.JS 14 · DOCKER — ONE-COMMAND BOOT",
        mirror_glyph, "project-ghostmirror.svg",
        "GHOSTMIRROR: active deception middleware, WRAITH threat scoring, 92% detection, zero false positives, honeytokens, SOC dashboard.")
    project_card(
        out, 3, "PROJECT 03 // THE KILL KIT", "DEXTERHIDE — TACTICAL CYBER ARSENAL",
        "38+ BROWSER-NATIVE TOOLS — RECON TO CRYPTO. NO INSTALL. NO TRACE.",
        ["38+ TOOLS", "100% CLIENT-SIDE", "DEPLOYED LIVE"],
        ["recon · DNS lookups · threat intel · CVE search · Google dorking · hashing · encoding · crypto/CTF",
         "built out of pure rage at alt-tab disorder — everything runs client-side for speed & privacy",
         "battle-tested across 6+ national CTFs — including the RANK 1 assault at IIT Jodhpur"],
        "LIVE AT DEXTERHIDE.VERCEL.APP — OPEN TAB. GO TO WORK.",
        crosshair_glyph, "project-dexterhide.svg",
        "DexterHide: 38+ browser-based security tools, fully client-side, deployed at dexterhide.vercel.app.")

def arsenal(out):
    h = 430
    b = panel_bg(W, h)
    b += rect(48, 30, 1184, 370, fill=PANEL, rx=10, stroke=BORDER, sw=1)
    b += brackets(48, 30, 1184, 370)
    cols = [
        ("OFFENSIVE OPS", ["WEB APP PENTESTING", "NETWORK EXPLOITATION",
                           "PRIVILEGE ESCALATION", "OSINT", "RED TEAMING",
                           "AUTONOMOUS ORCHESTRATION"]),
        ("AI // LLM WARFARE", ["LANGGRAPH ORCHESTRATION", "MCP PROTOCOL",
                               "LLM TOOL-CALLING", "MITRE ATT&CK CORRELATION",
                               "THREAT SCORING", "AGENT SWARMS"]),
        ("LANGUAGES // FRAMEWORKS", ["PYTHON · BASH · JAVA", "FASTAPI · NEXT.JS",
                                     "PRISMA · SQLITE", "DOCKER · LINUX CLI",
                                     "GIT · GITHUB ACTIONS", "STREAMLIT"]),
        ("FIELD TOOLS", ["NMAP · BURP SUITE", "METASPLOIT · SQLMAP",
                         "GOBUSTER · HYDRA · JOHN", "WIRESHARK · NUCLEI",
                         "RUSTSCAN · FFEROXBUSTER", "+ 110 MORE VIA DEXTER"]),
    ]
    col_w = 272
    for i, (head, items) in enumerate(cols):
        x = 86 + i * (col_w + 24)
        b += t(x, 72, head, 14, RED, mono=True, weight="bold", ls=1.5)
        b += line(x, 82, x + col_w - 20, 82, stroke=BORDER, sw=1)
        y = 108
        for it in items:
            b += f'<circle cx="{x + 6}" cy="{y - 4}" r="2.5" fill="{BRIGHT}"/>'
            b += t(x + 18, y, it, 13.5, TEXT, mono=True)
            y += 31
    b += rect(48, 322, 1184, 78, fill=PANEL2, rx=8, stroke=BORDER, sw=1)
    b += t(78, 352, "TRAINING GROUNDS", 13, GOLD, mono=True, weight="bold", ls=2)
    b += t(78, 382, "TRYHACKME — TOP 35% GLOBAL · 50+ ROOMS · @DIGITALHACK", 14, TEXT, mono=True)
    b += t(1206, 352, "\u201CDON'T BE SORRY. BE BETTER.\u201D", 15, GOLD, mono=True, anchor="end")
    b += t(1206, 382, "— KRATOS, GOD OF WAR", 12, MUTED, mono=True, anchor="end")
    open(f"{out}/arsenal.svg", "w").write(
        svg_doc(W, h, b, "Weapons cache: offensive security, AI and LLM warfare, languages and frameworks, field tools, TryHackMe top 35%."))

def certs(out):
    h = 300
    b = panel_bg(W, h)
    b += rect(48, 30, 1184, 240, fill=PANEL, rx=10, stroke=BORDER, sw=1)
    b += brackets(48, 30, 1184, 240)
    b += t(78, 66, "VERIFIED", 14, GREEN, mono=True, weight="bold", ls=2)
    verified = [
        ("COWA",   "CERTIFIED OFFENSIVE WEB APP SECURITY"),
        ("CRTOM",  "RED TEAM OPERATIONS MANAGER"),
        ("DSPM",   "DATA SECURITY POSTURE MANAGEMENT"),
        ("CNMP+",  "NMAP RECON & EXPLOIT DISCOVERY"),
    ]
    y = 100
    for tag, name in verified:
        b += rect(78, y - 16, 96, 24, fill=PANEL2, rx=5, stroke=GREEN, sw=1)
        b += t(126, y, tag, 13, GREEN, mono=True, weight="bold", anchor="middle")
        b += t(192, y, name, 14, TEXT, mono=True)
        y += 40
    b += line(724, 60, 724, 250, stroke=BORDER, sw=1)
    b += t(754, 66, "CLEARANCE PENDING", 14, GOLD, mono=True, weight="bold", ls=2)
    pending = [
        ("MSAC+",  "RED TEAMING — EXPLOIT DEV: ASM & C"),
        ("OCFI",   "DFIR — DIGITAL FORENSICS & IR"),
    ]
    y = 100
    for tag, name in pending:
        b += rect(754, y - 16, 96, 24, fill=PANEL2, rx=5, stroke=GOLD, sw=1)
        b += t(802, y, tag, 13, GOLD, mono=True, weight="bold", anchor="middle")
        b += t(868, y, name, 12.5, TEXT, mono=True)
        y += 40
    b += t(754, 196, "PLUS: 3 PRODUCTION AI-SECURITY SYSTEMS SHIPPED", 13, MUTED, mono=True)
    b += t(754, 224, "BEFORE THE FIRST UNIVERSITY EXAM SEASON ENDED.", 13, MUTED, mono=True)
    b += t(1206, 276, BRAND, 11, DIM, mono=True, anchor="end")
    open(f"{out}/certs.svg", "w").write(
        svg_doc(W, h, b, "Credentials: COWA, CRTOM, DSPM, CNMP+ verified; MSAC+ and OCFI in progress."))

def footer(out):
    h = 240
    b = panel_bg(W, h)
    b += omega(640, 96, 340, 0.05)
    b += skull(640, 100, 0.42, 0.95)
    b += t(640, 178, "GOODBYE, FRIEND.", 34, TEXT, mono=True, weight="bold", anchor="middle", ls=6)
    b += t(640, 206, "SIC MUNDUS CREATUS EST — THE LOOP NEVER ENDS. THE DARK PASSENGER NEVER STOPS SHIPPING.",
           12.5, MUTED, mono=True, anchor="middle", ls=1)
    b += t(640, 230, "© 2026 TEAM DEXTER · MATHURA // NEW DELHI · THIS PROFILE REGENERATES DAILY",
           11.5, DIM, mono=True, anchor="middle", ls=1)
    open(f"{out}/footer.svg", "w").write(
        svg_doc(W, h, b, "Footer: Goodbye friend. Sic mundus creatus est. Team Dexter 2026."))

def snake_placeholder(out):
    h = 230
    b = panel_bg(W, h)
    b += rect(48, 30, 1184, 170, fill=PANEL, rx=10, stroke=BORDER, sw=1)
    rnd = random.Random(42)
    for week in range(44):
        for day in range(7):
            r = rnd.random()
            if r < 0.30:
                lvl, op = "#10141C", 1
            elif r < 0.55:
                lvl, op = "#3D0A06", 1
            elif r < 0.75:
                lvl, op = "#7A0F06", 1
            elif r < 0.9:
                lvl, op = RED, 1
            else:
                lvl, op = BRIGHT, 1
            b += rect(90 + week * 16, 58 + day * 17, 12, 11, fill=lvl, rx=2, opacity=op)
    b += t(1206, 78, "THE SERPENT EATS MY COMMITS", 16, BRIGHT, mono=True, anchor="end", weight="bold")
    b += t(1206, 106, "DARK-STYLE TIME LOOP: EVERY DAY IT RESTARTS.", 13, MUTED, mono=True, anchor="end")
    b += t(1206, 132, "run workflow refresh-snake to summon it", 13, GREEN, mono=True, anchor="end")
    b += t(74, 224, "CONTRIBUTION GRID — LIVE FROM GITHUB ACTIONS, REGENERATED EVERY 24H", 11.5, DIM, mono=True, ls=1)
    open(f"{out}/contribution-snake.svg", "w").write(
        svg_doc(W, h, b, "Contribution snake placeholder until the GitHub Actions workflow regenerates it."))

# ------------------------------------------------------------------ main ---
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-o", "--out", default="assets")
    args = ap.parse_args()
    out = args.out
    os.makedirs(out, exist_ok=True)
    hero(out)
    titles(out)
    dossier(out)
    killfeed(out)
    projects(out)
    arsenal(out)
    certs(out)
    footer(out)
    snake_placeholder(out)
    import glob
    for f in sorted(glob.glob(f"{out}/*.svg")):
        print(f"  {os.path.getsize(f):>6} B  {os.path.basename(f)}")

if __name__ == "__main__":
    main()
