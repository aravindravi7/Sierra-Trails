// Copies each prototype to dist/prototypes/<name>/ with only the files it uses, so every
// one can be uploaded to a static host on its own.
import { copyFile, mkdir, readFile, rm, writeFile } from 'node:fs/promises';
import { dirname, join, posix } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = fileURLToPath(new URL('..', import.meta.url));
const OUT = join(ROOT, 'dist', 'prototypes');

function* linksIn(text, path) {
  for (const [, link] of text.matchAll(/\bfrom '(\.[^']+)'/g)) yield posix.join(posix.dirname(path), link);
  for (const [link] of text.matchAll(/\b(?:media|fonts|shared)\/[\w-]+\.\w+/g)) yield link;
  for (const [, film] of text.matchAll(/'([\w-]+\.(?:mp4|webm))'/g)) yield `media/${film}`;
}

async function stage(name) {
  const done = new Set();

  async function add(path) {
    if (done.has(path)) return;
    done.add(path);
    const source = path.startsWith('calendar/')
      ? join(ROOT, 'src', 'lib', path)
      : join(ROOT, 'prototypes', path === 'index.html' ? `${name}.html` : path);
    const target = join(OUT, name, path);
    await mkdir(dirname(target), { recursive: true });
    if (!/\.(html|css|js)$/.test(path)) return copyFile(source, target);

    const text = (await readFile(source, 'utf8')).replaceAll('../../src/lib/calendar/', '../calendar/');
    await writeFile(target, text);
    for (const link of linksIn(text, path)) await add(link);
  }

  await rm(join(OUT, name), { recursive: true, force: true });
  await add('index.html');
  console.log(`dist/prototypes/${name}: ${done.size} files`);
}

for (const name of ['fly', 'film', 'day', 'map']) await stage(name);
