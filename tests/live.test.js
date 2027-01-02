import assert from 'node:assert/strict';
import { afterEach, beforeEach, mock, test } from 'node:test';
import { latest, refresh } from '../src/lib/calendar/live.js';
import worker from '../worker/index.js';

const SECRET = 'https://www.airbnb.com/calendar/ical/1.ics?s=not-a-real-secret';
const feed = (start, end) => `BEGIN:VCALENDAR\r\nBEGIN:VEVENT\r\nDTSTART;VALUE=DATE:${start}\r\nDTEND;VALUE=DATE:${end}\r\nDESCRIPTION:Phone Number (Last 4 Digits): 0000\r\nEND:VEVENT\r\nEND:VCALENDAR`;
const BUSY = [{ start: '2027-01-08', end: '2027-01-11' }];
const ago = (minutes) => new Date(Date.now() - minutes * 60_000).toISOString();

/** A store like Workers KV, holding a copy read so many minutes ago. */
function storeWith(minutes) {
  const kept = new Map(minutes === undefined ? [] : [['availability', JSON.stringify({ readOn: ago(minutes), busy: [{ start: '2027-02-01', end: '2027-02-03' }] })]]);
  return { get: async (name) => kept.get(name) ?? null, put: async (name, text) => void kept.set(name, text), kept };
}
let asked;
const answers = (reply) => mock.method(globalThis, 'fetch', async (url) => (asked++, reply(url)));

beforeEach(() => {
  asked = 0;
  mock.method(console, 'error', () => {});
  answers(() => new Response(feed('20270108', '20270111')));
});
afterEach(() => mock.restoreAll());

test('reads Airbnb, keeps the dates and nothing about guests', async () => {
  const store = storeWith();
  const calendar = await refresh({ urls: [SECRET], store });
  assert.deepEqual(calendar.busy, BUSY);
  assert.deepEqual(JSON.parse(store.kept.get('availability')), calendar);
  assert.doesNotMatch(store.kept.get('availability'), /0000|secret/);
});

test('a new copy is used as it is', async () => {
  const calendar = await latest({ urls: [SECRET], store: storeWith(5) });
  assert.equal(asked, 0);
  assert.equal(calendar.busy[0].start, '2027-02-01');
});

test('a copy that is a little old is sent at once and renewed for the next visitor', async () => {
  const store = storeWith(40);
  const work = [];
  const calendar = await latest({ urls: [SECRET], store, later: (job) => work.push(job) });
  assert.equal(calendar.busy[0].start, '2027-02-01');
  await Promise.all(work);
  assert.deepEqual(JSON.parse(store.kept.get('availability')).busy, BUSY);
});

test('while Airbnb is down the last copy serves for a day, and then no dates are promised', async () => {
  answers(() => new Response('', { status: 500 }));
  assert.equal((await latest({ urls: [SECRET], store: storeWith(60 * 23) })).busy[0].start, '2027-02-01');
  assert.equal(await latest({ urls: [SECRET], store: storeWith(60 * 25) }), null);
  assert.equal(await latest({ urls: [SECRET], store: storeWith() }), null);
  assert.equal(await latest({ urls: [], store: storeWith() }), null);
});

// ---- the server ----

const html = '<!DOCTYPE html><html><head><title>Villa</title></head><body>$& </body></html>';
const server = (store = storeWith(5)) => ({
  CALENDAR_FEED_URLS: SECRET,
  CALENDAR: store,
  ASSETS: { fetch: async ({ url }) => (/\.html$/.test(new URL(url).pathname) ? new Response(html, { headers: { 'content-type': 'text/html; charset=utf-8', etag: '"1"' } }) : new Response('', { status: 404 })) },
});
const visit = (path, env = server(), init) => worker.fetch(new Request(`https://villa.example${path}`, init), env, { waitUntil: () => {} });
const sentWith = async (response) => JSON.parse(/<script type="application\/json" id="availability">(.*?)<\/script>\n<\/head>/.exec(await response.text())[1]);

test('every page goes out with the calendar in it, under its short address too', async () => {
  for (const path of ['/', '/book', '/book.html?in=2027-01-22&out=2027-01-24', '/kit']) {
    const response = await visit(path);
    assert.equal(response.status, 200, path);
    assert.equal(response.headers.get('etag'), null, path);
    assert.equal(response.headers.get('cache-control'), 'no-cache', path);
    assert.equal((await sentWith(response)).busy[0].start, '2027-02-01', path);
  }
  assert.match(await (await visit('/')).text(), /<body>\$& <\/body>/);
  assert.equal((await visit('/missing')).status, 404);
  assert.equal(await (await visit('/', server(), { method: 'HEAD' })).text(), '');
});

test('without a calendar the page asks for dates instead of promising them', async () => {
  answers(() => { throw new Error(`no route to ${SECRET}`); });
  assert.deepEqual(await sentWith(await visit('/book', server(storeWith()))), { busy: [], unsure: true });
  const response = await visit('/api/availability', server(storeWith()));
  assert.equal(response.status, 503);
  assert.equal(response.headers.get('cache-control'), 'no-store');
  assert.doesNotMatch(console.error.mock.calls.flatMap((call) => call.arguments).join(' '), /not-a-real-secret/);
});

test('answers with the newest dates, and reads the calendar again on schedule', async () => {
  const store = storeWith();
  await worker.scheduled({}, server(store));
  const response = await visit('/api/availability', server(store));
  assert.deepEqual((await response.json()).busy, BUSY);
  assert.equal(asked, 1);
});
