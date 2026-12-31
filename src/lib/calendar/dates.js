// Calendar dates are plain "YYYY-MM-DD" strings. Arithmetic goes through UTC so a
// visitor's own time zone or daylight saving can never shift a night.

const DAY_MS = 86_400_000;

const toUTC = (iso) => Date.UTC(+iso.slice(0, 4), +iso.slice(5, 7) - 1, +iso.slice(8, 10));

export const addDays = (iso, days) =>
  new Date(toUTC(iso) + days * DAY_MS).toISOString().slice(0, 10);

export const nightsBetween = (from, to) => Math.round((toUTC(to) - toUTC(from)) / DAY_MS);

/** 0 = Sunday ... 6 = Saturday */
export const weekday = (iso) => new Date(toUTC(iso)).getUTCDay();

/** The date on the wall at the property, wherever the visitor or server is. */
export const dateIn = (timeZone, instant = new Date()) =>
  new Intl.DateTimeFormat('en-CA', {
    timeZone,
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
  }).format(instant);
