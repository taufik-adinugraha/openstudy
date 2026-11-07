import { defineConfig } from "astro/config";

// The haze case's app: the smoke itself and the illness recorded under it. Static build, deployed on its own like every
// other case. Port 4335, base /haze since 7 November 2026 (the fire case moved to /fire on 6 November).
export default defineConfig({
  output: "static",
  base: "/haze",
});
