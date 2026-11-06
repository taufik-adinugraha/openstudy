import { defineConfig } from "astro/config";

// The fire case's app (the case folder keeps its old name, fire-haze) — static build; deployed independently of every
// other case. Port 4334, base /fire since 6 November 2026; /haze forwards here until the haze case takes that address.
export default defineConfig({
  output: "static",
  base: "/fire",
});
