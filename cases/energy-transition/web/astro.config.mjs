import { defineConfig } from "astro/config";

// The electric-car app: how clean is an electric car in Indonesia, followed from the socket back to the power station and the
// nickel smelter, on the case's study of power plants province by province. Static build, served on its own (port 4342).
export default defineConfig({
  output: "static",
  base: "/electric-car",
});
