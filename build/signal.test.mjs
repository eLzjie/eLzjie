import assert from "node:assert/strict";
import test from "node:test";
import { draw, parse } from "./signal.mjs";

const day = (i) => new Date(Date.UTC(2026, 0, 1 + i)).toISOString().slice(0, 10);
const page = (n) => Array.from({ length: n }, (_, i) =>
  `<td data-date="${day(i)}" id="d-${i}" data-level="1"></td><tool-tip for="d-${i}">${i % 2 ? "1,002 contributions" : "No contributions"} on a day.</tool-tip>`).join("");

test("reads counts, with commas and with none", () => {
  const days = parse(page(365));
  assert.equal(days.length, 365);
  assert.deepEqual(days.slice(0, 2).map((d) => d.count), [0, 1002]);
});
test("refuses a page it can't read, so the old graph stays", () => assert.throws(() => parse("<html></html>"), /Only 0 days/));
test("draws one bar a week and the total", () => {
  const svg = draw(parse(page(365)), "1 Jan 2027");
  assert.match(svg, /182,364 contributions in the last year/);
  assert.equal(svg.match(/class="b"/g).length, 53);
});
