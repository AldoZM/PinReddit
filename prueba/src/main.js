// TECH TEST (to be thrown away): joins physics and drawing, keyboard and touch, and measures frames per second.
import { Table } from "./physics.js";
import { Renderer } from "./render.js";

const DT = 1 / 240;
const canvas = document.getElementById("c");
const hud = document.getElementById("hud");
const table = new Table();
const view = new Renderer(canvas);

const keys = { left: false, right: false, plunger: false };
let charge = 0;
let railText = "";

function setLeft(v) {
  keys.left = v;
  table.setFlipper(0, v);
}
function setRight(v) {
  keys.right = v;
  table.setFlipper(1, v);
}
function plunger(v) {
  if (v && table.inLane) keys.plunger = true;
  if (!v && keys.plunger) {
    keys.plunger = false;
    table.launch(charge);
    charge = 0;
  }
}

addEventListener("keydown", (e) => {
  if (e.repeat) return;
  if (e.code === "KeyZ" || e.code === "ArrowLeft") setLeft(true);
  if (e.code === "Slash" || e.code === "KeyM" || e.code === "ArrowRight") setRight(true);
  if (e.code === "Space") {
    e.preventDefault();
    plunger(true);
  }
});
addEventListener("keyup", (e) => {
  if (e.code === "KeyZ" || e.code === "ArrowLeft") setLeft(false);
  if (e.code === "Slash" || e.code === "KeyM" || e.code === "ArrowRight") setRight(false);
  if (e.code === "Space") plunger(false);
});

// touch: left half = left flipper; right half = right flipper, or the launcher if the ball is waiting
const touches = new Map();
canvas.addEventListener("pointerdown", (e) => {
  e.preventDefault();
  const r = canvas.getBoundingClientRect();
  const side = e.clientX - r.left < r.width / 2 ? "L" : "R";
  let what = side;
  if (side === "R" && table.inLane) what = "P";
  touches.set(e.pointerId, what);
  if (what === "L") setLeft(true);
  else if (what === "R") setRight(true);
  else plunger(true);
});
const release = (e) => {
  const what = touches.get(e.pointerId);
  touches.delete(e.pointerId);
  if (what === "L") setLeft(false);
  else if (what === "R") setRight(false);
  else if (what === "P") plunger(false);
};
canvas.addEventListener("pointerup", release);
canvas.addEventListener("pointercancel", release);

// frames per second: average and the worst frame of each second
let frames = 0;
let worst = 0;
let fpsText = "";
let lastFpsAt = performance.now();
window.__stats = { fps: 0, worstMs: 0, samples: [] };

let last = performance.now();
let acc = 0;
function loop(now) {
  const dt = Math.min(0.1, (now - last) / 1000);
  worst = Math.max(worst, now - last);
  last = now;
  if (keys.plunger) charge = Math.min(1, charge + dt * 1.2);
  acc += dt;
  let n = 0;
  while (acc >= DT && n < 12) {
    table.step(DT);
    acc -= DT;
    n++;
  }
  for (const ev of table.events.splice(0)) {
    if (ev.kind === "rail_in") railText = "rail: going up";
    if (ev.kind === "rail_out") railText = "rail: complete";
    if (ev.kind === "rail_back") railText = "rail: came back";
  }
  view.draw(table);
  frames++;
  if (now - lastFpsAt >= 1000) {
    const fps = (frames * 1000) / (now - lastFpsAt);
    window.__stats.fps = fps;
    window.__stats.worstMs = worst;
    window.__stats.samples.push(fps);
    fpsText = `${fps.toFixed(0)} fps (peor ${worst.toFixed(0)} ms)`;
    frames = 0;
    worst = 0;
    lastFpsAt = now;
  }
  const s = table.stats;
  hud.textContent = `${fpsText} | ${railText} | rails ${s.railRides} | bumpers ${s.bumperHits}` +
    (table.inLane ? ` | launcher ${Math.round(charge * 100)}%` : "");
  requestAnimationFrame(loop);
}

view.build(table).then(() => {
  window.__ready = true;
  requestAnimationFrame(loop);
});
window.__table = table;
