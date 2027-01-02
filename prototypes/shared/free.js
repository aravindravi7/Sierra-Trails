// The next free weekends, for pages that don't show the whole calendar.
import { createAvailability } from '../../src/lib/calendar/availability.js';
import { dateIn } from '../../src/lib/calendar/dates.js';
import { calendarNow } from './calendar.js';
import { villa } from './villa.js';

const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
const dayOf = (iso) => Number(iso.slice(8));
const monthOf = (iso) => MONTHS[Number(iso.slice(5, 7)) - 1];
/** "22–24 Jan", or "30 Jan – 1 Feb" across two months. */
export const span = (from, to) => (from.slice(0, 7) === to.slice(0, 7) ? `${dayOf(from)}–${dayOf(to)} ${monthOf(to)}` : `${dayOf(from)} ${monthOf(from)} – ${dayOf(to)} ${monthOf(to)}`);

/** The next free weekends, or none while we can't be sure. */
export function freeWeekends(count) {
  if (calendarNow.unsure) return [];
  const calendar = createAvailability({ busy: calendarNow.busy, today: dateIn(villa.timeZone) });
  return calendar.openWeekends(count).map(({ checkIn, checkOut }) => ({ checkIn, checkOut, label: span(checkIn, checkOut) }));
}
