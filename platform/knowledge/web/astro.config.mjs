import { defineConfig } from "astro/config";

// Platform demo — knowledge assistant. Static shell; talks to the local API.
export default defineConfig({
  output: "static",
  base: "/knowledge",
});
