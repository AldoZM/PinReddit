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
- **Tables:** the default table is **Night City**. Tap the illustrated backglass at the top (or press `T`) to
  switch tables, or open `game.html?mesa=nocturna` / `?mesa=gemini`.

### What you see

- **Backglass and dot-matrix display:** like a 90s machine, an illustrated backglass sits on top of the
  amber dot-matrix score display. Every hit plays an animation, by importance: a small `+100` for bumpers
  and targets, a short banner for ramps and rails, a full-screen show for the big shots, and its own
  animation when you lose a ball or the game ends. The backglass lamps react too.
- **Lights:** bumpers flash when hit, and the rail lights up where the ball is riding.

### Night City table

- **Ramps:** the left ramp climbs to the dome and comes back to the left inlane; the U-turn ramp and the
  tower ramp reach the right manifold, where a diverter alternates the way down (diagonal to the left
  inlane or the right stack).
- **Hotel elevator:** shoot the hotel lobby to ride the glass elevator to the rooftop and down to the manifold.
- **Subway:** the crimson alley swallows the ball, runs it through the tunnel and pops it out of the red ring.
- **Outlane gates:** a neon gate guards each outlane. Each one saves the ball twice (cyan, then orange) and
  then drops; both come back up with the next ball.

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
| Night City: dome ramp | 1,500 |
| Night City: U-turn or tower ramp | 2,000 |
| Night City: subway | 3,000 |
| Night City: hotel elevator to the rooftop | 5,000 |

## Development

- `npm install`
- `npm run dev`: uploads the app and starts a playtest on the test subreddit; changes upload on save.
- `npm run build`, `npm run test:types`, `npm run lint`: build and checks.
- `node herramientas/sim_gemini.mjs 200 [gemini|nocturna]`: headless physics probe (a bot plays 200 balls
  and reports stuck balls, ramp completions and score).
- `node herramientas/sonda_lanzador.mjs nocturna`: where the ball goes for each plunger strength.
- `npm run build:itch`: standalone web build (Night City only, no Reddit server) zipped in
  `../itch/pindungeon-daily-itch.zip`, to let friends try the game on itch.io without a Reddit account.
- `python herramientas/convertir_bolas.py <PinDungeon>/PixelArtClaude/bolas/motor public/assets/bolas`:
  converts the PinDungeon ball designs into three.js textures.

Code layout: `src/client/splash.*` is the light card shown in the feed; `src/client/game.html` and
`src/client/pinball/` are the game (table physics in `fisicaGemini.js` and `mesaGemini.js`, drawing in
`juegoGemini.js`, score display in `marcador.js`); `src/server/` is the Devvit server.
