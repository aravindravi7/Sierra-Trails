import assert from 'node:assert/strict';
import { afterEach, beforeEach, mock, test } from 'node:test';
import { GET } from '../api/availability.js';

const SECRET = 'https://www.airbnb.com/calendar/ical/1.ics?s=not-a-real-secret';
const FEED = [
  'BEGIN:VCALENDAR',
  'BEGIN:VEVENT',
  'DTSTART;VALUE=DATE:20270108',
  'DTEND;VALUE=DATE:20270111',
  'SUMMARY:Reserved',
  'DESCRIPTION:Phone Number (Last 4 Digits): 0000',
  'END:VEVENT',
  'END:VCALENDAR',
].join('\r\n');

beforeEach(() => {
  process.env.CALENDAR_FEED_URLS = SECRET;
  mock.method(console, 'error', () => {});
});
afterEach(() => {
  delete process.env.CALENDAR_FEED_URLS;
  mock.restoreAll();
});

test('answers with booked dates only, and lets the CDN keep a copy', async () => {
  mock.method(globalThis, 'fetch', async () => new Response(FEED));
  const response = await GET();
  const { readOn, ...rest } = await response.json();

  assert.equal(response.status, 200);
  assert.deepEqual(rest, { busy: [{ start: '2027-01-08', end: '2027-01-11' }] });
  assert.match(readOn, /^\d{4}-\d{2}-\d{2}T/);
  assert.match(response.headers.get('cache-control'), /s-maxage=900/);
});

test('says the calendar is unavailable instead of showing taken dates as free', async () => {
  const answers = {
    'Airbnb is down': async () => new Response('', { status: 500 }),
    'the network fails': async () => { throw new Error(`could not reach ${SECRET}`); },
    'the link was reset': async () => new Response('<html>Not found</html>'),
  };
  for (const [when, fetch] of Object.entries(answers)) {
    mock.method(globalThis, 'fetch', fetch);
    const response = await GET();
    assert.equal(response.status, 503, when);
    assert.equal(response.headers.get('cache-control'), 'no-store', when);
    assert.deepEqual(await response.json(), { error: 'Calendar unavailable' }, when);
  }
  const logged = console.error.mock.calls.flatMap((call) => call.arguments).join(' ');
  assert.doesNotMatch(logged, /not-a-real-secret/);
});

test('says so when no calendar link has been set', async () => {
  delete process.env.CALENDAR_FEED_URLS;
  assert.equal((await GET()).status, 503);
});
