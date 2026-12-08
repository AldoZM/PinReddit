# PinDungeon Daily

A daily 3D pinball game that runs inside a Reddit post. Every day there is a new table for everyone, one
score to beat, and a way to show your best run to the rest of the thread.

Built with Devvit Web, three.js and planck.js for Reddit's Game of the Day 2026. It is the Reddit edition of
**PinDungeon**, a pinball roguelike by the same author: the ball physics, the pixel-art look and the arcade
font come from there, and everything else (the six tables, the daily loop, the menus, the 37 balls and the
music) was made for this edition.

## How to play

1. Open the post and tap **PLAY**.
2. Tap the red **DAILY** button to play today's table, or pick any table under **FREE PLAY** and tap **GO**.
3. You have **3 balls**. Score as many points as you can before the last one drains.
4. Your best Daily score is saved for that post. Open **RECORD** and tap **SHARE MY BEST** to reply with it
   under the post's pinned comment, so everyone can compare scores.

### Controls

- **Phone:** tap the left or right half of the screen for each flipper. While the ball waits in the launch
  lane, hold the right half to charge the plunger and release to launch.
- **Computer:** click the table first (Reddit only gives the keyboard to the game after a click).
  - `Z` or `←`: left flipper.
  - `M`, `/` or `→`: right flipper.
  - Hold and release `Space`: charge and launch.
  - `N`: music on or off.
- When the game is over, tap or press `Space` to play again.

### Scoring

- **Skill Shot:** the plunger charges from 0 to 100%. Release it between **72 and 84%** on the first launch
  of each ball for **+1,500**. The LEDs on the right rail and the score display show the charge.
- **Bumpers, slingshots and targets** score small points; **ramps, rails, kickouts and locks** score big ones
  (1,000 to 15,000).
- **Combos:** hits close together build a combo (warm, hot and fever). The LEDs on the left rail empty as the
  combo timer runs out, and a summary shows when it ends.
- **Outlane gates:** on most tables a neon gate guards each outlane and saves the ball twice per ball.
- The dot-matrix display above the table shows your score and a bar towards your record,
  with an animation for every big shot.

## The six tables

One table per day, in rotation (it changes at midnight UTC). A post keeps the table of the day it was
created, so all scores in a post are on the same table.

- **Night City:** a city at night. Dome ramp, U-turn and tower ramps with a diverter, a hotel elevator to
  the rooftop and a subway that swallows the ball and returns it.
- **Neon City:** a cyber city with three neon bumpers, a spinner, a tower lock and a kickout.
- **Space Station:** reactor bumpers, an orbital core, a spinner and a kickout.
- **Jungle Temple:** tiki bumpers, a stone golem, a spinner and a kickout.
- **Crypt Table:** a crypt with a lock ramp, a balcony ramp and wire rails back to the flippers.
- **Grand Piano:** a music table with a treble clef spiral, a harp ramp, an organ bridge and a keyboard ramp.
  Light the 8 notes for the octave bonus, and lock the ball in the box for the symphony (15,000).

Each table has its own music.

## Balls

Open **BALLS** to choose how your ball looks: 37 designs (a full pool set, sports balls, planets, a black
hole and glass balls with liquid inside). **RANDOM** picks one for you. The ball changes only the look, never
the physics.

## Reddit features

- **Interactive post:** the post shows a light menu card in the feed; the game opens from it.
- **Daily table per post:** a moderator creates the post from the subreddit menu (**Create a new post**), and
  the post stores the table of its day.
- **Pinned comment and score replies:** the app pins one comment per post, and **SHARE MY BEST** posts your
  score as a reply from your own account, after you confirm the exact text.
- **Your username** is shown in the menu, and Redis keeps one pinned comment per post.

## Development

- `npm install`
- `npm run dev`: uploads the app and starts a playtest on r/pindungeon_daily_dev; changes upload on save.
- `npm run build`, `npm run test:types`, `npm run lint`: build and checks.
- `npm run test:unit`: unit tests. `npm run test:physics`: headless physics checks on every table.
- `node tools/sim_table.mjs 200 <table>`: a bot plays 200 balls and reports stuck balls, ramp
  completions and score.
- `npm run build:itch`: a standalone web build without the Reddit server, zipped in `../itch/`.

Code layout:

- `src/client/splash.*`: the menu card shown in the post (PLAY, BALLS, RECORD, SHARE).
- `src/client/game.html` and `src/client/pinball/`: the game (physics, tables, drawing, score display, sound).
- `src/server/`: the Devvit server (post creation, pinned comment, score replies).
- `src/shared/tables.ts`: the six tables and the daily rotation.

## License

BSD-3-Clause. All tables, balls, music and art are original to this project.
