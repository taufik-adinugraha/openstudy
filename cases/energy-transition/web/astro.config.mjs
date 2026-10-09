import { defineConfig } from "astro/config";

// energy app — where is Indonesia's energy transition happening? Province by province, from open data: clean
// power built, coal capacity and gas flaring (captive coal at the nickel parks included), access to electricity.
// Static build, served on its own (port 4342).
export default defineConfig({
  output: "static",
  base: "/energy",
});
