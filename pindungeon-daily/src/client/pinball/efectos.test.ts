import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  COMBO_VENTANA,
  MAX_POPUPS,
  avanzarEfectos,
  calorCombo,
  crearEfectos,
  desplazamientoCamara,
  nivelCombo,
  registrarEvento,
  tierDePuntos,
  type EstadoEfectos,
} from './efectos.ts';

function tick(s: EstadoEfectos, segundos: number, score: number): void {
  let resto = segundos;
  while (resto > 1e-6) {
    const paso = Math.min(0.05, resto);
    avanzarEfectos(s, paso, score);
    resto -= paso;
  }
}

void test('tier hierarchy maps score values and kinds to 0..3', () => {
  assert.equal(tierDePuntos(10, 'sling'), 0);
  assert.equal(tierDePuntos(100, 'bumper'), 1);
  assert.equal(tierDePuntos(250, 'blanco'), 2);
  assert.equal(tierDePuntos(1000, 'kickout'), 2);
  assert.equal(tierDePuntos(0, 'valla'), 2);
  assert.equal(tierDePuntos(1500, 'skill'), 3);
  assert.equal(tierDePuntos(10000, 'rail_out'), 3);
});

void test('combo increments on scoring hits while sling only refreshes timer', () => {
  const s = crearEfectos(0);
  const r1 = registrarEvento(s, { kind: 'bumper', puntos: 100, sx: 140, sy: 200 });
  const r2 = registrarEvento(s, { kind: 'blanco', puntos: 250, sx: 160, sy: 210 });
  assert.equal(r1.comboSubio, true);
  assert.equal(r2.comboSubio, true);
  assert.equal(s.combo, 2);
  assert.equal(s.comboPuntos, 350);

  tick(s, 1.5, 350);
  assert.ok(s.comboTimer < 1.0);

  const rSling = registrarEvento(s, { kind: 'sling', puntos: 10, sx: 90, sy: 380 });
  assert.equal(rSling.comboSubio, false);
  assert.equal(s.combo, 2);
  assert.equal(s.comboTimer, COMBO_VENTANA);
  assert.equal(s.comboPuntos, 360);

  registrarEvento(s, { kind: 'bumper', puntos: 100, sx: 140, sy: 200 });
  assert.equal(s.combo, 3);
  assert.equal(nivelCombo(s.combo), 'warm');
  assert.equal(nivelCombo(6), 'hot');
  assert.equal(nivelCombo(10), 'fever');
  assert.equal(calorCombo(2), 0);
  assert.equal(calorCombo(10), 1);
});

void test('combo expiration creates summary when hits >= 3 and resets state', () => {
  const s = crearEfectos(0);
  for (let i = 0; i < 4; i++) {
    registrarEvento(s, { kind: 'bumper', puntos: 100, sx: 120, sy: 200 });
  }
  // single huge dt hitch is clamped to DT_MAX and does not wipe the combo
  avanzarEfectos(s, 5, 400);
  assert.equal(s.combo, 4);

  tick(s, COMBO_VENTANA + 0.1, 400);
  assert.equal(s.combo, 0);
  assert.equal(s.comboPuntos, 0);
  assert.equal(s.resumen?.hits, 4);
  assert.equal(s.resumen?.puntos, 400);
  tick(s, 1.6, 400);
  assert.equal(s.resumen, null);
});

void test('comboCerrado fires once, only for 3+ combos', () => {
  const s = crearEfectos(0);
  for (let i = 0; i < 3; i++) registrarEvento(s, { kind: 'bumper', puntos: 100, sx: 120, sy: 200 });
  let veces = 0;
  for (let t = 0; t < COMBO_VENTANA + 1; t += 0.05) if (avanzarEfectos(s, 0.05, 0).comboCerrado) veces++;
  assert.equal(veces, 1);
  assert.ok(s.resumen && s.resumen.dur === 1.5);

  const d = crearEfectos(0);
  for (let i = 0; i < 2; i++) registrarEvento(d, { kind: 'bumper', puntos: 100, sx: 120, sy: 200 });
  let cerrado = false;
  for (let t = 0; t < COMBO_VENTANA + 1; t += 0.05) cerrado ||= avanzarEfectos(d, 0.05, 0).comboCerrado;
  assert.equal(cerrado, false);
  assert.equal(d.resumen, null);
});

