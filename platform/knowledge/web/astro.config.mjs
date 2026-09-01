import { defineConfig } from "astro/config";

// Platform demo — knowledge assistant. Static shell; talks to the local API.
export default defineConfig({
  output: "static",
  // Beneath /lab: Provenance is an FMV product, not part of the open research
  // venue at the root of this domain, and the two are kept visibly apart.
  base: "/lab/knowledge",
});
