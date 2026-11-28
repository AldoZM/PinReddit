import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  crearLanzador,
  empezar,
  avanzar,
  soltar,
  porcentaje,
  enFranja,
  zona,
  tiron,
  temblor,
  cargaMostrada,
  VELOCIDAD,
  T_SOLTAR,
  DT_MAX,
} from './lanzador.ts';

const F = { min: 0.72, max: 0.84 };
const cerca = (a: number, b: number, tol = 1e-9) => assert.ok(Math.abs(a - b) <= tol, `${a} vs ${b}`);
function cargar(seg: number) {
  const l = crearLanzador();
  empezar(l);
  for (let i = 0; i < Math.round(seg * 60); i++) avanzar(l, 1 / 60);
  return l;
}

void test('charge takes 2 s to reach 100% and stays there', () => {
  assert.equal(VELOCIDAD, 0.5);
  cerca(cargar(1).carga, 0.5);
  assert.equal(porcentaje(cargar(2).carga), 100);
  assert.equal(cargar(3).carga, 1);
});

void test('an idle launcher does not charge', () => {
  const l = crearLanzador();
  avanzar(l, 1);
  assert.equal(l.fase, 'listo');
  assert.equal(l.carga, 0);
});

void test('a long frame is clamped', () => {
  const l = crearLanzador();
  empezar(l);
  avanzar(l, 5);
  cerca(l.carga, DT_MAX * VELOCIDAD);
});

void test('percent is the rounded whole number', () => {
  assert.equal(porcentaje(0), 0);
  assert.equal(porcentaje(0.746), 75);
  assert.equal(porcentaje(1.2), 100);
  assert.equal(porcentaje(-1), 0);
});

void test('band includes both edges', () => {
  assert.equal(enFranja(0.72, F), true);
  assert.equal(enFranja(0.84, F), true);
  assert.equal(enFranja(0.71, F), false);
  assert.equal(enFranja(0.85, F), false);
  assert.equal(enFranja(0.78, null), false);
});

void test('zone limits', () => {
  assert.equal(zona(0.35, null), 'baja');
  assert.equal(zona(0.36, null), 'media');
  assert.equal(zona(0.7, null), 'media');
  assert.equal(zona(0.71, null), 'alta');
  assert.equal(zona(0.99, null), 'alta');
  assert.equal(zona(1, null), 'max');
  assert.equal(zona(0.78, F), 'skill');
  assert.equal(zona(0.78, null), 'alta');
  assert.equal(zona(1, F), 'max');
});

void test('release returns the charge and animates the plunger back in 0.14 s', () => {
  const l = cargar(1);
  const c = soltar(l);
  cerca(c, 0.5);
  assert.equal(l.fase, 'soltando');
  cerca(tiron(l), 0.5);
  cerca(cargaMostrada(l), 0.5);
  avanzar(l, T_SOLTAR * 0.35);
  cerca(tiron(l), -0.08, 0.005); // overshoot
  avanzar(l, T_SOLTAR);
  assert.equal(l.fase, 'listo');
  assert.equal(tiron(l), 0);
  cerca(cargaMostrada(l), 0.5);
});

void test('pull follows the charge while holding', () => {
  const l = cargar(1);
  cerca(tiron(l), 0.5);
  assert.equal(tiron(crearLanzador()), 0);
});

void test('shake only above 85% while charging', () => {
  assert.equal(temblor(cargar(1)), 0);
  const l = cargar(2);
  const s = temblor(l);
  assert.ok(s >= -1 && s <= 1);
  soltar(l);
  assert.equal(temblor(l), 0);
});
