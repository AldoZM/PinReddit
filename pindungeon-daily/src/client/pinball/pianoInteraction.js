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
import { pitchClass } from "../audio/pianoRules.ts";

// Endesga 32 musical accent colors by pitch class (C..B)
const NOTE_COLOR = [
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

function prepareMesh(o) {
  o.userData.flashing = true; // exclude from juntarFijas()
  const mat = o.material.clone();
  o.material = mat;
  return {
    mesh: o,
    mat,
    baseEmissive: mat.emissive.clone(),
    baseI: mat.emissiveIntensity,
    baseY: o.position.y,
    level: 0,
    color: new THREE.Color("#fee761"),
  };
}

export function mountPiano(meshes) {
  const rampKeys = new Array(13).fill(null);
  const inlaidByPc = Array.from({ length: 12 }, () => []);
  const lidParts = [];
  const organLamps = new Array(3).fill(null);
  const octaveNotes = new Array(8).fill(null);
  const boothLamps = new Array(3).fill(null);
  let trebleRing = null;
  let scoopRing = null;

  for (const o of meshes) {
    if (!o.parent) continue;
    const n = o.name;

    let m = n.match(/^R4_KeyboardFlankRamp_WhiteKey_(\d+)$/);
    if (m) {
      const idx = Number(m[1]);
      if (idx >= 0 && idx < 13) rampKeys[idx] = prepareMesh(o);
      continue;
    }

    m = n.match(/^CenterArt_InlaidKeys_W(\d+)$/);
    if (m) {
      const idx = Number(m[1]) - 1;
      if (idx >= 0 && idx < INLAID_WHITE_PC.length) {
        inlaidByPc[INLAID_WHITE_PC[idx]].push(prepareMesh(o));
      }
      continue;
    }

    m = n.match(/^CenterArt_InlaidKeys_B(\d+)$/);
    if (m) {
      const pc = INLAID_BLACK_PC[Number(m[1])];
      if (pc !== undefined) inlaidByPc[pc].push(prepareMesh(o));
      continue;
    }

    if (n === "GrandPiano_Lid_Panel" || n === "GrandPiano_Lid_GoldTrim") {
      lidParts.push(prepareMesh(o));
      continue;
    }

    if (n === "OrganLoft_Lamp_176_Dome") {
      organLamps[0] = prepareMesh(o);
      continue;
    }
    if (n === "OrganLoft_Lamp_215_Dome") {
      organLamps[1] = prepareMesh(o);
      continue;
    }
    if (n === "OrganLoft_Lamp_254_Dome") {
      organLamps[2] = prepareMesh(o);
      continue;
    }

    m = n.match(/^OctaveArc_Note_(\d+)_Glow$/);
    if (m) {
      const idx = Number(m[1]) - 1;
      if (idx >= 0 && idx < 8) octaveNotes[idx] = prepareMesh(o);
      continue;
    }

    m = n.match(/^Booth_Lamp_([1-3])_Dome$/);
    if (m) {
      boothLamps[Number(m[1]) - 1] = prepareMesh(o);
      continue;
    }

    if (n === "TrebleDome_BaseRing") {
      trebleRing = prepareMesh(o);
      continue;
    }

    if (n === "ResonanceScoop_GlowRing") {
      scoopRing = prepareMesh(o);
      continue;
    }
  }

  let lidPulse = 0;
  let octaveLit = 0;
  let octaveCelebrate = 0;
  let boothLit = 0;
  let boothCelebrate = 0;
  const tmpColor = new THREE.Color();

  function applyGlow(item, level, colorHex, maxI = 0.95) {
    if (!item) return;
    if (level > 0.01) {
      tmpColor.set(colorHex);
      item.mat.emissive.copy(item.baseEmissive).lerp(tmpColor, Math.min(1, level));
      item.mat.emissiveIntensity = item.baseI + (maxI - item.baseI) * Math.min(1, level);
    } else {
      item.mat.emissive.copy(item.baseEmissive);
      item.mat.emissiveIntensity = item.baseI;
    }
  }

  return {
    pulseRampKey(idx, midi) {
      const item = rampKeys[idx];
      if (!item) return;
      item.level = 1.0;
      item.color.set(NOTE_COLOR[pitchClass(midi ?? 60)]);
    },

    pulseNotes(triggers) {
      for (const trig of triggers) {
        if (trig.keyIndex !== undefined) {
          this.pulseRampKey(trig.keyIndex, trig.notes[trig.notes.length - 1]);
        }
        for (const midi of trig.notes) {
          const pc = pitchClass(midi);
          const col = NOTE_COLOR[pc];
          for (const item of inlaidByPc[pc]) {
            item.level = 1.0;
            item.color.set(col);
          }
        }
      }
    },

    pulseLid() {
      lidPulse = 1.0;
    },

    pulseOrganLamp(idx) {
      const item = organLamps[idx];
      if (!item) return;
      item.level = 1.0;
      item.color.set(idx === 1 ? "#fee761" : "#2ce8f5");
    },

    pulseDome() {
      if (!trebleRing) return;
      trebleRing.level = 1.0;
      trebleRing.color.set("#fee761");
    },

    pulseScoop() {
      if (!scoopRing) return;
      scoopRing.level = 1.0;
      scoopRing.color.set("#ff0044");
    },

    setOctave(count, completed = false) {
      octaveLit = count;
      if (completed) {
        octaveCelebrate = 1.5;
        lidPulse = Math.max(lidPulse, 0.9);
      }
    },

    // lamps lit on the balcony (0..3); celebrate flashes all of them (SYMPHONY), then they go dark
    setBoothLamps(count, celebrate = false) {
      boothLit = count;
      if (celebrate) {
        boothCelebrate = 1.6;
        lidPulse = 1.0;
      }
    },

    update(dt, nowMs) {
      // 1) Physical R4 ramp white keys: depress -2.4 px (0.012 local GLB units at scale 200) and spring up
      for (const item of rampKeys) {
        if (!item) continue;
        item.level = Math.max(0, item.level - dt * 2.4);
        item.mesh.position.y = item.baseY - item.level * 0.012;
        applyGlow(item, item.level, item.color, 0.95);
      }

      // 2) Live center inlaid piano keyboard visualizer
      for (const list of inlaidByPc) {
        for (const item of list) {
          item.level = Math.max(0, item.level - dt * 2.8);
          applyGlow(item, item.level, item.color, 0.92);
        }
      }

      // 3) Grand Piano open lid pulse (+5 px upward bounce & golden shimmer)
      lidPulse = Math.max(0, lidPulse - dt * 1.4);
      const lidEase = Math.sin(lidPulse * Math.PI);
      for (const item of lidParts) {
        item.mesh.position.y = item.baseY + lidEase * 0.025;
        applyGlow(item, lidPulse, "#fee761", 0.88);
      }

      // 4) Organ Loft lamps
      for (const item of organLamps) {
        if (!item) continue;
        item.level = Math.max(0, item.level - dt * 1.6);
        applyGlow(item, item.level, item.color, 1.0);
      }

      // 5) Treble dome & resonance scoop rings
      if (trebleRing) {
        trebleRing.level = Math.max(0, trebleRing.level - dt * 1.8);
        applyGlow(trebleRing, trebleRing.level, trebleRing.color, 0.95);
      }
      if (scoopRing) {
        scoopRing.level = Math.max(0, scoopRing.level - dt * 1.5);
        applyGlow(scoopRing, scoopRing.level, scoopRing.color, 1.0);
      }

      // 6) Octave Arc 8-note meter (progressive gold/cyan + celebratory rainbow wave on completion)
      octaveCelebrate = Math.max(0, octaveCelebrate - dt);
      const t = nowMs / 1000;
      for (let i = 0; i < octaveNotes.length; i++) {
        const item = octaveNotes[i];
        if (!item) continue;
        if (octaveCelebrate > 0) {
          const wave = 0.5 + 0.5 * Math.sin(t * 14 - i * 0.85);
          const col = NOTE_COLOR[(i * 2 + Math.floor(t * 10)) % NOTE_COLOR.length];
          applyGlow(item, 0.35 + wave * 0.65, col, 1.0);
        } else if (i < octaveLit) {
          const pulse = 0.72 + 0.2 * Math.sin(t * 5 + i * 0.6);
          applyGlow(item, pulse, i >= 6 ? "#2ce8f5" : "#fee761", 0.95);
        } else {
          // Dim unlit octave notes gently so lit notes stand out crisply
          item.mat.emissive.copy(item.baseEmissive);
          item.mat.emissiveIntensity = item.baseI * 0.18;
        }
      }

      // 7) Balcony lamps: dark until lit, steady gold once lit, rainbow flash on the SYMPHONY bonus
      boothCelebrate = Math.max(0, boothCelebrate - dt);
      for (let i = 0; i < boothLamps.length; i++) {
        const item = boothLamps[i];
        if (!item) continue;
        if (boothCelebrate > 0) {
          const flash = 0.5 + 0.5 * Math.sin(t * 18 - i * 1.4);
          applyGlow(item, 0.4 + flash * 0.6, NOTE_COLOR[(i * 4 + Math.floor(t * 8)) % NOTE_COLOR.length], 1.0);
        } else if (i < boothLit) {
          applyGlow(item, 0.85 + 0.15 * Math.sin(t * 4 + i), "#fee761", 1.0);
        } else {
          item.mat.emissive.copy(item.baseEmissive);
          item.mat.emissiveIntensity = item.baseI * 0.12;
        }
      }
    },
  };
}
