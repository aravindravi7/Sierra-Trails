import { loadBusyRanges } from '../src/lib/calendar/feed.js';

// The CDN answers from its copy for 15 minutes. After that it keeps answering from
// the copy while it fetches a new one, and for up to a day if Airbnb is unreachable.
const CACHE = 'public, s-maxage=900, stale-while-revalidate=900, stale-if-error=86400';

/** GET /api/availability → { readOn, busy: [{ start, end }] }, and nothing about guests. */
export async function GET() {
  const urls = (process.env.CALENDAR_FEED_URLS ?? '').split(/\s+/).filter(Boolean);
  try {
    const busy = await loadBusyRanges(urls, { timeZone: 'Asia/Kolkata' });
    return Response.json({ readOn: new Date().toISOString(), busy }, { headers: { 'cache-control': CACHE } });
  } catch (error) {
    console.error(error.message);
    // The page then offers WhatsApp and Airbnb instead of dates that might be taken.
    return Response.json({ error: 'Calendar unavailable' }, { status: 503, headers: { 'cache-control': 'no-store' } });
  }
}
