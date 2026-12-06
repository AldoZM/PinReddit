import { test } from 'node:test';
import assert from 'node:assert/strict';
import { COMBO_VENTANA } from './efectos.ts';
import {
  CENTRO_GLOBO,
  FASES_GLOBO,
  PALETA_FRENESI,
  RANGOS_GLOBO,
  asegurarRango,
  colorFrenesi,
  coloresEnUso,
  construirSiguiente,
  crearFormasGlobo,
  encendidos,
  estiloGlobo,
  frenesi,
  indiceRango,
  parpadeoRojo,
  rangoListo,
  zoomNumero,
  type FormaGlobo,
} from './globoCombo.ts';

// Every rank built, so the shape tests walk all of them
const FORMAS = crearFormasGlobo();
while (construirSiguiente(FORMAS));

// First phase of a rank, failing loudly instead of casting
function primera(rango: number): FormaGlobo {
  const f = FORMAS.normal[rango]?.[0];
  if (!f) throw new Error(`no shape for rank ${rango}`);
  return f;
}

function at(a: Int16Array, i: number): number {
  const v = a[i];
  if (v === undefined) throw new Error(`index ${i} out of range`);
  return v;
}

// Filled bounding box of a shape
function caja(f: FormaGlobo): { w: number; h: number } {
  let x0 = f.w, x1 = -1, y0 = f.h, y1 = -1;
  for (let y = 0; y < f.h; y++) for (let x = 0; x < f.w; x++) if (f.relleno[y * f.w + x]) {
    x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y);
  }
  return { w: x1 - x0 + 1, h: y1 - y0 + 1 };
}

void test('every shape of every rank stays inside #fx and under its size limit', () => {
  const versiones = [
    { nombre: 'normal', lista: FORMAS.normal, maxW: 126, maxH: 64 },
    { nombre: 'inflada', lista: FORMAS.inflada, maxW: 132, maxH: 68 },
    { nombre: 'desinflada', lista: FORMAS.desinflada, maxW: 126, maxH: 64 },
  ];
  for (const { nombre, lista, maxW, maxH } of versiones) {
    assert.equal(lista.length, RANGOS_GLOBO.length, nombre);
    lista.forEach((fases, r) => {
      assert.equal(fases.length, FASES_GLOBO, `${nombre} ${r}`);
      for (const f of fases) {
        assert.ok(f.ox >= 0 && f.oy >= 0, `${nombre} ${r}`);
        const { w, h } = caja(f);
        assert.ok(w <= maxW && h <= maxH, `${nombre} ${r} ${w}x${h}`);
        assert.equal(f.anillo.length, f.n * 2);
      }
    });
  }
});

void test('breathing shapes: bigger and smaller for ranks that can reach frenzy, aliases below', () => {
  RANGOS_GLOBO.forEach((r, i) => {
    const n = FORMAS.normal[i], inf = FORMAS.inflada[i], des = FORMAS.desinflada[i];
    if (!n || !inf || !des) throw new Error(`missing rank ${i}`);
    if (r.desde < 13) {
      assert.equal(inf, n, `rank ${i}`); // no frenzy: reuse the normal shapes
      assert.equal(des, n, `rank ${i}`);
      return;
    }
    n.forEach((f, fase) => {
      const a = caja(f), b = caja(inf[fase] ?? f), c = caja(des[fase] ?? f);
      assert.ok(b.w > a.w && b.h > a.h, `inflada rank ${i} phase ${fase}`);
      assert.ok(c.w < a.w && c.h < a.h, `desinflada rank ${i} phase ${fase}`);
    });
  });
});

void test('ring starts at 12 o clock and runs clockwise in every rank, phase and size', () => {
  for (const lista of [FORMAS.normal, FORMAS.inflada, FORMAS.desinflada]) lista.forEach((fases, r) => fases.forEach((f, fase) => {
    const ang = (i: number) => Math.atan2(at(f.anillo, i * 2) + f.ox - CENTRO_GLOBO.x, -(at(f.anillo, i * 2 + 1) + f.oy - CENTRO_GLOBO.y));
    const norm = (a: number) => (a / (2 * Math.PI) + 1) % 1;
    assert.ok(norm(ang(0)) < 0.02, `rank ${r} phase ${fase}`);    // first pixel near the top
    const q = norm(ang(Math.floor(f.n / 4)));
    assert.ok(q > 0.1 && q < 0.4, `rank ${r} phase ${fase} ${q}`); // a quarter in: right side
    for (let i = 1; i < f.n; i++) assert.ok(norm(ang(i)) >= norm(ang(i - 1)) - 1e-9);
  }));
});

