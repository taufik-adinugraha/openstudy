import { defineConfig } from "astro/config";

// The transport case's app: "Is public transport winning in Greater Jakarta?" Static build, served on its own (port
// 4344 in development), at /transport. The old access study's address, /transit/, forwards to its access chapter.
export default defineConfig({
  output: "static",
  base: "/transport",
  devToolbar: { enabled: false },
});
