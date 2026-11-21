import { resolve } from "path";
export default {
  base: "./",
  build: { rollupOptions: { input: { main: resolve("index.html"), mapa3d: resolve("mapa3d.html") } } },
};