void test('a new hit during the summary brings the live bubble back', () => {
  const s = crearEfectos(0);
  for (let i = 0; i < 3; i++) registrarEvento(s, { kind: 'bumper', puntos: 100, sx: 120, sy: 200 });
  tick(s, COMBO_VENTANA + 0.1, 0);
  assert.ok(s.resumen);
  registrarEvento(s, { kind: 'bumper', puntos: 100, sx: 120, sy: 200 });
  assert.equal(s.resumen, null);
  assert.equal(s.combo, 1);
});

void test('popup pool caps at MAX_POPUPS, separates close spawns, and clamps bounds', () => {
  const s = crearEfectos(0);
  registrarEvento(s, { kind: 'bumper', puntos: 100, sx: 140, sy: 200 });
  registrarEvento(s, { kind: 'bumper', puntos: 100, sx: 142, sy: 201 });
  const p0 = s.popups[0];
  const p1 = s.popups[1];
  assert.ok(p0 && p1);
  assert.notEqual(p0.sx, p1.sx);
  assert.ok(p1.sy < p0.sy);

  // clamp extremes into visible logical playfield
  registrarEvento(s, { kind: 'blanco', puntos: 250, sx: -50, sy: 999 });
  const clamped = s.popups[s.popups.length - 1];
  assert.ok(clamped && clamped.sx >= 24 && clamped.sy <= 480);

  for (let i = 0; i < MAX_POPUPS + 8; i++) {
    registrarEvento(s, { kind: 'bumper', puntos: 100, sx: 140, sy: 200 });
  }
  assert.equal(s.popups.length, MAX_POPUPS);
});

void test('big hits trigger hitstop, trauma and flash; camera returns to zero at rest', () => {
  const s = crearEfectos(0);
  registrarEvento(s, { kind: 'lock', puntos: 2500, sx: 150, sy: 120 });
  assert.ok(s.hitstop > 0 && s.hitstop <= 0.06);
  assert.ok(s.trauma >= 0.45);
  assert.ok(s.flash > 0);
  assert.deepEqual(desplazamientoCamara(0, 10), { x: 0, y: 0, z: 0 });
  const off = desplazamientoCamara(0.6, 1.2);
  assert.ok(Math.abs(off.x) > 0 || Math.abs(off.y) > 0);

  registrarEvento(s, { kind: 'drain' });
  assert.equal(s.combo, 0);
  assert.ok(s.drainPulso > 0);
});

void test('new record triggers once when score exceeds positive bestScore', () => {
  const s = crearEfectos(1000);
  assert.equal(avanzarEfectos(s, 0.016, 950).nuevoRecord, false);
  assert.equal(avanzarEfectos(s, 0.016, 1000).nuevoRecord, false);
  assert.equal(avanzarEfectos(s, 0.016, 1050).nuevoRecord, true);
  assert.equal(avanzarEfectos(s, 0.016, 2000).nuevoRecord, false);

  const sinPrevio = crearEfectos(0);
  assert.equal(avanzarEfectos(sinPrevio, 0.016, 500).nuevoRecord, false);
});

void test('comboCerrado also fires once when a drain closes a 3+ combo', () => {
  const s = crearEfectos(0);
  for (let i = 0; i < 3; i++) registrarEvento(s, { kind: 'bumper', puntos: 100, sx: 120, sy: 200 });
  registrarEvento(s, { kind: 'drain' });
  assert.ok(s.resumen);
  assert.equal(avanzarEfectos(s, 0.05, 0).comboCerrado, true);
  assert.equal(avanzarEfectos(s, 0.05, 0).comboCerrado, false);
});

void test('the piano balcony lock and its symphony get their own floating labels; the crypt keeps LOCK!', () => {
  const s = crearEfectos(0);
  registrarEvento(s, { kind: 'lock', puntos: 3000, luces: 1, sx: 100, sy: 100 });
  registrarEvento(s, { kind: 'sinfonia', puntos: 15000, sx: 100, sy: 100 });
  registrarEvento(s, { kind: 'lock', puntos: 2500, luces: 0, sx: 100, sy: 100 });
  assert.deepEqual(s.popups.map((p) => p.sub), ['BALCONY!', 'SYMPHONY!', 'LOCK!']);
});
