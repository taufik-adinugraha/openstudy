import { defineConfig } from "astro/config";

// GDP cross-check app — static build; served independently of every other case (port 4337).
export default defineConfig({
  output: "static",
  base: "/gdp",
});
