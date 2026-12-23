#!/usr/bin/env node
/**
 * DEXTER — "Blood Sweep" contribution heatmap.
 *
 * Renders the profile owner's REAL public GitHub contribution calendar
 * (last 52 weeks) as a dark evidence-locker panel. A scalpel blade sweeps
 * across the grid; as it passes the busiest days, the cell flashes bright
 * blood, takes an X slash, and a drop falls from it. Pure SMIL — no JS
 * needed where the SVG is embedded.
 *
 * Data source (in priority order):
 *   1. site/data/contributions.json  — snapshot written by fetch-contributions.mjs
 *   2. GH_TOKEN + GraphQL API        — exact counts
 *   3. Public contributions page     — no auth
 *
 * Env: GH_USERNAME (default vaibhavthk), GH_TOKEN (optional),
 *      OUTPUT_PATH (default assets/contribution-blade.svg),
 *      DATA_PATH   (default site/data/contributions.json)
 */

import fs from "node:fs";
import path from "node:path";

const LOGIN = process.env.GH_USERNAME || "vaibhavthk";
const TOKEN = process.env.GH_TOKEN || process.env.GITHUB_TOKEN;
const OUTPUT = process.env.OUTPUT_PATH || "assets/contribution-blade.svg";
const DATA_PATH = process.env.DATA_PATH || "site/data/contributions.json";

// ------------------------------------------------------------ geometry
const COLS = 52, ROWS = 7;
const CELL = 15, STEP = 19.4;
const GRID_X = 56, GRID_Y = 74;
const GRID_W = COLS * STEP;                       // 1008.8
const W = 1200;
const GRID_H = ROWS * STEP;                       // 135.8
const H = 380;
const BLADE_Y = GRID_Y + GRID_H + 26;             // blade travel line (~236)
const LOOP = 22;                                  // seconds per sweep
const MAX_TARGETS = 12;

// Dexter heat scale: near-black -> deep blood -> bright blood
const HEAT = ["#0B1016", "#3A0E1B", "#6E1530", "#A81E38", "#FF4D5E"];
const FLASH = "#FF6B7A";
const INK = "#07090D", INK2 = "#0B1016", BLOOD = "#C41E3A", BLOODD = "#571020";
const TEAL = "#1AA9A9", BONE = "#EAE4D6", MUTED = "#9AA4AE", FAINT = "#76828F";
const LINE = "rgba(234,228,214,.13)", LINE2 = "rgba(234,228,214,.07)";

const MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace";

// ------------------------------------------------------------ data
async function daysFromSnapshot() {
  const raw = JSON.parse(fs.readFileSync(DATA_PATH, "utf8"));
  if (!raw.days || raw.days.length < 300) throw new Error("snapshot too short");
  return raw.days.map(d => ({ date: d.date, count: d.count, level: d.level }));
}

async function daysFromGraphQL() {
  const query = `query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount contributionLevel}}}}}}`;
  const res = await fetch("https://api.github.com/graphql", {
    method: "POST",
    headers: { Authorization: `bearer ${TOKEN}`, "Content-Type": "application/json" },
    body: JSON.stringify({ query, variables: { login: LOGIN } }),
  });
  if (!res.ok) throw new Error(`GraphQL ${res.status}`);
  const json = await res.json();
  if (json.errors) throw new Error(JSON.stringify(json.errors));
  const levels = { NONE: 0, FIRST_QUARTILE: 1, SECOND_QUARTILE: 2, THIRD_QUARTILE: 3, FOURTH_QUARTILE: 4 };
  return json.data.user.contributionsCollection.contributionCalendar.weeks
    .flatMap(w => w.contributionDays.map(d => ({ date: d.date, count: d.contributionCount, level: levels[d.contributionLevel] ?? 0 })));
}

async function daysFromPublicPage() {
  const res = await fetch(`https://github.com/users/${LOGIN}/contributions`, {
    headers: { "User-Agent": "dexter-blade-heatmap" },
  });
  if (!res.ok) throw new Error(`Calendar ${res.status}`);
  const html = await res.text();
  const counts = new Map();
  for (const m of html.matchAll(/<tool-tip[^>]*\bfor="([^"]+)"[^>]*>([^<]*)</g)) {
    const n = m[2].trim().match(/^(\d+)\s+contribution/);
    counts.set(m[1], n ? Number(n[1]) : 0);
  }
  const days = [];
  for (const m of html.matchAll(/<td[^>]*class="ContributionCalendar-day"[^>]*>/g)) {
    const tag = m[0];
    const date = tag.match(/data-date="([^"]+)"/)?.[1];
    const id = tag.match(/\bid="([^"]+)"/)?.[1];
    const level = Number(tag.match(/data-level="(\d)"/)?.[1] ?? 0);
    if (date) days.push({ date, count: counts.get(id) ?? 0, level });
  }
  if (days.length < 300) throw new Error(`only parsed ${days.length} days`);
  return days.sort((a, b) => a.date.localeCompare(b.date));
}

