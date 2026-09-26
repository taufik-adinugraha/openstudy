import { defineConfig } from "astro/config";

// air-asean app — can a model trained on Thailand's monitors estimate daily PM2.5 in Southeast Asian
// cities it has never seen? Static build, served on its own (port 4341).
export default defineConfig({
  output: "static",
  base: "/airasean",
});
