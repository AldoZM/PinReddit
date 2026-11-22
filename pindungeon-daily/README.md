# PinDungeon Daily

A daily pinball game that runs inside a Reddit post, built with Devvit Web, three.js and planck.js.
It is the Reddit edition of **PinDungeon**, a dungeon pinball roguelike: a 3D table drawn as pixel art
with a toon look, with ball physics, wire rails and ramps with real height.

> Work in progress for Reddit's Game of the Day 2026. The daily loop (one table per day for everyone,
> a daily leaderboard, sharing your score as a comment and streaks) is being built next.

## How to play

- You have **3 balls**. Score as many points as you can before the last one drains.
- **Desktop:** `Z` or `←` left flipper, `M`, `/` or `→` right flipper, hold and release `Space` to launch.
  `B` changes the ball design.
- **Mobile:** tap the left or right half of the screen for each flipper. When the ball is waiting in the
  launch lane, hold the right half and release to launch.
- When the game is over, press `Space` or tap to play again.

### Scoring (first version)

| Target | Points |
|---|---|
| Bumper | 100 |
| Slingshot | 10 |
| Target (chests, hazards, medals) | 250 |
| Kickout | 1,000 |
| Crypt ramp to the lock | 2,500 |
| Balcony ramp | 10,000 |
| Ball coming back down a wire rail | 500 |

## Development

- `npm install`
- `npm run dev`: uploads the app and starts a playtest on the test subreddit; changes upload on save.
- `npm run build`, `npm run test:types`, `npm run lint`: build and checks.
- `node herramientas/sim_gemini.mjs 200`: headless physics probe (a bot plays 200 balls and reports stuck
  balls, ramp completions and score).
- `python herramientas/convertir_bolas.py <PinDungeon>/PixelArtClaude/bolas/motor public/assets/bolas`:
  converts the PinDungeon ball designs into three.js textures.

Code layout: `src/client/splash.*` is the light card shown in the feed; `src/client/game.html` and
`src/client/pinball/` are the game (table physics in `fisicaGemini.js` and `mesaGemini.js`, drawing in
`juegoGemini.js`, score display in `marcador.js`); `src/server/` is the Devvit server.