async function loadDays() {
  for (const [name, fn] of [["snapshot", daysFromSnapshot],
                            ["GraphQL", daysFromGraphQL],
                            ["public calendar", daysFromPublicPage]]) {
    try {
      const days = await fn();
      console.log(`loaded ${days.length} days via ${name}`);
      return days;
    } catch (err) {
      console.warn(`${name} failed: ${err.message}`);
      if (name === "snapshot") continue;
      if (name === "GraphQL" && !TOKEN) continue;
      if (name === "public calendar") throw err;
    }
  }
  throw new Error("no data source available");
}

// ------------------------------------------------------------ stats
function stats(days) {
  const total = days.reduce((s, d) => s + d.count, 0);
  const active = days.filter(d => d.count > 0).length;
  let best = 0, cur = 0;
  for (const d of days) { cur = d.count > 0 ? cur + 1 : 0; best = Math.max(best, cur); }
  const busiest = days.reduce((a, b) => (b.count > a.count ? b : a), days[0]);
  const span = [days[0].date, days[days.length - 1].date];
  return { total, active, best, busiest, span };
}

// ------------------------------------------------------------ svg parts
const keyTimeForCol = (col, dir) => {
  const span = 0.46;
  const t = 0.02 + (col / (COLS - 1)) * span;
  return dir === "forward" ? t : 1 - t;
};
const fmt = n => Number(n.toFixed(4));

function buildGrid(days) {
  // right-align to COLS weeks, left-pad empties
  const recent = days.slice(-COLS * ROWS);
  const pad = COLS * ROWS - recent.length;
  const cells = Array.from({ length: pad }, (_, i) => ({ date: null, count: 0, level: 0 }))
    .concat(recent)
    .map((d, i) => ({
      ...d,
      col: Math.floor(i / ROWS),
      row: i % ROWS,
      x: GRID_X + Math.floor(i / ROWS) * STEP,
      y: GRID_Y + (i % ROWS) * STEP,
    }));

  const targets = [...cells]
    .filter(c => c.count > 0)
    .sort((a, b) => b.count - a.count)
    .slice(0, MAX_TARGETS)
    .sort((a, b) => a.col - b.col || a.row - b.row);
  return { cells, targets };
}

function cellsSvg(cells, targets) {
  const tk = new Set(targets.map(t => `${t.col}-${t.row}`));
  let svg = "";
  for (const c of cells) {
    const fill = HEAT[c.level] || HEAT[0];
    if (!tk.has(`${c.col}-${c.row}`)) {
      svg += `<rect x="${c.x.toFixed(1)}" y="${c.y.toFixed(1)}" width="${CELL}" height="${CELL}" rx="3" fill="${fill}"/>\n`;
      continue;
    }
    const t1 = Math.min(keyTimeForCol(c.col, "forward"), keyTimeForCol(c.col, "backward"));
    const t2 = Math.max(keyTimeForCol(c.col, "forward"), keyTimeForCol(c.col, "backward"));
    const dur = 0.006;
    svg += `<rect x="${c.x.toFixed(1)}" y="${c.y.toFixed(1)}" width="${CELL}" height="${CELL}" rx="3" fill="${fill}">` +
      `<animate attributeName="fill" dur="${LOOP}s" repeatCount="indefinite" ` +
      `keyTimes="0;${fmt(t1)};${fmt(t1 + dur)};${fmt(t2)};${fmt(t2 + dur)};1" ` +
      `values="${fill};${fill};${FLASH};${fill};${FLASH};${fill}"/></rect>\n`;
  }
  return svg;
}