void test('round shape has no spikes, the last rank has the most', () => {
  const area = (s: FormaGlobo) => s.relleno.reduce((a, v) => a + v, 0);
  const ultimo = primera(RANGOS_GLOBO.length - 1), medio = primera(indiceRango(13)), redondo = primera(0);
  assert.ok(ultimo.n > medio.n && medio.n > redondo.n); // spikier = longer outline
  assert.ok(area(redondo) > 0);
});

void test('ranks follow the approved table', () => {
  const p = (c: number) => RANGOS_GLOBO[indiceRango(c)]?.palabra;
  assert.equal(RANGOS_GLOBO.length, 30);
  assert.equal(p(2), ''); assert.equal(p(3), 'meh...'); assert.equal(p(4), 'cute.');
  assert.equal(p(5), 'okay i guess'); assert.equal(p(8), 'kinda ok?'); assert.equal(p(9), 'NOT BAD');
  assert.equal(p(12), 'NEAT!'); assert.equal(p(16), 'STYLISH!'); assert.equal(p(22), 'UNSTOPPABLE');
  assert.equal(p(23), 'UNHINGED'); assert.equal(p(30), 'MONSTROUS'); assert.equal(p(32), 'CURSED');
  assert.equal(p(55), 'WHAT ARE YOU'); assert.equal(p(59), '???!!!');
  assert.equal(p(60), 'FREAK!!!'); assert.equal(p(99), 'FREAK!!!');
  assert.equal(indiceRango(0), 0); assert.equal(indiceRango(1), 0);
  for (const r of RANGOS_GLOBO) {
    if (r.desde < 9) assert.equal(r.palabra, r.palabra.toLowerCase());
    else assert.equal(r.palabra, r.palabra.toUpperCase());
  }
});

void test('frenzy starts after 12 and peaks at 45', () => {
  assert.equal(frenesi(12), 0); assert.ok(frenesi(13) > 0); assert.ok(frenesi(30) < 1);
  assert.equal(frenesi(45), 1); assert.equal(frenesi(80), 1);
});

void test('frenzy colors grow from 4 at 23 to 10 at 45', () => {
  assert.equal(coloresEnUso(22), 0); assert.equal(coloresEnUso(23), 4);
  assert.equal(coloresEnUso(45), 10); assert.equal(coloresEnUso(80), 10);
  assert.ok(coloresEnUso(34) > 4 && coloresEnUso(34) < 10);
  assert.deepEqual(PALETA_FRENESI, ['#ff0044', '#f77622', '#fee761', '#63c74d', '#2ce8f5', '#0099db', '#b55088', '#f6757a', '#feae34', '#e43b44']);
  assert.equal(colorFrenesi(23, 4), '#ff0044');   // wraps at nc = 4
  assert.equal(colorFrenesi(23, -1), '#63c74d');  // negative k wraps positive
  assert.equal(colorFrenesi(45, 9), '#e43b44');
});

void test('startup builds only ranks below 13, the rest one size per call or on demand, sharing equal shapes', () => {
  const f = crearFormasGlobo();
  RANGOS_GLOBO.forEach((r, i) => assert.equal(rangoListo(f, i), r.desde < 13, `rank ${i}`));
  // next missing rank, one size (its spin phases) per call: normal, inflated, deflated
  const primero = indiceRango(13);
  for (let paso = 0; paso < 3; paso++) {
    assert.ok(!rangoListo(f, primero), `step ${paso}`);
    assert.equal(construirSiguiente(f)?.length, FASES_GLOBO);
  }
  assert.ok(rangoListo(f, primero));
  assert.ok(!rangoListo(f, indiceRango(14)));
  const ultimo = indiceRango(60);
  assert.equal(asegurarRango(f, ultimo), true);      // fallback: built when needed
  assert.equal(asegurarRango(f, ultimo), false);     // already there
  assert.equal(asegurarRango(f, indiceRango(44)), true);
  // same (spikes, amplitude, size): the very same shapes
  assert.equal(f.normal[indiceRango(44)], f.normal[ultimo]);
  assert.equal(f.inflada[indiceRango(44)], f.inflada[ultimo]);
  assert.equal(f.desinflada[indiceRango(44)], f.desinflada[ultimo]);
  asegurarRango(f, indiceRango(27)); asegurarRango(f, indiceRango(29));
  assert.equal(f.normal[indiceRango(27)], f.normal[indiceRango(29)]);
  assert.notEqual(f.normal[indiceRango(25)], f.normal[indiceRango(27)]);
  // a rank whose shapes already exist only links them: nothing new to draw
  const f2 = crearFormasGlobo();
  asegurarRango(f2, indiceRango(44));
  while (!rangoListo(f2, indiceRango(41))) construirSiguiente(f2);
  assert.deepEqual(construirSiguiente(f2), []);      // rank 48: same shapes as 44, linked in one call
  assert.ok(rangoListo(f2, indiceRango(48)) && !rangoListo(f2, indiceRango(52)));
  let pasos = 0;
  while (construirSiguiente(f)) pasos++;
  assert.ok(pasos > 0);
  RANGOS_GLOBO.forEach((_, i) => assert.ok(rangoListo(f, i), `rank ${i}`));
  assert.equal(construirSiguiente(f), null);
});

