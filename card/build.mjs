// Bundle the card into the integration, which serves it to the frontend.
import { rmSync } from "node:fs";
import * as esbuild from "esbuild";

rmSync("../custom_components/intouch2_spa/frontend/dist", { recursive: true, force: true });

const options = {
  entryPoints: ["src/intouch2-spa-card.js"],
  bundle: true,
  minify: true,
  format: "esm",
  splitting: true, // three.js goes in its own file, loaded only with the drawing
  chunkNames: "chunk-[hash]",
  target: "es2020",
  legalComments: "eof",
  outdir: "../custom_components/intouch2_spa/frontend/dist",
};

if (process.argv.includes("--watch")) {
  const ctx = await esbuild.context(options);
  await ctx.watch();
} else {
  await esbuild.build(options);
}
