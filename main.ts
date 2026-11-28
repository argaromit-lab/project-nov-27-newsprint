import { copyFileSync, mkdirSync, readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const pngSignature = Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]);
const crcTable = new Uint32Array(256);

for (let n = 0; n < crcTable.length; n++) {
  let crc = n;
  for (let bit = 0; bit < 8; bit++) {
    crc = crc & 1 ? 0xedb88320 ^ (crc >>> 1) : crc >>> 1;
  }
  crcTable[n] = crc >>> 0;
}

function pngCrc(data: Buffer, start: number, end: number): number {
  let crc = 0xffffffff;
  for (let i = start; i < end; i++) {
    crc = crcTable[(crc ^ data[i]) & 0xff] ^ (crc >>> 8);
  }
  return (crc ^ 0xffffffff) >>> 0;
}

const entry = join(dirname(fileURLToPath(import.meta.url)), 'entry.png');
const image = readFileSync(entry);

if (
  image.length < 33 ||
  image.length >= 900_000 ||
  !image.subarray(0, 8).equals(pngSignature)
) {
  throw new Error('entry.png must be a complete 1024×1024 PNG smaller than 900 KB.');
}

let offset = pngSignature.length;
let hasHeader = false;
let hasImageData = false;
let hasEnd = false;

while (offset < image.length) {
  if (offset + 12 > image.length) {
    throw new Error('entry.png ends inside a PNG chunk.');
  }

  const length = image.readUInt32BE(offset);
  if (length > image.length - offset - 12) {
    throw new Error('entry.png contains a truncated PNG chunk.');
  }

  const dataStart = offset + 8;
  const dataEnd = dataStart + length;
  const chunkEnd = dataEnd + 4;
  const type = image.toString('ascii', offset + 4, dataStart);
  const expectedCrc = image.readUInt32BE(dataEnd);

  if (pngCrc(image, offset + 4, dataEnd) !== expectedCrc) {
    throw new Error(`entry.png has a bad ${type} chunk checksum.`);
  }

  if (!hasHeader) {
    if (type !== 'IHDR' || length !== 13) {
      throw new Error('entry.png must start with a valid IHDR chunk.');
    }
    const width = image.readUInt32BE(dataStart);
    const height = image.readUInt32BE(dataStart + 4);
    if (width !== 1024 || height !== 1024) {
      throw new Error('This edition must be exactly 1024×1024 pixels.');
    }
    hasHeader = true;
  } else if (type === 'IHDR') {
    throw new Error('entry.png contains more than one IHDR chunk.');
  }

  if (type === 'IDAT') hasImageData = true;
  if (type === 'IEND') {
    if (length !== 0 || !hasImageData || chunkEnd !== image.length) {
      throw new Error('entry.png must finish with one complete IEND chunk.');
    }
    hasEnd = true;
    break;
  }

  offset = chunkEnd;
}

if (!hasHeader || !hasImageData || !hasEnd) {
  throw new Error('entry.png must contain a complete PNG image and IEND chunk.');
}

const output = process.env.MAKEFUN_OUTPUT_DIR || '/output';
mkdirSync(output, { recursive: true });
copyFileSync(entry, join(output, 'entry.png'));
