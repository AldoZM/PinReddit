// itch.io build of the game (to test with friends without a Reddit account): client only, with relative
// paths because itch serves the game from a subfolder, and game.html as index.html.
// Uso: npm run build:itch  ->  ../itch/pindungeon-daily-itch.zip
import { defineConfig } from "vite";
import { fileURLToPath } from "url";

const here = (p) => fileURLToPath(new URL(p, import.meta.url));

export default defineConfig({
  root: here("../src/client"),
  publicDir: here("../public"),
  base: "./",
  mode: "itch",
  build: {
    outDir: here("../../itch/build"),
    emptyOutDir: true,
    chunkSizeWarningLimit: 2000,
    rollupOptions: { input: { index: here("../src/client/game.html") } },
  },
});
