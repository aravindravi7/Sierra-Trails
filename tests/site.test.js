import assert from 'node:assert/strict';
import { readdirSync, readFileSync } from 'node:fs';
import test from 'node:test';
import { fileURLToPath } from 'node:url';
import { freeWeekends } from '../prototypes/shared/free.js';
import { people, pictures } from '../prototypes/shared/kit.js';
import { spaces } from '../prototypes/shared/spaces.js';

const ROOT = fileURLToPath(new URL('../prototypes/', import.meta.url));
const PAGES = ['index.html', 'book.html', 'kit.html'];
const read = (name) => readFileSync(ROOT + name, 'utf8');
const files = new Set(['media', 'fonts', 'shared'].flatMap((folder) => readdirSync(ROOT + folder).map((name) => `${folder}/${name}`)));

test('every picture, font and script the site names is there', () => {
  for (const name of [...PAGES, 'shared/spaces.js', 'shared/kit.js', 'shared/tour.js', 'shared/site.css']) {
    const missing = [...read(name).matchAll(/\b(?:media|fonts|shared)\/[\w-]+\.\w+/g)].map(([file]) => file).filter((file) => !files.has(file));
    assert.deepEqual(missing, [], name);
  }
  const photos = spaces.flatMap((space) => space.photos.flat()).flatMap(({ small, large }) => [small, large]);
  assert.deepEqual(photos.filter((file) => !files.has(file)), []);
});

test('links between the pages lead to a page, and to a place on it', () => {
  const ids = Object.fromEntries(PAGES.map((page) => [page, new Set([...read(page).matchAll(/\bid="([\w-]+)"/g)].map(([, id]) => id))]));
  for (const page of PAGES) {
    for (const [, target, place] of read(page).matchAll(/href="([\w-]+\.html)?(?:\?[^"#]*)?(?:#([\w-]+))?"/g)) {
      const to = target ?? page;
      assert.ok(PAGES.includes(to), `${page} links to ${to}`);
      if (place) assert.ok(ids[to].has(place), `${page} links to ${to}#${place}`);
    }
  }
});

test('every photo on the site has words for people who can’t see it', () => {
  for (const { name, photos } of spaces) for (const { alt, caption } of photos.flat()) assert.ok(alt && caption, name);
  for (const page of PAGES) for (const [tag] of read(page).matchAll(/<img\b[^>]*>/g)) assert.match(tag, /\balt(="|>|\s)/, `${page}: ${tag.slice(0, 80)}`);
});

test('free weekends run from Friday to Sunday, soonest first', () => {
  const weekends = freeWeekends(4);
  assert.deepEqual(weekends.map(({ checkIn }) => checkIn), weekends.map(({ checkIn }) => checkIn).toSorted());
  for (const { checkIn, checkOut, label } of weekends) {
    assert.equal(new Date(`${checkIn}T00:00:00Z`).getUTCDay(), 5);
    assert.equal(new Date(`${checkOut}T00:00:00Z`).getUTCDay(), 0);
    assert.match(label, /^\d+(–\d+ \w{3}| \w{3} – \d+ \w{3})$/);
  }
});

test('the kit fits inside its photo and has a figure for every guest', () => {
  assert.equal(people.length, 16);
  for (const [name, { x, y, w, h }] of Object.entries(pictures)) assert.ok(x >= 0 && y >= 0 && x + w <= 8066 && y + h <= 4538, name);
});
