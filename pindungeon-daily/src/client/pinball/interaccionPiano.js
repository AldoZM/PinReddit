// 3D visual interactivity for Mapa 06: Grand Piano (mapa_06_piano.glb).
// Runs before juntarFijas() so only animated musical pieces stay unmerged (~42 meshes out of 739),
// preserving 60-120 fps while bringing the entire instrument to life:
//  1) R4_KeyboardFlankRamp_WhiteKey_0..12 physically depress & glow as the ball rolls over them
//  2) CenterArt_InlaidKeys_W1..W11 / B1..B9 act as a live piano visualizer for every chord & melody
//  3) GrandPiano_Lid_Panel & GoldTrim lift & pulse with golden shimmer on R2 peak / big chords
//  4) OrganLoft_Lamp_176/215/254_Dome light sequentially across the Organ Loft skybridge (R3)
//  5) OctaveArc_Note_1..8_Glow track the 8-note Octave Bonus meter with a celebratory wave
//  6) TrebleDome_BaseRing & ResonanceScoop_GlowRing pulse on R1 / VUK activity
//  7) Palco_Lamp_1..3_Dome: the balcony lamps, one lit per visit, flashing on the SYMPHONY bonus
import * as THREE from "three";
import { pitchClass } from "../audio/pianoReglas.ts";

// Endesga 32 musical accent colors by pitch class (C..B)
const COLOR_NOTA = [
  "#fee761", // C  - gold
  "#f77622", // C# - orange
  "#2ce8f5", // D  - cyan
  "#0095e9", // D# - sky
  "#63c74d", // E  - emerald
  "#feae34", // F  - amber
  "#ff0044", // F# - magenta
  "#2ce8f5", // G  - cyan
  "#b55088", // G# - plum
  "#fee761", // A  - gold
  "#e43b44", // A# - crimson
  "#ffffff", // B  - bright ivory
];

// Center inlaid keyboard mesh -> pitch class (0=C .. 11=B)
const INLAID_WHITE_PC = [0, 2, 4, 5, 7, 9, 11, 0, 2, 4, 5]; // W1..W11
const INLAID_BLACK_PC = { 1: 1, 2: 3, 4: 6, 5: 8, 6: 10, 8: 1, 9: 3 }; // B1..B9

function prepararMalla(o) {
  o.userData.destella = true; // exclude from juntarFijas()
  const mat = o.material.clone();
  o.material = mat;
  return {
    mesh: o,
    mat,
    baseEmissive: mat.emissive.clone(),
    baseI: mat.emissiveIntensity,
    baseY: o.position.y,
    nivel: 0,
    color: new THREE.Color("#fee761"),
  };
}

