// The WhatsApp messages the site writes for people.
import { nightsBetween, weekday } from '../../src/lib/calendar/dates.js';
import { extraGuests, quote, rupees, villa } from './villa.js';

const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
const DAYS = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];

export const plural = (n, word) => `${n} ${word}${n === 1 ? '' : 's'}`;
export const fullDate = (iso) => `${DAYS[weekday(iso)]} ${Number(iso.slice(8))} ${MONTHS[Number(iso.slice(5, 7)) - 1]} ${iso.slice(0, 4)}`;
export const party = ({ adults, kids }) => (kids ? `${plural(adults, 'adult')}, ${plural(kids, 'kid')} under 10` : plural(adults, 'adult'));

const withExtras = (adults) => (extraGuests(adults) ? `, with ${plural(extraGuests(adults), 'extra guest')}` : '');

/** What we receive when someone presses "Send on WhatsApp". `trip` is optional, such as "with friends". */
export function enquiry({ name, checkIn, checkOut, adults, kids, trip = '', unsure = false }) {
  const hello = name ? `Hi Sierra Trails, I’m ${name}.` : 'Hi Sierra Trails.';
  const group = `Guests: ${party({ adults, kids })}`;
  if (!checkOut) return [`${hello} Which dates are free for us?`, '', group].join('\n');
  return [
    `${hello} We’d like to stay at the villa${trip && ` ${trip}`}.${unsure ? ' Are these dates free?' : ''}`,
    '',
    `Check in: ${fullDate(checkIn)}`,
    `Check out: ${fullDate(checkOut)} (${plural(nightsBetween(checkIn, checkOut), 'night')})`,
    group,
    `Price on your website: ${rupees(quote(checkIn, checkOut, adults).total)}${withExtras(adults)}`,
  ].join('\n');
}

/** What someone sends to the friends they are planning with. */
export function invitation({ checkIn, checkOut, adults, kids }) {
  const { nights, total } = quote(checkIn, checkOut, adults);
  const guests = adults + kids;
  return [
    'Sierra Trails, Parunthumpara: a private villa with an infinity pool, all ours.',
    `${fullDate(checkIn)} to ${fullDate(checkOut)}, ${plural(nights, 'night')}`,
    `${rupees(total)} in total, ${rupees(total / guests)} each for ${guests} of us.`,
    villa.site,
  ].join('\n');
}

export const whatsAppLink = (text, number = '') => `https://wa.me/${number}?text=${encodeURIComponent(text)}`;
