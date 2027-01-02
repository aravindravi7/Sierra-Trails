// The facts and prices every prototype shows, so each is changed in one place.
import { addDays, weekday } from '../../src/lib/calendar/dates.js';

export { addDays, weekday };

export const villa = {
  timeZone: 'Asia/Kolkata',
  maxGuests: 16,
  whatsapp: '919353310139',
  site: 'https://sierratrails.in',
};

// What the whole villa costs per night when booked with us. Friday, Saturday and Sunday
// nights are weekend nights. The price covers 12 guests aged 10 and over, and each one more
// adds `extra` a night. Kids under 10 don't count towards the twelve.
export const rates = { weekday: 32990, weekend: 35990, covers: 12, extra: 2000 };

export const extraGuests = (adults) => Math.max(0, adults - rates.covers);
/** One night for a group, from either of the two rates. */
export const nightly = (rate, adults) => rate + extraGuests(adults) * rates.extra;

export const isWeekendNight = (night) => [5, 6, 0].includes(weekday(night));

/** Adds up a stay night by night. */
export function quote(checkIn, checkOut, adults = rates.covers) {
  let nights = 0;
  let weekendNights = 0;
  for (let night = checkIn; night < checkOut; night = addDays(night, 1)) {
    nights += 1;
    if (isWeekendNight(night)) weekendNights += 1;
  }
  const weekdayNights = nights - weekendNights;
  return { nights, weekendNights, weekdayNights, total: weekendNights * nightly(rates.weekend, adults) + weekdayNights * nightly(rates.weekday, adults) };
}

export const rupees = (amount) => `₹${Math.round(amount).toLocaleString('en-IN')}`;
