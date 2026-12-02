import { resolve } from "node:path";
import tailwindcss from "@tailwindcss/vite";
import { defineConfig } from "vite";

// Django serves the built files under STATIC_URL ("/static/"), so Vite must use the same base.
export default defineConfig({
  base: "/static/",
  plugins: [tailwindcss()],
  build: {
    manifest: true, // django-vite reads dist/.vite/manifest.json to find the hashed file names
    outDir: "dist",
    rollupOptions: {
      // One entry per kind of page: every page loads "main"; the exam screen also loads "exam".
      input: {
        main: resolve(import.meta.dirname, "src/main.ts"),
        exam: resolve(import.meta.dirname, "src/exam/index.ts"),
      },
    },
  },
  server: { port: 5173, strictPort: true, cors: true },
});
