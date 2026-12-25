// The Trainer's loader on its own, in a page (#526): the index, then every group pack, one line each.
import { createTrainerPackLoader, type TrainerPackError } from '../../src/content/trainer-packs';

const loader = createTrainerPackLoader();
const failed = (error: TrainerPackError) => error.code;

void loader.index()
  .then(async index => [index.content_version, ...await Promise.all(index.packs.map(
    async ({ id }) => `${id} ${await loader.pack(id).then(pack => pack.items.length, failed)}`))],
  error => [`index ${failed(error)}`])
  .then(lines => {
    const list = document.createElement('ul');
    list.append(...lines.map(line => Object.assign(document.createElement('li'), { textContent: line })));
    document.getElementById('app')!.append(list);
  });
