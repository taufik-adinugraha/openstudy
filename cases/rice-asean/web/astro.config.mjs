import { defineConfig } from "astro/config";

// Rice Season Watch app — static build; served independently of every other case (port 4339).
export default defineConfig({
  output: "static",
  base: "/riceasean",
});
