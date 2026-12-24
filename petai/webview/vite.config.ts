import { defineConfig } from "vite";
export default defineConfig({
  build: {
    target: "es2020",
    outDir: "petai_view/assets",
    emptyOutDir: true,
    lib: {
      entry: "ui/main.tsx",
      name: "PetAI",
      formats: ["iife"],
      fileName: () => "app.js",
      cssFileName: "style",
    },
    cssCodeSplit: false,
  },
  define: { "process.env.NODE_ENV": JSON.stringify("production") },
});
