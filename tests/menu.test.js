import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { afterEach, mock, test } from 'node:test';
import { GET } from '../api/menu.js';
import { readMenu } from '../src/lib/menu/menu.js';

const saved = await readFile(new URL('../prototypes/shared/menu.csv', import.meta.url), 'utf8');

afterEach(() => {
  delete process.env.MENU_SHEET_URL;
  delete process.env.MENU_SHOW_PRICES;
  mock.restoreAll();
});

test('the saved menu has all seventy dishes in eight groups', () => {
  const menu = readMenu(saved);
  assert.deepEqual(menu.map(({ group, dishes }) => [group, dishes.length]), [
    ['Breakfast', 12], ['Snacks', 11], ['Barbecue', 5], ['Chicken', 9], ['Beef and pork', 8], ['Egg and vegetables', 8], ['Rice', 8], ['Breads', 9],
  ]);
  const dishes = menu.flatMap((g) => g.dishes);
  assert.ok(dishes.every((d) => d.price === null && ['veg', 'egg', 'meat'].includes(d.kind)));
  assert.equal(new Set(menu.flatMap((g) => g.dishes.map((d) => g.group + d.dish))).size, 70);
});

test('reads what people really type into a sheet', () => {
  const menu = readMenu('\uFEFFGroup,Dish,Details,Kind,Price,Show\r\nRice,"Ghee rice, plain","He said ""more""",VEG,"₹1,200",\r\nRice,Hidden,,veg,10,No\r\n,,,,,\r\nRice,Fish curry,,fish,300,yes\r\n');
  assert.deepEqual(menu, [{ group: 'Rice', dishes: [
    { dish: 'Ghee rice, plain', details: 'He said "more"', kind: 'veg', price: 1200 },
    { dish: 'Fish curry', details: '', kind: 'meat', price: 300 },
  ] }]);
});

test('a changed sheet shows up, and a broken one falls back to the saved menu', async () => {
  process.env.MENU_SHEET_URL = 'https://docs.example/sheet.csv';
  mock.method(console, 'error', () => {});
  const answer = async (reply) => {
    mock.method(globalThis, 'fetch', reply);
    return (await (await GET()).json()).menu;
  };
  assert.equal((await answer(async () => new Response('group,dish\nSoup,Tomato soup')))[0].dishes[0].dish, 'Tomato soup');
  for (const broken of [async () => new Response('', { status: 500 }), async () => new Response('<html>Sign in</html>'), async () => { throw new Error('offline'); }]) {
    assert.equal((await answer(broken)).length, 8);
  }
});

test('prices stay on the server until the owner decides to show them', async () => {
  process.env.MENU_SHEET_URL = 'https://docs.example/sheet.csv';
  mock.method(globalThis, 'fetch', async () => new Response('group,dish,kind,price\nSoup,Tomato soup,veg,120'));
  const dish = async () => (await (await GET()).json()).menu[0].dishes[0];
  assert.equal('price' in (await dish()), false);
  process.env.MENU_SHOW_PRICES = 'yes';
  assert.equal((await dish()).price, 120);
});
