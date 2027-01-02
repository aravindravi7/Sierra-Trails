// Copies the website (home, booking and weekend kit) to dist/site/ and each earlier design to
// dist/prototypes/<name>/, with only the files they use, so every one can be uploaded to a
// static host on its own.
import { copyFile, mkdir, readdir, readFile, rm, writeFile } from 'node:fs/promises';
import { dirname, join, posix } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = fileURLToPath(new URL('..', import.meta.url));
const OUT = join(ROOT, 'dist');
const media = await readdir(join(ROOT, 'prototypes', 'media'));

function* linksIn(text, path) {
  for (const [, link] of text.matchAll(/\bfrom '(\.[^']+)'/g)) yield posix.join(posix.dirname(path), link);
  for (const [link] of text.matchAll(/\b(?:media|fonts|shared)\/[\w-]+\.\w+/g)) yield link;
  for (const [, film] of text.matchAll(/'([\w-]+\.(?:mp4|webm))'/g)) yield `media/${film}`;
  // A page that builds numbered names itself says so in a comment, such as media/kit-seq-*.webp.
  for (const [, start, end] of text.matchAll(/\bmedia\/([\w-]+-)\*(\.\w+)/g)) yield* media.filter((name) => name.startsWith(start) && name.endsWith(end)).map((name) => `media/${name}`);
}

/** pages: { the file's name in the copy: the page it comes from } */
async function stage(name, pages) {
  const done = new Set();

  async function add(path) {
    if (done.has(path)) return;
    done.add(path);
    const source = /^(calendar|menu)\//.test(path)
      ? join(ROOT, 'src', 'lib', path)
      : join(ROOT, 'prototypes', pages[path] ?? path);
    const target = join(OUT, name, path);
    await mkdir(dirname(target), { recursive: true });
    if (!/\.(html|css|js)$/.test(path)) return copyFile(source, target);

    const text = (await readFile(source, 'utf8')).replaceAll('../../src/lib/', '../');
    await writeFile(target, text);
    for (const link of linksIn(text, path)) await add(link);
  }

  await rm(join(OUT, name), { recursive: true, force: true });
  for (const page of Object.keys(pages)) await add(page);
  console.log(`dist/${name}: ${done.size} files`);
}

await stage('site', { 'index.html': 'index.html', 'book.html': 'book.html', 'kit.html': 'kit.html' });
for (const name of ['fly', 'film', 'day', 'map', 'wall', 'drive']) await stage(join('prototypes', name), { 'index.html': `${name}.html` });
