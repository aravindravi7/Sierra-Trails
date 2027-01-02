import assert from 'node:assert/strict';
import { test } from 'node:test';
import { enquiry, invitation, whatsAppLink } from '../prototypes/shared/enquiry.js';
import { isWeekendNight, quote, rates } from '../prototypes/shared/villa.js';

test('Friday, Saturday and Sunday nights are weekend nights', () => {
  const week = ['2027-01-18', '2027-01-19', '2027-01-20', '2027-01-21', '2027-01-22', '2027-01-23', '2027-01-24'];
  assert.deepEqual(week.map(isWeekendNight), [false, false, false, false, true, true, true]);
});

test('adds up a stay night by night', () => {
  const { weekday, weekend } = rates;
  assert.deepEqual(quote('2027-01-22', '2027-01-24'), { nights: 2, weekendNights: 2, weekdayNights: 0, total: 2 * weekend });
  assert.deepEqual(quote('2027-01-21', '2027-01-26'), { nights: 5, weekendNights: 3, weekdayNights: 2, total: 3 * weekend + 2 * weekday });
  assert.equal(quote('2027-01-31', '2027-02-02').total, weekend + weekday); // Sunday night, then Monday across a month end
  assert.equal(quote('2027-01-22', '2027-01-22').total, 0);
});

test('the price covers twelve guests aged 10 and over, and each one more is charged every night', () => {
  const two = (adults) => quote('2027-01-22', '2027-01-24', adults).total;
  assert.equal(two(1), two(12));
  assert.equal(two(13), two(12) + 2 * rates.extra);
  assert.equal(two(16), two(12) + 4 * 2 * rates.extra);
  const stay = { name: 'Priya', checkIn: '2027-01-22', checkOut: '2027-01-24' };
  assert.match(enquiry({ ...stay, adults: 14, kids: 0 }), /₹79,980, with 2 extra guests$/);
  assert.match(enquiry({ ...stay, adults: 12, kids: 4 }), /₹71,980$/); // kids under 10 don't count
  assert.match(invitation({ ...stay, adults: 14, kids: 2 }), /₹79,980 in total, ₹4,999 each for 16 of us\./);
});

test('the WhatsApp message carries the name, dates, group and price', () => {
  const message = enquiry({ name: 'Priya', checkIn: '2027-01-22', checkOut: '2027-01-24', adults: 10, kids: 3 });
  assert.match(message, /^Hi Sierra Trails, I’m Priya\. /);
  assert.match(message, /Check in: Fri 22 Jan 2027\nCheck out: Sun 24 Jan 2027 \(2 nights\)\nGuests: 10 adults, 3 kids under 10\n/);
  assert.match(message, /Price on your website: ₹[\d,]+$/);
});

test('the message still makes sense with parts missing', () => {
  assert.equal(enquiry({ name: '', checkIn: null, checkOut: null, adults: 1, kids: 0 }), 'Hi Sierra Trails. Which dates are free for us?\n\nGuests: 1 adult');
  assert.match(enquiry({ name: 'Priya', checkIn: '2027-01-25', checkOut: '2027-01-26', adults: 2, kids: 1 }), /\(1 night\)\nGuests: 2 adults, 1 kid under 10/);
});

test('the message can say what kind of trip it is', () => {
  const stay = { name: 'Priya', checkIn: '2027-01-22', checkOut: '2027-01-24', adults: 8, kids: 0 };
  assert.match(enquiry({ ...stay, trip: 'with friends' }), /We’d like to stay at the villa with friends\.\n/);
  assert.match(enquiry(stay), /We’d like to stay at the villa\.\n/);
});

test('messages survive the trip into a link, and never point people to Airbnb', () => {
  const stay = { name: 'Zoë & José + 2', checkIn: '2027-01-22', checkOut: '2027-01-24', adults: 11, kids: 1 };
  const link = new URL(whatsAppLink(enquiry(stay), '919353310139'));
  assert.equal(link.searchParams.get('text'), enquiry(stay));
  assert.doesNotMatch(enquiry(stay) + invitation(stay), /airbnb/i);
});
