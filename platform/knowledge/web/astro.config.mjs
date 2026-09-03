import { defineConfig } from "astro/config";

// Platform demo — knowledge assistant. Static shell; talks to the local API.
export default defineConfig({
  output: "static",
  // ROOT, because this app has its own hostname. The separation from the research
  // venue is now done by domain — ops/serve-static gives it its own nginx server
  // block and its own root at /srv/provenance — so a /lab prefix is no longer what
  // keeps the two apart, it is just a path that nothing serves. Leaving it here was
  // the last unfinished step of that migration: the build asked for
  // /lab/knowledge/_astro/*.css while the files sat at /_astro/*.css, so the page
  // arrived with no stylesheet and no script and sat on "connecting…" forever.
  base: "/",
});
