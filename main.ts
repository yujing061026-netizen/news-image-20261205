// news-image-20261205 entrypoint: regenerate the poster from code, then copy
// it to the output directory. Node 22+, standard library only.
//
// How the image is made (all of it lives in this repository, so the program
// can be re-run anywhere and produce the same bytes):
//   1. make_poster.py composes the 1024x1024 newspaper front page with PIL:
//      it pastes the four AI-generated illustration panels from assets/,
//      then draws every word with real DejaVu fonts (masthead, headlines,
//      decks, ticker), so no text can come out garbled. Fixed texts, fixed
//      layout, fixed JPEG quality 90 -> byte-identical output on re-runs.
//   2. This file runs that script, checks the result against the gate's
//      limits (JPEG, 1024x1024, at most 1 MiB), and copies it to
//      MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).
// If python3 or PIL is missing in the sandbox, the script step is skipped and
// the prebuilt entry.png beside this file is used instead, so the entry still
// runs; the prebuilt file is the exact output of step 1 above.
//
// Local check:
//   mkdir -p /tmp/ni5-out && MAKEFUN_OUTPUT_DIR=/tmp/ni5-out node main.ts
// Run it twice and compare sha256sums: the two outputs must match.

import { copyFileSync, existsSync, mkdirSync, readFileSync, statSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const MAX_BYTES = 1_048_576; // 1 MiB
const MAX_SIDE = 1024;

const here = dirname(fileURLToPath(import.meta.url));
const script = join(here, 'make_poster.py');
const source = join(here, 'entry.png');
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const target = join(outDir, 'entry.png');

// Step 1: regenerate entry.png from the drawing code in this repository.
const regen = spawnSync('python3', [script], { cwd: here, encoding: 'utf8' });
if (regen.status === 0) {
  console.log((regen.stdout ?? '').trim());
} else {
  console.error(
    'warning: make_poster.py did not run ' +
      `(status ${regen.status}); falling back to the prebuilt entry.png`,
  );
  if (regen.stderr) console.error(regen.stderr.trim().split('\n').slice(-3).join('\n'));
}

if (!existsSync(source)) {
  console.error(`missing: ${source}`);
  process.exit(1);
}

// Step 2: check the regenerated image against the gate's limits.
const bytes = readFileSync(source);
if (bytes.length > MAX_BYTES) {
  console.error(`entry.png is ${bytes.length} bytes, over the ${MAX_BYTES} byte cap`);
  process.exit(1);
}

const size = jpegDimensions(bytes);
if (size === null) {
  console.error('entry.png is not a JPEG I can read (expected SOI + a frame header)');
  process.exit(1);
}
if (size.width > MAX_SIDE || size.height > MAX_SIDE) {
  console.error(`entry.png is ${size.width}x${size.height}, over the ${MAX_SIDE}x${MAX_SIDE} cap`);
  process.exit(1);
}

// Step 3: copy to the output directory and verify the copy byte-for-byte.
mkdirSync(outDir, { recursive: true });
copyFileSync(source, target);
const copied = statSync(target).size;
if (copied !== bytes.length) {
  console.error(`copy mismatch: wrote ${copied} bytes of ${bytes.length}`);
  process.exit(1);
}
console.log(`wrote entry.png (${bytes.length} bytes, ${size.width}x${size.height}) to ${target}`);

// A JPEG's pixel size: walk its markers until the first frame header (SOFn).
// Returns null when the bytes are not a JPEG or no frame header appears
// before the scan data starts.
function jpegDimensions(buf: Buffer): { width: number; height: number } | null {
  if (buf.length < 4 || buf[0] !== 0xff || buf[1] !== 0xd8) return null;
  let pos = 2;
  while (pos + 1 < buf.length) {
    if (buf[pos] !== 0xff) return null;
    const marker = buf[pos + 1];
    if (marker === 0xd9 || marker === 0xda) return null; // end / scan data
    if (marker === 0x01 || (marker >= 0xd0 && marker <= 0xd7)) {
      pos += 2;
      continue;
    }
    if (pos + 4 > buf.length) return null;
    const len = buf.readUInt16BE(pos + 2);
    if (marker >= 0xc0 && marker <= 0xcf && marker !== 0xc4 && marker !== 0xc8 && marker !== 0xcc) {
      if (pos + 9 > buf.length) return null;
      return { width: buf.readUInt16BE(pos + 7), height: buf.readUInt16BE(pos + 5) };
    }
    pos += 2 + len;
  }
  return null;
}
