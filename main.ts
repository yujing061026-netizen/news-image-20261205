// Entry point for the news-image-20261205 poster (Node 22, stdlib only).
//
// What happens on every run:
//   1. make_poster.py redraws the 1024x1024 newspaper front page with PIL
//      (four illustration panels from assets/ plus DejaVu-typeset text) and
//      writes it to entry.png next to this file. Fixed copy, fixed geometry
//      and fixed JPEG quality, so re-running gives byte-identical output.
//   2. The result is checked against the submission gate: it must be a
//      JPEG, no larger than 1024x1024, and no bigger than 1 MiB.
//   3. It is copied to MAKEFUN_OUTPUT_DIR/entry.png (default /output).
// When python3 or PIL is unavailable the drawing step fails gracefully and
// the prebuilt entry.png shipped beside this file is used instead, so the
// entry still completes.
//
// Smoke test (run twice, the hashes must agree):
//   mkdir -p /tmp/ni5-out && MAKEFUN_OUTPUT_DIR=/tmp/ni5-out node main.ts

import { copyFileSync, existsSync, mkdirSync, readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { spawnSync } from 'node:child_process';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const BYTE_CAP = 1_048_576; // 1 MiB
const SIDE_CAP = 1024;

const baseDir = dirname(fileURLToPath(import.meta.url));
const drawer = join(baseDir, 'make_poster.py');
const localCopy = join(baseDir, 'entry.png');
const destinationDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const destination = join(destinationDir, 'entry.png');

main();

function main(): void {
  // 1. Redraw the poster from code; fall back to the shipped file on failure.
  const outcome = spawnSync('python3', [drawer], { cwd: baseDir, encoding: 'utf8' });
  if (outcome.status === 0) {
    const note = (outcome.stdout ?? '').trim();
    if (note) console.log(note);
  } else {
    console.error(
      `warning: make_poster.py exited with status ${outcome.status}; ` +
        'using the prebuilt entry.png instead',
    );
    const tail = (outcome.stderr ?? '').trim().split('\n').slice(-3).join('\n');
    if (tail) console.error(tail);
  }

  if (!existsSync(localCopy)) {
    console.error(`missing file: ${localCopy}`);
    process.exit(1);
  }

  // 2. Gate checks: size cap, then JPEG frame dimensions.
  const payload = readFileSync(localCopy);
  if (payload.length > BYTE_CAP) {
    console.error(`entry.png is ${payload.length} bytes, over the ${BYTE_CAP} byte limit`);
    process.exit(1);
  }
  const dims = readJpegSize(payload);
  if (dims === null) {
    console.error('entry.png is not a readable JPEG (need SOI followed by a frame header)');
    process.exit(1);
  }
  if (dims.width > SIDE_CAP || dims.height > SIDE_CAP) {
    console.error(
      `entry.png is ${dims.width}x${dims.height}, over the ${SIDE_CAP}x${SIDE_CAP} limit`,
    );
    process.exit(1);
  }

  // 3. Publish, then prove the copy is byte-identical by hashing both files
  // (a size check alone would miss a corrupted copy of the same length).
  mkdirSync(destinationDir, { recursive: true });
  copyFileSync(localCopy, destination);
  const sourceHash = createHash('sha256').update(payload).digest('hex');
  const landedHash = createHash('sha256').update(readFileSync(destination)).digest('hex');
  if (landedHash !== sourceHash) {
    console.error(`copy mismatch: destination hash ${landedHash} != source hash ${sourceHash}`);
    process.exit(1);
  }
  // Re-parse the delivered file itself, so a bad write cannot slip past.
  const deliveredDims = readJpegSize(readFileSync(destination));
  if (deliveredDims === null || deliveredDims.width !== dims.width || deliveredDims.height !== dims.height) {
    console.error('delivered entry.png failed the JPEG re-check after copying');
    process.exit(1);
  }
  console.log(`wrote entry.png (${payload.length} bytes, ${dims.width}x${dims.height}) to ${destination}`);
}

// Read a JPEG's pixel dimensions by walking its markers to the first frame
// header (SOFn). Returns null when the bytes are not a JPEG or no frame
// header shows up before the scan data begins.
function readJpegSize(buf: Buffer): { width: number; height: number } | null {
  if (buf.length < 4 || buf[0] !== 0xff || buf[1] !== 0xd8) return null;
  let cursor = 2;
  while (cursor + 1 < buf.length) {
    if (buf[cursor] !== 0xff) return null;
    const tag = buf[cursor + 1];
    if (tag === 0xd9 || tag === 0xda) return null; // end marker / scan data
    if (tag === 0x01 || (tag >= 0xd0 && tag <= 0xd7)) {
      cursor += 2; // standalone marker, no length field
      continue;
    }
    if (cursor + 4 > buf.length) return null;
    const segment = buf.readUInt16BE(cursor + 2);
    const isFrame = tag >= 0xc0 && tag <= 0xcf && tag !== 0xc4 && tag !== 0xc8 && tag !== 0xcc;
    if (isFrame) {
      if (cursor + 9 > buf.length) return null;
      return { width: buf.readUInt16BE(cursor + 7), height: buf.readUInt16BE(cursor + 5) };
    }
    cursor += 2 + segment;
  }
  return null;
}
