// Copy the rendered front page (entry.png, sitting next to this file)
// into the make.fun output directory and report its size.
//
// Usage: node main.ts  (or: npx tsx main.ts)
// Output dir: $MAKEFUN_OUTPUT_DIR, defaulting to /output.
import * as fs from "node:fs";
import * as path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const src = path.join(here, "entry.png");
const outDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
const dest = path.join(outDir, "entry.png");

if (!fs.existsSync(src)) {
  console.error(`missing source image: ${src}`);
  process.exit(1);
}

fs.mkdirSync(outDir, { recursive: true });
fs.copyFileSync(src, dest);

const srcBytes = fs.statSync(src).size;
const destBytes = fs.statSync(dest).size;
if (srcBytes !== destBytes) {
  console.error(`copy mismatch: ${srcBytes} vs ${destBytes} bytes`);
  process.exit(1);
}
console.log(`entry.png -> ${dest} (${destBytes} bytes)`);
