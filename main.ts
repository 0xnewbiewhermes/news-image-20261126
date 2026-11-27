import { copyFileSync, mkdirSync, statSync } from 'node:fs';
import { join } from 'node:path';

// Deterministic entrypoint for make.fun news-image-20261126
// Uses import.meta.dirname so execution from any working directory resolves entry.png reliably.
const sourceImage = join(import.meta.dirname, 'entry.png');
const outputDir = process.env.MAKEFUN_OUTPUT_DIR || '/output';
const targetImage = join(outputDir, 'entry.png');

mkdirSync(outputDir, { recursive: true });
copyFileSync(sourceImage, targetImage);

const { size } = statSync(targetImage);
if (size <= 0 || size > 1_048_576) {
  throw new Error(`Invalid output image size: ${size} bytes (must be 1..1048576)`);
}