export function montarPiano(mallas) {
  const rampKeys = new Array(13).fill(null);
  const inlaidByPc = Array.from({ length: 12 }, () => []);
  const lidParts = [];
  const organLamps = new Array(3).fill(null);
  const octaveNotes = new Array(8).fill(null);
  const palcoLamps = new Array(3).fill(null);
  let trebleRing = null;
  let scoopRing = null;

  for (const o of mallas) {
    if (!o.parent) continue;
    const n = o.name;

    let m = n.match(/^R4_KeyboardFlankRamp_WhiteKey_(\d+)$/);
    if (m) {
      const idx = Number(m[1]);
      if (idx >= 0 && idx < 13) rampKeys[idx] = prepararMalla(o);
      continue;
    }

    m = n.match(/^CenterArt_InlaidKeys_W(\d+)$/);
    if (m) {
      const idx = Number(m[1]) - 1;
      if (idx >= 0 && idx < INLAID_WHITE_PC.length) {
        inlaidByPc[INLAID_WHITE_PC[idx]].push(prepararMalla(o));
      }
      continue;
    }

    m = n.match(/^CenterArt_InlaidKeys_B(\d+)$/);
    if (m) {
      const pc = INLAID_BLACK_PC[Number(m[1])];
      if (pc !== undefined) inlaidByPc[pc].push(prepararMalla(o));
      continue;
    }

    if (n === "GrandPiano_Lid_Panel" || n === "GrandPiano_Lid_GoldTrim") {
      lidParts.push(prepararMalla(o));
      continue;
    }

    if (n === "OrganLoft_Lamp_176_Dome") {
      organLamps[0] = prepararMalla(o);
      continue;
    }
    if (n === "OrganLoft_Lamp_215_Dome") {
      organLamps[1] = prepararMalla(o);
      continue;
    }
    if (n === "OrganLoft_Lamp_254_Dome") {
      organLamps[2] = prepararMalla(o);
      continue;
    }

    m = n.match(/^OctaveArc_Note_(\d+)_Glow$/);
    if (m) {
      const idx = Number(m[1]) - 1;
      if (idx >= 0 && idx < 8) octaveNotes[idx] = prepararMalla(o);
      continue;
    }

    m = n.match(/^Palco_Lamp_([1-3])_Dome$/);
    if (m) {
      palcoLamps[Number(m[1]) - 1] = prepararMalla(o);
      continue;
    }

    if (n === "TrebleDome_BaseRing") {
      trebleRing = prepararMalla(o);
      continue;
    }

    if (n === "ResonanceScoop_GlowRing") {
      scoopRing = prepararMalla(o);
      continue;
    }
  }

  let lidPulse = 0;
  let octaveLit = 0;
  let octaveCelebrate = 0;
  let palcoLit = 0;
  let palcoCelebrate = 0;
  const tmpColor = new THREE.Color();

  function aplicarGlow(item, nivel, colorHex, maxI = 0.95) {
    if (!item) return;
    if (nivel > 0.01) {
      tmpColor.set(colorHex);
      item.mat.emissive.copy(item.baseEmissive).lerp(tmpColor, Math.min(1, nivel));
      item.mat.emissiveIntensity = item.baseI + (maxI - item.baseI) * Math.min(1, nivel);
    } else {
      item.mat.emissive.copy(item.baseEmissive);
      item.mat.emissiveIntensity = item.baseI;
    }
  }

  return {
    pulsarTeclaRampa(idx, midi) {
      const item = rampKeys[idx];
      if (!item) return;
      item.nivel = 1.0;
      item.color.set(COLOR_NOTA[pitchClass(midi ?? 60)]);
    },

    pulsarNotas(triggers) {
      for (const trig of triggers) {
        if (trig.keyIndex !== undefined) {
          this.pulsarTeclaRampa(trig.keyIndex, trig.notes[trig.notes.length - 1]);
        }
        for (const midi of trig.notes) {
          const pc = pitchClass(midi);
          const col = COLOR_NOTA[pc];
          for (const item of inlaidByPc[pc]) {
            item.nivel = 1.0;
            item.color.set(col);
          }
        }
      }
    },

    pulsarTapa() {
      lidPulse = 1.0;
    },

    pulsarLamparaOrgano(idx) {
      const item = organLamps[idx];
      if (!item) return;
      item.nivel = 1.0;
      item.color.set(idx === 1 ? "#fee761" : "#2ce8f5");
    },

    pulsarDomo() {
      if (!trebleRing) return;
      trebleRing.nivel = 1.0;
      trebleRing.color.set("#fee761");
    },

    pulsarScoop() {
      if (!scoopRing) return;
      scoopRing.nivel = 1.0;
      scoopRing.color.set("#ff0044");
    },

    setOctava(count, completed = false) {
      octaveLit = count;
      if (completed) {
        octaveCelebrate = 1.5;
        lidPulse = Math.max(lidPulse, 0.9);
      }
    },

    // lamps lit on the balcony (0..3); celebrate flashes all of them (SYMPHONY), then they go dark
    setLamparasPalco(count, celebrate = false) {
      palcoLit = count;
      if (celebrate) {
        palcoCelebrate = 1.6;
        lidPulse = 1.0;
      }
    },

    actualizar(dt, nowMs) {
      // 1) Physical R4 ramp white keys: depress -2.4 px (0.012 local GLB units at scale 200) and spring up
      for (const item of rampKeys) {
        if (!item) continue;
        item.nivel = Math.max(0, item.nivel - dt * 2.4);
        item.mesh.position.y = item.baseY - item.nivel * 0.012;
        aplicarGlow(item, item.nivel, item.color, 0.95);
      }

      // 2) Live center inlaid piano keyboard visualizer
      for (const lista of inlaidByPc) {
        for (const item of lista) {
          item.nivel = Math.max(0, item.nivel - dt * 2.8);
          aplicarGlow(item, item.nivel, item.color, 0.92);
        }
      }

      // 3) Grand Piano open lid pulse (+5 px upward bounce & golden shimmer)
      lidPulse = Math.max(0, lidPulse - dt * 1.4);
      const lidEase = Math.sin(lidPulse * Math.PI);
      for (const item of lidParts) {
        item.mesh.position.y = item.baseY + lidEase * 0.025;
        aplicarGlow(item, lidPulse, "#fee761", 0.88);
      }

      // 4) Organ Loft lamps
      for (const item of organLamps) {
        if (!item) continue;
        item.nivel = Math.max(0, item.nivel - dt * 1.6);
        aplicarGlow(item, item.nivel, item.color, 1.0);
      }

      // 5) Treble dome & resonance scoop rings
      if (trebleRing) {
        trebleRing.nivel = Math.max(0, trebleRing.nivel - dt * 1.8);
        aplicarGlow(trebleRing, trebleRing.nivel, trebleRing.color, 0.95);
      }
      if (scoopRing) {
        scoopRing.nivel = Math.max(0, scoopRing.nivel - dt * 1.5);
        aplicarGlow(scoopRing, scoopRing.nivel, scoopRing.color, 1.0);
      }

      // 6) Octave Arc 8-note meter (progressive gold/cyan + celebratory rainbow wave on completion)
      octaveCelebrate = Math.max(0, octaveCelebrate - dt);
      const t = nowMs / 1000;
      for (let i = 0; i < octaveNotes.length; i++) {
        const item = octaveNotes[i];
        if (!item) continue;
        if (octaveCelebrate > 0) {
          const wave = 0.5 + 0.5 * Math.sin(t * 14 - i * 0.85);
          const col = COLOR_NOTA[(i * 2 + Math.floor(t * 10)) % COLOR_NOTA.length];
          aplicarGlow(item, 0.35 + wave * 0.65, col, 1.0);
        } else if (i < octaveLit) {
          const pulse = 0.72 + 0.2 * Math.sin(t * 5 + i * 0.6);
          aplicarGlow(item, pulse, i >= 6 ? "#2ce8f5" : "#fee761", 0.95);
        } else {
          // Dim unlit octave notes gently so lit notes stand out crisply
          item.mat.emissive.copy(item.baseEmissive);
          item.mat.emissiveIntensity = item.baseI * 0.18;
        }
      }

      // 7) Balcony lamps: dark until lit, steady gold once lit, rainbow flash on the SYMPHONY bonus
      palcoCelebrate = Math.max(0, palcoCelebrate - dt);
      for (let i = 0; i < palcoLamps.length; i++) {
        const item = palcoLamps[i];
        if (!item) continue;
        if (palcoCelebrate > 0) {
          const flash = 0.5 + 0.5 * Math.sin(t * 18 - i * 1.4);
          aplicarGlow(item, 0.4 + flash * 0.6, COLOR_NOTA[(i * 4 + Math.floor(t * 8)) % COLOR_NOTA.length], 1.0);
        } else if (i < palcoLit) {
          aplicarGlow(item, 0.85 + 0.15 * Math.sin(t * 4 + i), "#fee761", 1.0);
        } else {
          item.mat.emissive.copy(item.baseEmissive);
          item.mat.emissiveIntensity = item.baseI * 0.12;
        }
      }
    },
  };
}
