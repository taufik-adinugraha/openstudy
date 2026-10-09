import { defineConfig } from "astro/config";

// energy app — where is Indonesia's energy transition actually happening? Province by province, from open
// data: clean power built, coal burned (captive coal at the nickel parks included), people connected.
// Static build, served on its own (port 4342).
export default defineConfig({
  output: "static",
  base: "/energy",
});
