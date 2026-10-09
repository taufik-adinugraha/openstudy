import { defineConfig } from "astro/config";

// readiness app: which regencies are ready for the energy transition? Three parts of readiness (clean-energy
// initiatives, economic resilience, government capacity) for 514 regencies and cities, 2021 and 2024, from free
// government data only. Static build, served on its own (port 4343).
export default defineConfig({
  output: "static",
  base: "/readiness",
});
