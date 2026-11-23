// Build del juego para itch.io (probar con amigos sin cuenta de Reddit): solo el cliente, con rutas
// relativas porque itch sirve el juego desde una subcarpeta, y game.html como index.html.
// Uso: npm run build:itch  ->  ../itch/pindungeon-daily-itch.zip
import { defineConfig } from "vite";
import { fileURLToPath } from "url";

const aqui = (p) => fileURLToPath(new URL(p, import.meta.url));

export default defineConfig({
  root: aqui("../src/client"),
  publicDir: aqui("../public"),
  base: "./",
  mode: "itch",
  build: {
    outDir: aqui("../../itch/build"),
    emptyOutDir: true,
    chunkSizeWarningLimit: 2000,
    rollupOptions: { input: { index: aqui("../src/client/game.html") } },
  },
});
