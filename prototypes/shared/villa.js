// The facts and prices every prototype shows, so each is changed in one place.
import { addDays, weekday } from '../../src/lib/calendar/dates.js';

export const villa = {
  timeZone: 'Asia/Kolkata',
  maxGuests: 16,
  whatsapp: '919353310139',
  site: 'https://sierratrails.in',
};

// What the whole villa costs per night when booked with us. Friday, Saturday and Sunday
// nights are weekend nights. SAMPLE FIGURES: replace both numbers with the real rates,
// then set `sample` to false to take the "sample prices" note off the pages.
export const rates = { weekday: 24000, weekend: 28000, sample: true };

export const isWeekendNight = (night) => [5, 6, 0].includes(weekday(night));

/** Adds up a stay night by night. */
export function quote(checkIn, checkOut) {
  let nights = 0;
  let weekendNights = 0;
  for (let night = checkIn; night < checkOut; night = addDays(night, 1)) {
    nights += 1;
    if (isWeekendNight(night)) weekendNights += 1;
  }
  const weekdayNights = nights - weekendNights;
  return { nights, weekendNights, weekdayNights, total: weekendNights * rates.weekend + weekdayNights * rates.weekday };
}

export const rupees = (amount) => `₹${Math.round(amount).toLocaleString('en-IN')}`;
