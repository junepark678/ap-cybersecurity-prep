// A stub until #531: it shows the loaded index and whether each pack loads, so that the build can be proved.
import { render } from 'preact';
import { createTrainerPackLoader, type TrainerPackError } from '../content/trainer-packs';

export async function mountTrainer(root: HTMLElement): Promise<void> {
  const loader = createTrainerPackLoader();
  const failed = (error: TrainerPackError) => error.code;
  const lines = await loader.index().then(async index => [index.content_version, ...await Promise.all(index.packs.map(
    async ({ id }) => `${id} ${await loader.pack(id).then(pack => pack.items.length, failed)}`))], error => [`index ${failed(error)}`]);
  render(<main><ul>{lines.map(line => <li key={line}>{line}</li>)}</ul></main>, root);
}
