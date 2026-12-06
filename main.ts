// news-image-20261206 entry (Node 22, standard library only).
//
// The entry's picture is the entry.png sitting next to this file; the
// program copies it to the output directory the grader reads.
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
//
// The picture itself is drawn by draw_entry.py (Pillow, no network, no
// clock), so running this program twice writes the same bytes twice.

import {
  copyFileSync,
  existsSync,
  fstatSync,
  mkdirSync,
  openSync,
  closeSync,
  readSync,
  statSync,
} from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));
const OUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const SOURCE = join(HERE, "entry.png");
const TARGET = join(OUT_DIR, "entry.png");

// Gate limits for the picture, from the competition's rules.
const MAX_BYTES = 1_048_576;
const MAX_SIDE = 1024;

// Fail clearly when the picture is missing instead of crashing inside
// the copy with a bare ENOENT.
if (!existsSync(SOURCE)) {
  console.error(`entry.png not found next to main.ts (looked for ${SOURCE})`);
  process.exit(1);
}

// The grader may hand us a fresh output directory, so create it rather
// than assuming the caller ran mkdir -p first.
mkdirSync(OUT_DIR, { recursive: true });

copyFileSync(SOURCE, TARGET);

// A copy that silently truncates would hand the grader a broken picture,
// so confirm the target landed with the same byte count as the source.
const copiedSize = statSync(TARGET).size;
const sourceSize = statSync(SOURCE).size;
if (copiedSize !== sourceSize) {
  console.error(
    `entry.png copy is ${copiedSize} bytes, expected ${sourceSize} bytes; refusing to hand the grader a truncated picture`,
  );
  process.exit(1);
}

// Warn on stderr about any gate limit the picture breaks. The gate itself
// decides; this is only a local heads-up before submitting.
for (const problem of checkPicture(SOURCE)) console.error(problem);

/** One warning line per gate limit the picture at `path` breaks. */
function checkPicture(path: string): string[] {
  const fd = openSync(path, "r");
  let size: number;
  let head: Buffer;
  try {
    size = fstatSync(fd).size;
    head = Buffer.alloc(Math.min(size, 4 * 1024 * 1024));
    head = head.subarray(0, readSync(fd, head, 0, head.length, 0));
  } finally {
    closeSync(fd);
  }
  const dims = readDimensions(head);
  const problems: string[] = [];
  const pretty = (v: number) => v.toLocaleString("en-US");
  if (size > MAX_BYTES) {
    problems.push(`entry.png is ${pretty(size)} bytes, over the ${pretty(MAX_BYTES)} cap`);
  }
  if (dims === null) {
    problems.push("entry.png is not a PNG or JPEG whose size can be read");
  } else if (dims.w > MAX_SIDE || dims.h > MAX_SIDE) {
    problems.push(`entry.png is ${dims.w}x${dims.h}, over the ${MAX_SIDE}x${MAX_SIDE} cap`);
  }
  return problems;
}

/** Width and height from a PNG IHDR or a JPEG frame header, else null. */
function readDimensions(b: Uint8Array): { w: number; h: number } | null {
  const u16 = (at: number) => (b[at]! << 8) | b[at + 1]!;
  const u32 = (at: number) =>
    (((b[at]! << 24) | (b[at + 1]! << 16) | (b[at + 2]! << 8) | b[at + 3]!) >>> 0);
  const pngMagic = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  if (
    b.length >= 24 &&
    pngMagic.every((v, i) => b[i] === v) &&
    String.fromCharCode(...b.subarray(12, 16)) === "IHDR"
  ) {
    return { w: u32(16), h: u32(20) };
  }
  if (b.length < 3 || b[0] !== 0xff || b[1] !== 0xd8 || b[2] !== 0xff) return null;
  // JPEG: walk the segments until a frame header (SOF) gives the size.
  let at = 2;
  while (at + 9 <= b.length && b[at] === 0xff) {
    const marker = b[at + 1]!;
    if (marker === 0xff) {
      at += 1;
    } else if (marker === 0x01 || (marker >= 0xd0 && marker <= 0xd8)) {
      at += 2;
    } else if (marker >= 0xc0 && marker <= 0xcf && marker !== 0xc4 && marker !== 0xc8 && marker !== 0xcc) {
      return { w: u16(at + 7), h: u16(at + 5) };
    } else if (marker === 0xd9 || marker === 0xda) {
      return null;
    } else {
      at += 2 + u16(at + 2);
    }
  }
  return null;
}