void test('lit pixels follow the timer, clamped', () => {
  assert.equal(encendidos(300, COMBO_VENTANA), 300);
  assert.equal(encendidos(300, COMBO_VENTANA + 1), 300);
  assert.equal(encendidos(300, COMBO_VENTANA / 2), 150);
  assert.equal(encendidos(300, 0), 0);
  assert.equal(encendidos(300, -1), 0);
});

void test('style carries the rank word and shake', () => {
  assert.deepEqual(estiloGlobo(2, 2.4, 0), { contorno: '#feae34', numero: '#feae34', etiqueta: '', temblor: 0 });
  assert.deepEqual(estiloGlobo(3, 2.4, 0), { contorno: '#feae34', numero: '#feae34', etiqueta: 'meh...', temblor: 0 });
  assert.equal(estiloGlobo(9, 2.4, 0).temblor, 1);
  assert.equal(estiloGlobo(13, 2.4, 0).temblor, 2);
  assert.equal(estiloGlobo(31, 2.4, 0).temblor, 3);
  assert.equal(estiloGlobo(31, 2.4, 0).etiqueta, 'MONSTROUS');
  assert.equal(estiloGlobo(61, 2.4, 0).etiqueta, 'FREAK!!!');
});

void test('colors per family', () => {
  assert.equal(estiloGlobo(5, 2.4, 0).numero, '#feae34');
  assert.deepEqual([estiloGlobo(9, 2.4, 0).contorno, estiloGlobo(9, 2.4, 0).numero], ['#f77622', '#e43b44']);
  assert.equal(estiloGlobo(13, 2.4, 0).numero, '#2ce8f5');
  assert.equal(estiloGlobo(22, 2.4, 0).numero, '#2ce8f5');
  assert.equal(estiloGlobo(23, 2.4, 0).numero, '#ff0044');
  const cian = new Set([0, 36, 72, 108].map((t) => estiloGlobo(13, 2.4, t).contorno));
  assert.deepEqual(cian, new Set(['#2ce8f5', '#ffffff']));      // cyan blinking white
  const magenta = new Set([0, 80, 160, 240].map((t) => estiloGlobo(23, 2.4, t).contorno));
  assert.deepEqual(magenta, new Set(['#ff0044', '#feae34']));   // magenta blinking gold
  const arco = new Set([0, 80, 160, 240, 320].map((t) => estiloGlobo(32, 2.4, t).numero));
  assert.ok(arco.size >= 4);                       // rainbow cycles
});

void test('red blink in the last quarter wins over every family', () => {
  // 0.4 s left of 2.4 is under 25 %; the blink is on in odd 50 ms slots
  assert.ok(parpadeoRojo(0.4, 50));
  assert.ok(!parpadeoRojo(0.4, 0));
  assert.ok(!parpadeoRojo(1.0, 50));               // 42 % left: no blink
  assert.equal(estiloGlobo(13, 2.4, 50).contorno, '#ffffff');  // cyan family would be white here...
  assert.equal(estiloGlobo(13, 0.4, 50).contorno, '#e43b44');  // ...but the blink turns it red
  assert.equal(estiloGlobo(13, 0.4, 0).contorno, '#2ce8f5');   // blink off: cyan again
  assert.equal(estiloGlobo(32, 2.4, 50).contorno, '#feae34');  // rainbow is gold at 50 ms...
  assert.equal(estiloGlobo(32, 0.4, 50).contorno, '#e43b44');  // ...the blink still wins
  assert.equal(estiloGlobo(9, 0.4, 50).contorno, '#e43b44');
  assert.equal(estiloGlobo(9, 0.4, 50).numero, '#e43b44');     // orange family number stays red
  assert.equal(estiloGlobo(5, 0.4, 50).numero, '#feae34');     // the blink only touches the outline
});

void test('number zoom: 4 on the beat, 3 normally, smaller when it would not fit', () => {
  // widths at zoom 1; the box is 2*52 - 8 = 96 px
  assert.equal(zoomNumero(8, 22, true), 4);    // "8": 32 + 3 + 22 = 57
  assert.equal(zoomNumero(16, 22, false), 3);  // "11": 48 + 3 + 22 = 73
  assert.equal(zoomNumero(16, 22, true), 4);   // "11" on the beat: 64 + 25 = 89 <= 96
  assert.equal(zoomNumero(24, 22, true), 2);   // "100" on the beat: 96 + 25 and 72 + 25 do not fit
  assert.equal(zoomNumero(24, 22, false), 2);  // "100": 72 + 25 = 97 > 96
});
