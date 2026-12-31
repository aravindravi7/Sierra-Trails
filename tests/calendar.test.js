import assert from 'node:assert/strict';
import { test } from 'node:test';
import { createAvailability } from '../src/lib/calendar/availability.js';
import { addDays, dateIn, nightsBetween } from '../src/lib/calendar/dates.js';
import { loadBusyRanges } from '../src/lib/calendar/feed.js';
import { parseBusyRanges } from '../src/lib/calendar/ical.js';

const IST = 'Asia/Kolkata';

const calendar = (...events) =>
  ['BEGIN:VCALENDAR', 'VERSION:2.0', ...events.flat(), 'END:VCALENDAR', ''].join('\r\n');

const event = (start, end, ...extra) => [
  'BEGIN:VEVENT',
  `DTSTART;VALUE=DATE:${start}`,
  ...(end ? [`DTEND;VALUE=DATE:${end}`] : []),
  ...extra,
  'END:VEVENT',
];

test('reads reservations and blocked dates, keeping nothing but dates', () => {
  const ranges = parseBusyRanges(
    calendar(
      event(
        '20270108',
        '20270111',
        'SUMMARY:Reserved',
        'DESCRIPTION:Reservation URL: https://www.airbnb.com/hosting/reservations/de',
        ' tails/HMTESTCODE\\nPhone Number (Last 4 Digits): 0000',
      ),
      event('20270120', '20270122', 'SUMMARY:Airbnb (Not available)'),
    ),
    IST,
  );
  assert.deepEqual(ranges, [
    { start: '2027-01-08', end: '2027-01-11' },
    { start: '2027-01-20', end: '2027-01-22' },
  ]);
});

test('merges back-to-back and overlapping bookings', () => {
  const feed = calendar(
    event('20270111', '20270113'),
    event('20270108', '20270111'),
    event('20270112', '20270115'),
  );
  assert.deepEqual(parseBusyRanges(feed, IST), [{ start: '2027-01-08', end: '2027-01-15' }]);
});

test('unfolds a date split across two lines', () => {
  const feed = calendar(['BEGIN:VEVENT', 'DTSTART;VALUE=DATE:202701', ' 08', 'DTEND;VALUE=DATE:20270110', 'END:VEVENT']);
  assert.deepEqual(parseBusyRanges(feed, IST), [{ start: '2027-01-08', end: '2027-01-10' }]);
});

test('turns UTC timestamps into the date at the property', () => {
  // 20:30 UTC is already 02:00 the next morning in India.
  const feed = calendar(['BEGIN:VEVENT', 'DTSTART:20270107T203000Z', 'DTEND:20270109T053000Z', 'END:VEVENT']);
  assert.deepEqual(parseBusyRanges(feed, IST), [{ start: '2027-01-08', end: '2027-01-09' }]);
});

test('an event with no end, or ending the same day, still takes that night', () => {
  const feed = calendar(event('20270108'), event('20270120', '20270120'));
  assert.deepEqual(parseBusyRanges(feed, IST), [
    { start: '2027-01-08', end: '2027-01-09' },
    { start: '2027-01-20', end: '2027-01-21' },
  ]);
});

test('ignores cancelled events but not ones marked "free"', () => {
  // Google Calendar exports a host's all-day block as TRANSPARENT by default.
  const feed = calendar(
    event('20270108', '20270110', 'STATUS:CANCELLED'),
    event('20270120', '20270122', 'TRANSP:TRANSPARENT'),
  );
  assert.deepEqual(parseBusyRanges(feed, IST), [{ start: '2027-01-20', end: '2027-01-22' }]);
});

test('refuses anything it cannot read instead of reporting free dates', () => {
  assert.throws(() => parseBusyRanges('<html>Log in</html>', IST), /Not an iCalendar feed/);
  assert.throws(() => parseBusyRanges(calendar(['BEGIN:VEVENT', 'SUMMARY:Reserved', 'END:VEVENT']), IST), /no readable date/);
});

const stay = createAvailability({
  today: '2027-01-01', // a Friday
  minNights: 2,
  windowDays: 60,
  busy: [
    { start: '2027-01-08', end: '2027-01-11' },
    { start: '2027-01-13', end: '2027-01-14' },
  ],
});

test('one guest can leave on the day the next arrives', () => {
  assert.equal(stay.canStay('2027-01-05', '2027-01-08'), true);
  assert.equal(stay.canStay('2027-01-11', '2027-01-13'), true);
});

test('a stay cannot run across someone else\'s booking', () => {
  assert.equal(stay.canStay('2027-01-05', '2027-01-09'), false);
  assert.equal(stay.canStay('2027-01-05', '2027-01-12'), false);
  assert.equal(stay.latestCheckOut('2027-01-05'), '2027-01-08');
});

test('minimum nights, past dates and the booking window are enforced', () => {
  assert.equal(stay.canStay('2027-01-05', '2027-01-06'), false);
  assert.equal(stay.canCheckIn('2027-01-07'), false, 'only one free night before the next booking');
  assert.equal(stay.canStay('2026-12-30', '2027-01-02'), false);
  assert.equal(stay.canStay('2027-02-28', '2027-03-02'), true, 'leaves on the last bookable day');
  assert.equal(stay.canStay('2027-03-01', '2027-03-03'), false);
});

test('lists only weekends that are really free', () => {
  assert.deepEqual(stay.openWeekends(2), [
    { checkIn: '2027-01-01', checkOut: '2027-01-03' },
    { checkIn: '2027-01-15', checkOut: '2027-01-17' },
  ]);
});

test('date arithmetic survives daylight saving and leap years', () => {
  assert.equal(addDays('2027-03-13', 2), '2027-03-15');
  assert.equal(addDays('2028-02-28', 1), '2028-02-29');
  assert.equal(nightsBetween('2027-10-30', '2027-11-02'), 3);
  assert.equal(dateIn(IST, new Date('2026-12-31T19:00:00Z')), '2027-01-01');
});

const respondWith = (responses) => async (url) => responses[url] ?? Promise.reject(new Error(`connect ${url}`));

test('combines several feeds', async () => {
  const fetch = respondWith({
    a: new Response(calendar(event('20270108', '20270110'))),
    b: new Response(calendar(event('20270110', '20270112'))),
  });
  assert.deepEqual(await loadBusyRanges(['a', 'b'], { timeZone: IST, fetch }), [
    { start: '2027-01-08', end: '2027-01-12' },
  ]);
});

test('one broken feed fails the lot, and the error does not reveal the secret URL', async () => {
  const secret = 'https://example.test/ical/1.ics?s=secret-token';
  for (const broken of [{}, { [secret]: new Response('', { status: 500 }) }]) {
    const fetch = respondWith({ a: new Response(calendar(event('20270108', '20270110'))), ...broken });
    await assert.rejects(loadBusyRanges(['a', secret], { timeZone: IST, fetch }), (error) => {
      assert.match(error.message, /Calendar feed 2 failed/);
      assert.doesNotMatch(error.stack + String(error.cause), /secret-token/);
      return true;
    });
  }
  await assert.rejects(loadBusyRanges([], { timeZone: IST }), /No calendar feeds configured/);
});
