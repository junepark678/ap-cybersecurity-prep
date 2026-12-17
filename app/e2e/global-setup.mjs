import { cp, mkdir } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
export default async function globalSetup() {
  const destination = fileURLToPath(new URL(`file://${process.env.APCY_FILE_FIXTURE}/`));
  await mkdir(destination, { recursive: true });
  await cp(process.env.APCY_E2E_DIST ?? new URL('../dist/', import.meta.url), destination, { recursive: true });
}