function slashesSvg(targets) {
  // X-slash over each target cell the moment the blade passes (both directions)
  let svg = "";
  const dur = 0.008;
  for (const c of targets) {
    const t1 = Math.min(keyTimeForCol(c.col, "forward"), keyTimeForCol(c.col, "backward"));
    const t2 = Math.max(keyTimeForCol(c.col, "forward"), keyTimeForCol(c.col, "backward"));
    const cx = c.x + CELL / 2, cy = c.y + CELL / 2;
    svg += `<path d="M ${cx - 7} ${cy - 7} L ${cx + 7} ${cy + 7} M ${cx + 7} ${cy - 7} L ${cx - 7} ${cy + 7}" ` +
      `stroke="${FLASH}" stroke-width="1.6" stroke-linecap="round" opacity="0">` +
      `<animate attributeName="opacity" dur="${LOOP}s" repeatCount="indefinite" ` +
      `keyTimes="0;${fmt(t1)};${fmt(t1 + dur)};${fmt(t2)};${fmt(t2 + dur)};1" values="0;0;1;0;1;0"/></path>\n`;
  }
  return svg;
}

function dripsSvg(targets) {
  // a blood drop falls from each slashed cell
  let svg = "";
  for (const c of targets) {
    const t = keyTimeForCol(c.col, "forward");
    const fall = 0.05;
    const cx = fmt(c.x + CELL / 2), cy = fmt(c.y + CELL / 2);
    svg += `<circle cx="${cx}" cy="${cy}" r="2.6" fill="${BLOOD}" opacity="0">` +
      `<animate attributeName="cy" dur="${LOOP}s" repeatCount="indefinite" ` +
      `keyTimes="0;${fmt(t)};${fmt(t + fall)};1" values="${cy};${cy};${cy + 26};${cy + 26}"/>` +
      `<animate attributeName="opacity" dur="${LOOP}s" repeatCount="indefinite" ` +
      `keyTimes="0;${fmt(t)};${fmt(t + fall)};1" values="0;1;0;0"/></circle>\n`;
  }
  return svg;
}

function bladeSvg() {
  // pendulum blade sweeping the rail — steel leaf blade hanging point-down
  // from a crossguard + handle that rides the travel line
  const x0 = GRID_X + 6, x1 = GRID_X + GRID_W - 6;
  return `<g>
  <g>
    <animateTransform attributeName="transform" attributeType="XML" type="translate"
      additive="sum" values="0 0; 0 -5; 0 0; 0 5; 0 0" dur="3.4s" repeatCount="indefinite"/>
    <rect x="-6.5" y="-30" width="13" height="24" rx="4" fill="#1A2530" stroke="#0B1016" stroke-width="1"/>
    <circle cx="0" cy="-18" r="2.2" fill="${BLOOD}"/>
    <rect x="-15" y="-7" width="30" height="6" rx="3" fill="#2A3A46" stroke="#0B1016" stroke-width="1"/>
    <polygon points="0,52 -8.5,6 -6,-7 6,-7 8.5,6" fill="url(#bl-steel)" stroke="#0B1016" stroke-width="0.8"/>
    <polygon points="-1.6,44 -2.6,10 -1.2,0 0,0" fill="#FFFFFF" opacity=".35"/>
    <line x1="0" y1="2" x2="0" y2="46" stroke="#5F6B76" stroke-width=".8" opacity=".6"/>
    <circle cx="0" cy="50" r="1.4" fill="${FLASH}"/>
  </g>
  <animateTransform attributeName="transform" attributeType="XML" type="translate"
    dur="${LOOP}s" repeatCount="indefinite" keyTimes="0;0.5;1"
    values="${x0},${BLADE_Y};${x1},${BLADE_Y};${x0},${BLADE_Y}"/>
</g>
<g opacity=".35">
  <rect x="${GRID_X}" y="${BLADE_Y - 1}" width="${GRID_W}" height="1" fill="${LINE}"/>
</g>`;
}

function trailSvg() {
  // faint blood trail under the blade path
  const x0 = GRID_X + 6, x1 = GRID_X + GRID_W - 6;
  return `<rect x="${x0}" y="${BLADE_Y - 1}" width="${x1 - x0}" height="2" rx="1" fill="${BLOOD}" opacity=".12">
  <animate attributeName="opacity" dur="${LOOP}s" repeatCount="indefinite"
    keyTimes="0;.25;.5;.75;1" values=".02;.16;.02;.16;.02"/>
</rect>`;
}

function stars() {
  const pts = [[40, 40], [600, 34], [1160, 46], [300, 300], [900, 306], [80, 170], [1130, 150]];
  return pts.map(([x, y], i) =>
    `<circle cx="${x}" cy="${y}" r="1.1" fill="#8B96A0"><animate attributeName="opacity" values="0.15;0.8;0.15" dur="${2 + i * 0.4}s" repeatCount="indefinite"/></circle>`
  ).join("\n");
}

