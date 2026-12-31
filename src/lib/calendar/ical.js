import { addDays, dateIn } from './dates.js';

// Airbnb puts the reservation link and part of the guest's phone number in each
// event's DESCRIPTION. Only start and end dates may leave this module.

/**
 * Reads an iCalendar feed into merged busy ranges.
 * `end` is the check-out day, so that night is free again.
 * @returns {{ start: string, end: string }[]}
 */
export function parseBusyRanges(ics, timeZone) {
  if (!/^BEGIN:VCALENDAR/m.test(ics)) throw new Error('Not an iCalendar feed');

  // RFC 5545 folds long lines: a newline followed by a space or tab is a continuation.
  const lines = ics.replace(/\r\n?/g, '\n').replace(/\n[ \t]/g, '').split('\n');
  const ranges = [];
  let event = null;
  let nested = 0;

  for (const line of lines) {
    if (line === 'BEGIN:VEVENT') {
      event = {};
      nested = 0;
    } else if (!event) {
      continue;
    } else if (line === 'END:VEVENT') {
      const range = toRange(event, timeZone);
      if (range) ranges.push(range);
      event = null;
    } else if (line.startsWith('BEGIN:')) {
      nested++;
    } else if (line.startsWith('END:')) {
      nested--;
    } else if (!nested) {
      const property = /^(DTSTART|DTEND|STATUS)(?:;[^:]*)?:(.*)$/.exec(line);
      if (property) event[property[1]] = property[2].trim();
    }
  }
  return mergeRanges(ranges);
}

function toRange({ DTSTART, DTEND, STATUS }, timeZone) {
  if (STATUS === 'CANCELLED') return null;
  const start = toDate(DTSTART, timeZone);
  const end = DTEND && toDate(DTEND, timeZone);
  // A missing or same-day end still occupies that night.
  return { start, end: end > start ? end : addDays(start, 1) };
}

function toDate(value, timeZone) {
  const match = /^(\d{4})(\d{2})(\d{2})(?:T(\d{2})(\d{2})(\d{2})(Z?))?$/.exec(value ?? '');
  if (!match) throw new Error('Calendar event has no readable date');
  const [, year, month, day, hour, minute, second, utc] = match;
  if (!utc) return `${year}-${month}-${day}`;
  return dateIn(timeZone, new Date(Date.UTC(year, month - 1, day, hour, minute, second)));
}

export function mergeRanges(ranges) {
  const merged = [];
  for (const range of [...ranges].sort((a, b) => a.start.localeCompare(b.start))) {
    const last = merged.at(-1);
    if (last && range.start <= last.end) {
      if (range.end > last.end) last.end = range.end;
    } else {
      merged.push({ ...range });
    }
  }
  return merged;
}
