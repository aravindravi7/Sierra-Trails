import { addDays, nightsBetween, weekday } from './dates.js';

const FRIDAY = 5;

/**
 * Answers every question the booking calendar asks. Runs in the browser and on the
 * server, so the dates a guest can pick and the dates we accept can't disagree.
 */
export function createAvailability({ busy, today, minNights = 1, windowDays = 365 }) {
  const horizon = addDays(today, windowDays);

  const isNightOpen = (night) =>
    night >= today && night < horizon && !busy.some((b) => night >= b.start && night < b.end);

  /** The last day a guest arriving on `checkIn` could leave. */
  const latestCheckOut = (checkIn) => {
    const next = busy.find((b) => b.start > checkIn);
    return next && next.start < horizon ? next.start : horizon;
  };

  const canStay = (checkIn, checkOut) =>
    isNightOpen(checkIn) &&
    nightsBetween(checkIn, checkOut) >= minNights &&
    checkOut <= latestCheckOut(checkIn);

  const canCheckIn = (day) => canStay(day, addDays(day, minNights));

  /** Upcoming free Friday-to-Sunday stays, soonest first. */
  const openWeekends = (limit) => {
    const found = [];
    const nights = Math.max(2, minNights);
    let friday = addDays(today, (FRIDAY - weekday(today) + 7) % 7);
    for (; friday < horizon && found.length < limit; friday = addDays(friday, 7)) {
      const stay = { checkIn: friday, checkOut: addDays(friday, nights) };
      if (canStay(stay.checkIn, stay.checkOut)) found.push(stay);
    }
    return found;
  };

  return { today, horizon, minNights, isNightOpen, latestCheckOut, canStay, canCheckIn, openWeekends };
}
