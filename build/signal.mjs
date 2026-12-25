// Draws assets/signal.svg and signal-mobile.svg: the last year of public contributions, one bar a week, as a waveform.
// Runs once a day in .github/workflows/signal.yml. No dependencies: node build/signal.mjs
import { readFileSync, writeFileSync } from "node:fs";

const USER = "eLzjie";
const at = (p) => new URL(p, import.meta.url);
const { sans, mono } = JSON.parse(readFileSync(at("glyphs.json"), "utf8"));
const NIGHT = "#07060b", INK = "#f2f0f8", INK2 = "#aba6bb", INK3 = "#847e96", SIGNAL = "#9d5cff";

export function parse(html) {
  const dates = new Map([...html.matchAll(/data-date="([\d-]+)"[^>]*id="([^"]+)"/g)].map((m) => [m[2], m[1]]));
  const days = [...html.matchAll(/<tool-tip[^>]*for="([^"]+)"[^>]*>\s*(No|[\d,]+) contributions?/g)]
    .filter((m) => dates.has(m[1]))
    .map((m) => ({ date: dates.get(m[1]), count: m[2] === "No" ? 0 : Number(m[2].replace(/,/g, "")) }))
    .sort((a, b) => a.date.localeCompare(b.date));
  if (days.length < 360) throw new Error(`Only ${days.length} days found: GitHub changed its page, so the old graph stays.`);
  return days;
}

const type = (set, s, x, y, size, fill, anchor = "start") => {
  const k = size / 100, w = [...s].reduce((a, c) => a + set[c][1] * k, 0);
  let cx = anchor === "end" ? x - w : anchor === "middle" ? x - w / 2 : x;
  return `<g fill="${fill}">${[...s].map((c) => { const g = c === " " ? "" : `<path transform="translate(${cx.toFixed(1)} ${y}) scale(${k})" d="${set[c][0]}"/>`; cx += set[c][1] * k; return g; }).join("")}</g>`;
};

const DESKTOP = { W: 1280, H: 300, M: 64, base: 62, mid: 168, tall: 66, bar: 12, big: 30, small: 24, tiny: 16, gap: 60 };
const PHONE = { W: 720, H: 340, M: 40, base: 78, mid: 200, tall: 76, bar: 7, big: 42, small: 29, tiny: 21, gap: 96 };

export function draw(days, today, { W, H, M, base, mid, tall, bar, big, small, tiny, gap } = DESKTOP) {
  const weeks = [];
  for (const d of days) {
    if (!weeks.length || new Date(d.date).getUTCDay() === 0) weeks.push({ date: d.date, count: 0 });
    weeks.at(-1).count += d.count;
  }
  const total = days.reduce((a, d) => a + d.count, 0), max = Math.max(...weeks.map((w) => w.count), 1);
  const step = (W - 2 * M - bar) / (weeks.length - 1);
  const month = (d) => new Date(d).toLocaleString("en-US", { month: "short", timeZone: "UTC" });
  let bars = "", labels = "", last = "", lastX = -99;
  weeks.forEach((w, i) => {
    const x = M + i * step, h = w.count ? 6 + tall * Math.sqrt(w.count / max) : 2;
    bars += `<rect class="b" style="animation-delay:${(i * 0.018).toFixed(2)}s" x="${x.toFixed(1)}" y="${(mid - h).toFixed(1)}" width="${bar}" height="${(h * 2).toFixed(1)}" rx="${bar / 2}" fill="${w.count ? SIGNAL : "#fff"}" opacity="${w.count ? (0.45 + 0.55 * (w.count / max)).toFixed(2) : 0.16}"/>`;
    const m = month(w.date);
    if (m !== last && x - lastX > gap && i < weeks.length - 2) { labels += type(mono, m, x, H - 24, tiny, INK3); lastX = x; }
    last = m;
  });
  const n = total.toLocaleString("en-US");
  const css = `.b{transform-origin:0 ${mid}px;animation:b .9s cubic-bezier(.22,1,.36,1) both}@keyframes b{from{transform:scaleY(.3)}}.s{animation:s 6s ease-in-out 1.6s infinite}@keyframes s{0%{transform:translateX(-260px)}60%,100%{transform:translateX(${W + 260}px)}}@media (prefers-reduced-motion:reduce){*{animation:none!important}}`;
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img" aria-labelledby="t"><title id="t">${n} contributions in the last year</title><defs><clipPath id="f"><rect width="${W}" height="${H}" rx="22"/></clipPath><clipPath id="w">${bars.replace(/ (class|style|fill|opacity)="[^"]*"/g, "")}</clipPath><linearGradient id="g"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".9"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs><style>${css}</style><g clip-path="url(#f)"><rect width="${W}" height="${H}" fill="${NIGHT}"/>${type(sans, n, M, base, big, INK)}${type(sans, "contributions in the last year", M + [...n].reduce((a, c) => a + (sans[c][1] * big) / 100, 0) + 12, base, small, INK2)}${W > 1000 ? type(mono, `updated ${today}`, W - M, base - 2, tiny, INK3, "end") : ""}${bars}<g clip-path="url(#w)"><rect class="s" x="-260" y="0" width="260" height="${H}" fill="url(#g)"/></g>${labels}</g><rect x=".5" y=".5" width="${W - 1}" height="${H - 1}" rx="22" fill="none" stroke="#fff" stroke-opacity=".1"/></svg>\n`;
}

if (process.argv[1] && import.meta.url.endsWith(process.argv[1].split(/[\\/]/).pop())) {
  const res = await fetch(`https://github.com/users/${USER}/contributions`, { headers: { "user-agent": "profile-signal" } });
  if (!res.ok) throw new Error(`GitHub answered ${res.status}`);
  const days = parse(await res.text());
  const today = new Date().toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric", timeZone: "Asia/Manila" });
  writeFileSync(at("../assets/signal.svg"), draw(days, today));
  writeFileSync(at("../assets/signal-mobile.svg"), draw(days, today, PHONE));
  console.log(`signal.svg: ${days.reduce((a, d) => a + d.count, 0)} contributions over ${days.length} days`);
}