function monthMarks(days) {
  // month tick labels along the top of the grid
  const marks = [];
  let lastMonth = null;
  const recent = days.slice(-COLS * ROWS);
  const pad = COLS * ROWS - recent.length;
  recent.forEach((d, i) => {
    const col = Math.floor((i + pad) / ROWS);
    const m = d.date?.slice(0, 7);
    if (m && m !== lastMonth) {
      lastMonth = m;
      const label = new Date(d.date).toLocaleString("en", { month: "short" }).toUpperCase();
      marks.push(`<text x="${(GRID_X + col * STEP).toFixed(1)}" y="${GRID_Y - 12}" font-size="9" letter-spacing="1.5" fill="${FAINT}">${label}</text>`);
    }
  });
  return marks.join("\n");
}

function buildSvg(days) {
  const { cells, targets } = buildGrid(days);
  const s = stats(days);
  const bd = new Date(s.busiest.date);

  const statRow = [
    ["TOTAL COMMITS", String(s.total)],
    ["ACTIVE DAYS", `${s.active} / ${days.length}`],
    ["LONGEST STREAK", `${s.best} DAYS`],
    ["BUSIEST DAY", `${s.busiest.count} — ${bd.toLocaleString("en", { month: "short" }).toUpperCase()} ${bd.getDate()}`],
  ].map(([k, v], i) =>
    `<g><text x="${56 + i * 272}" y="342" font-size="10" letter-spacing="2" fill="${FAINT}">${k}</text>` +
    `<text x="${56 + i * 272}" y="360" font-size="15" letter-spacing="1" fill="${i === 3 ? BLOOD : BONE}">${v}</text></g>`
  ).join("\n");

  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img" aria-label="Evidence locker: ${s.total} public GitHub contributions across ${days.length} days, ${s.active} active days, longest streak ${s.best} days, busiest day ${s.busiest.count} commits. A blade sweeps the grid and marks the busiest days in blood.">
<defs>
  <linearGradient id="bl-bg" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="${INK}"/><stop offset="1" stop-color="${INK2}"/>
  </linearGradient>
  <radialGradient id="bl-moon" cx="84%" cy="0%" r="45%">
    <stop offset="0" stop-color="${BLOODD}" stop-opacity=".4"/><stop offset="1" stop-color="${BLOODD}" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="bl-steel" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#8E99A2"/><stop offset=".45" stop-color="#DDE5EA"/>
    <stop offset=".6" stop-color="#F4F8FA"/><stop offset="1" stop-color="#77828C"/>
  </linearGradient>
  <clipPath id="bl-clip"><rect width="${W}" height="${H}" rx="18"/></clipPath>
</defs>
<style>
  .bl-mono { font-family: ${MONO}; }
  @media (prefers-reduced-motion: reduce) {
    * { animation: none !important; }
  }
</style>
<g clip-path="url(#bl-clip)">
  <rect width="${W}" height="${H}" fill="url(#bl-bg)"/>
  <rect width="${W}" height="${H}" fill="url(#bl-moon)"/>
  ${stars()}
  <rect x="14" y="14" width="${W - 28}" height="${H - 28}" rx="12" fill="none" stroke="${LINE}" stroke-width="1"/>
  <text class="bl-mono" x="56" y="44" font-size="12" letter-spacing="3.5" fill="${TEAL}">EVIDENCE LOCKER — <tspan fill="${BLOOD}">PUBLIC COMMIT ACTIVITY</tspan></text>
  <text class="bl-mono" x="1144" y="44" font-size="10" letter-spacing="2" fill="${FAINT}" text-anchor="end">${s.span[0]} → ${s.span[1]} · GITHUB.COM/${LOGIN.toUpperCase()}</text>
  <rect x="56" y="54" width="1088" height="1" fill="${LINE2}"/>
  ${monthMarks(days)}
  ${cellsSvg(cells, targets)}
  ${slashesSvg(targets)}
  ${dripsSvg(targets)}
  ${trailSvg()}
  ${bladeSvg()}
  <rect x="56" y="318" width="1088" height="1" fill="${LINE2}"/>
  ${statRow}
</g>
</svg>
`;
}

async function main() {
  const days = await loadDays();
  const svg = buildSvg(days);
  const out = path.resolve(OUTPUT);
  fs.mkdirSync(path.dirname(out), { recursive: true });
  fs.writeFileSync(out, svg, "utf8");
  console.log(`wrote ${out} (${(svg.length / 1024).toFixed(1)} KB)`);
}

main().catch(err => { console.error(err); process.exit(1); });
