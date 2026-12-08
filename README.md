# PinDungeon Daily (PinReddit)

A daily 3D pinball game for Reddit, made from **PinDungeon** (a separate repository: AldoZM/PinDungeon).
It is the entry for **Reddit's Game of the Day 2026** (Devpost). The Devvit app is **`pindungeon-daily`**.

**How to play, features and development commands:** see [`pindungeon-daily/README.md`](pindungeon-daily/README.md).

## The idea

Every day there is one table for everyone, chosen by the date. You get 3 balls to set the best score, and the
post keeps a pinned comment where players reply with their best run (**SHARE MY BEST**). Six original
tables rotate: Night City, Neon City, Space Station, Jungle Temple, Crypt Table and Grand Piano.

## Ported from PinDungeon

PinDungeon is a 2D pinball roguelike in LÖVE/Lua. For this edition, its ball physics (flipper kick, wire
rails with height) was ported to JavaScript on planck.js, its pixel-art look became a three.js toon renderer
with a fixed palette, and its arcade font was reused for the menus and the dot-matrix display. Everything
else was built during the hackathon: the six 3D tables and their physics, the daily rotation, the Reddit
menu card, the pinned comment and score replies, the plunger with Skill Shot, combos, 37 ball designs and
the music of every table.

## Folders

- `pindungeon-daily/`: the Devvit Web app (three.js + planck.js). This is what is submitted.
- `Mapa3D/`: the tables in Blender (Python generators, `.blend`, `.glb` and the `_fisica.json` physics files).
- `Audio/`: sound effects and music (FL Studio projects and the scripts that build and render them).
- `MenuInicio/`: design of the menu card.
- `Mascota/`: Rubi, the mascot (pixel art).
- `docs/`: designs and plans.
- `prueba/`: the first technical test (a generic table); kept as a reference.

`BITACORA.md` is the author's work log, in Spanish.
