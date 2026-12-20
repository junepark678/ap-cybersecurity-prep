// Use the same non-executing extraction as desktop intake.
import { readRegular } from './check-no-python-files.mjs';
import { bundleType, extractAppImage } from './native-archive.mjs';

const [image, destination] = process.argv.slice(2);
try {
  const bytes = await readRegular(image);
  bundleType(image, bytes);
  extractAppImage(image, bytes, destination);
} catch (error) {
  console.error(error.message);
  process.exitCode = 1;
}
