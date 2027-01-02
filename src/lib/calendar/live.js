import { loadBusyRanges } from './feed.js';

const MINUTE = 60_000;
/** Older than this, and the feeds are read again. */
const FRESH = 15 * MINUTE;
/** Older than this, and the copy is not shown at all: a booked night must never look free. */
const USABLE = 24 * 60 * MINUTE;
const NAME = 'availability';

/** Reads the calendar feeds and keeps the answer in `store`: anything with get and put, such as a Workers KV namespace. */
export async function refresh({ urls, store, ...options }) {
  const busy = await loadBusyRanges(urls, { timeZone: 'Asia/Kolkata', ...options });
  const calendar = { readOn: new Date().toISOString(), busy };
  await store?.put(NAME, JSON.stringify(calendar));
  return calendar;
}

async function keptIn(store) {
  try {
    return JSON.parse(await store.get(NAME));
  } catch {
    return null;
  }
}

/**
 * The newest calendar we can vouch for, as { readOn, busy }, or null if there is none.
 * `later` takes work that may finish after the answer is sent (ctx.waitUntil). With it, a copy
 * that is a little old is sent at once and renewed for the next visitor.
 */
export async function latest({ store, later, ...options }) {
  const kept = await keptIn(store);
  const age = kept ? Date.now() - Date.parse(kept.readOn) : Infinity;
  if (age < FRESH) return kept;
  const usable = age < USABLE ? kept : null;
  const renewed = refresh({ store, ...options }).catch((error) => {
    console.error(error.message);
    return usable;
  });
  if (!usable || !later) return renewed;
  later(renewed);
  return usable;
}
