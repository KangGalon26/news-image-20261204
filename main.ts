// Friday 4 December 2026 news image — entry program (Node 22, stdlib only).
//
// draw.py renders the picture once and stores it beside this file as
// entry.png. At grading time there is no network and nothing to install,
// so this program's whole job is to place those exact bytes where the
// grader looks: /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png
// when testing locally).
//
// Local run:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";

const source = new URL("./entry.png", import.meta.url);
const bytes = readFileSync(source);

// Gate rules, checked here so a bad file fails with a clear message
// instead of a silent zero: PNG signature, size cap, dimension cap.
const PNG_SIGNATURE = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
const signatureOk = PNG_SIGNATURE.every((value, index) => bytes[index] === value);
if (!signatureOk) {
  console.error("entry.png does not start with the PNG signature");
  process.exit(1);
}
if (bytes.length > 1048576) {
  console.error(`entry.png is ${bytes.length} bytes; the cap is 1048576`);
  process.exit(1);
}
// IHDR is the first chunk: width and height are big-endian u32s at 16/20.
const width = bytes.readUInt32BE(16);
const height = bytes.readUInt32BE(20);
if (width > 1024 || height > 1024) {
  console.error(`entry.png is ${width}x${height}; the cap is 1024x1024`);
  process.exit(1);
}

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
mkdirSync(outDir, { recursive: true });
const target = join(outDir, "entry.png");
copyFileSync(source, target);

// The grader runs this twice and compares bytes, so confirm the copy
// landed whole before reporting success.
const written = statSync(target).size;
if (written !== bytes.length) {
  console.error(`copied ${written} of ${bytes.length} bytes to ${target}`);
  process.exit(1);
}

console.log(`wrote ${target} (${written} bytes, ${width}x${height})`);
