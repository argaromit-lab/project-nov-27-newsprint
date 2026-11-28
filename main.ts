import { copyFileSync, mkdirSync, readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const entry = join(dirname(fileURLToPath(import.meta.url)), 'entry.png');
const image = readFileSync(entry);

if (
  image.length < 33 ||
  image.length > 1_048_576 ||
  !image.subarray(0, 8).equals(Buffer.from([137, 80, 78, 71, 13, 10, 26, 10])) ||
  image.toString('ascii', 12, 16) !== 'IHDR' ||
  image.readUInt32BE(16) > 1024 ||
  image.readUInt32BE(20) > 1024
) {
  throw new Error('entry.png must be a PNG of at most 1024×1024 and 1 MiB.');
}

const output = process.env.MAKEFUN_OUTPUT_DIR || '/output';
mkdirSync(output, { recursive: true });
copyFileSync(entry, join(output, 'entry.png'));
