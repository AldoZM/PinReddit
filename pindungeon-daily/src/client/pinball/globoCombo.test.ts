import { test } from 'node:test';
import assert from 'node:assert/strict';
import { COMBO_VENTANA } from './efectos.ts';
import {
  CENTRO_GLOBO,
  FASES_GLOBO,
  crearFormasGlobo,
  encendidos,
  estiloGlobo,
  zoomNumero,
  type FormaGlobo,
} from './globoCombo.ts';

const NIVELES = ['none', 'warm', 'hot', 'fever'] as const;

// First phase of a level, failing loudly instead of casting
function primera(nivel: (typeof NIVELES)[number]): FormaGlobo {
  const f = crearFormasGlobo()[nivel][0];
  if (!f) throw new Error(`no shape for ${nivel}`);
  return f;
}

function at(a: Int16Array, i: number): number {
  const v = a[i];
  if (v === undefined) throw new Error(`index ${i} out of range`);
  return v;
}

void test('every shape stays inside #fx and its filled area under 126x64', () => {
  const formas = crearFormasGlobo();
  for (const nivel of NIVELES) {
    assert.equal(formas[nivel].length, FASES_GLOBO);
    for (const f of formas[nivel]) {
      assert.ok(f.ox >= 0 && f.oy >= 0, nivel);
      let x0 = f.w, x1 = -1, y0 = f.h, y1 = -1;
      for (let y = 0; y < f.h; y++) for (let x = 0; x < f.w; x++) if (f.relleno[y * f.w + x]) {
        x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y);
      }
      assert.ok(x1 - x0 + 1 <= 126 && y1 - y0 + 1 <= 64, `${nivel} ${x1 - x0 + 1}x${y1 - y0 + 1}`);
      assert.equal(f.anillo.length, f.n * 2);
    }
  }
});

void test('ring starts at 12 o clock and runs clockwise', () => {
  const f = primera('warm');
  const ang = (i: number) => Math.atan2(at(f.anillo, i * 2) + f.ox - CENTRO_GLOBO.x, -(at(f.anillo, i * 2 + 1) + f.oy - CENTRO_GLOBO.y));
  const norm = (a: number) => (a / (2 * Math.PI) + 1) % 1;
  assert.ok(norm(ang(0)) < 0.02);                 // first pixel near the top
  assert.ok(norm(ang(Math.floor(f.n / 4))) > 0.15 && norm(ang(Math.floor(f.n / 4))) < 0.35); // a quarter in: right side
  for (let i = 1; i < f.n; i++) assert.ok(norm(ang(i)) >= norm(ang(i - 1)) - 1e-9);
});

void test('round shape has no spikes, fever has the most', () => {
  const none = primera('none'), hot = primera('hot'), fever = primera('fever');
  const area = (s: FormaGlobo) => s.relleno.reduce((a, v) => a + v, 0);
  assert.ok(fever.n > hot.n && hot.n > none.n); // spikier = longer outline
  assert.ok(area(none) > 0);
});

void test('lit pixels follow the timer, clamped', () => {
  assert.equal(encendidos(300, COMBO_VENTANA), 300);
  assert.equal(encendidos(300, COMBO_VENTANA + 1), 300);
  assert.equal(encendidos(300, COMBO_VENTANA / 2), 150);
  assert.equal(encendidos(300, 0), 0);
  assert.equal(encendidos(300, -1), 0);
});

void test('style per level and the red blink in the last quarter', () => {
  assert.deepEqual(estiloGlobo(2, 2.4, 0), { contorno: '#feae34', numero: '#feae34', etiqueta: '', temblor: 0 });
  assert.deepEqual(estiloGlobo(3, 2.4, 0), { contorno: '#feae34', numero: '#feae34', etiqueta: 'NICE', temblor: 0 });
  assert.deepEqual(estiloGlobo(6, 2.4, 0), { contorno: '#f77622', numero: '#e43b44', etiqueta: 'HOT!', temblor: 1 });
  assert.equal(estiloGlobo(10, 2.4, 0).etiqueta, 'FEVER!');
  assert.equal(estiloGlobo(10, 2.4, 0).temblor, 2);
  assert.equal(estiloGlobo(10, 2.4, 0).numero, '#2ce8f5');
  const fever = new Set([0, 36, 72, 108].map((t) => estiloGlobo(10, 2.4, t).contorno));
  assert.deepEqual(fever, new Set(['#2ce8f5', '#ffffff']));           // cyan blinking white
  const bajo = new Set([0, 50, 100, 150].map((t) => estiloGlobo(6, 0.5, t).contorno));
  assert.ok(bajo.has('#e43b44'));                                       // under 25 %: blinks red
});

void test('number zoom: 4 on the beat, 3 normally, smaller when it would not fit', () => {
  // widths at zoom 1; the box is 2*52 - 8 = 96 px
  assert.equal(zoomNumero(8, 22, true), 4);    // "8": 32 + 3 + 22 = 57
  assert.equal(zoomNumero(16, 22, false), 3);  // "11": 48 + 3 + 22 = 73
  assert.equal(zoomNumero(16, 22, true), 4);   // "11" on the beat: 64 + 25 = 89 <= 96
  assert.equal(zoomNumero(24, 22, true), 2);   // "100" on the beat: 96 + 25 and 72 + 25 do not fit
  assert.equal(zoomNumero(24, 22, false), 2);  // "100": 72 + 25 = 97 > 96
});
