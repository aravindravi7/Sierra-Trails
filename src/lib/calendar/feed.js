import { mergeRanges, parseBusyRanges } from './ical.js';

/**
 * Fetches every calendar feed and combines them. One failed feed fails the whole
 * call: showing a booked night as free is worse than showing no calendar.
 */
export async function loadBusyRanges(urls, { timeZone, fetch = globalThis.fetch, timeoutMs = 8000 }) {
  if (!urls.length) throw new Error('No calendar feeds configured');
  const feeds = await Promise.all(
    urls.map(async (url, index) => {
      // The URL is a secret, so errors name the feed by position.
      const response = await fetch(url, { signal: AbortSignal.timeout(timeoutMs) }).catch(() => null);
      if (!response?.ok) {
        throw new Error(`Calendar feed ${index + 1} failed (${response?.status ?? 'no response'})`);
      }
      return parseBusyRanges(await response.text(), timeZone);
    }),
  );
  return mergeRanges(feeds.flat());
}
