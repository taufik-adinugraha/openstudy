import { defineConfig } from "astro/config";

// Case K app — El Niño and Indonesia's rice. Static build, served on its own (port 4338).
export default defineConfig({
  output: "static",
  base: "/elnino",
});
