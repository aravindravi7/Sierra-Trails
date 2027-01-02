// The website's server, for Cloudflare Workers (settings in wrangler.jsonc).
// Pictures, styles and scripts are plain files. A page gets today's calendar written into it on the way out,
// so it opens with the right dates and asks for nothing more. Every ten minutes the calendar is read again.
import { latest, refresh } from '../src/lib/calendar/live.js';

const PAGES = { '/': '/index.html', '/book': '/book.html', '/kit': '/kit.html' };

// CALENDAR_FEED_URLS is a secret. It is never logged, and never leaves this file in an answer.
const calendars = (env) => ({ urls: (env.CALENDAR_FEED_URLS ?? '').split(/\s+/).filter(Boolean), store: env.CALENDAR });

/** What shared/calendar.js reads. Without a calendar the page takes wishes instead of promising dates. */
const note = (calendar) => `<script type="application/json" id="availability">${JSON.stringify(calendar ?? { busy: [], unsure: true })}</script>`;

async function availability(env) {
  const calendar = await latest(calendars(env));
  if (calendar) return Response.json(calendar, { headers: { 'cache-control': 'public, max-age=60' } });
  return Response.json({ error: 'Calendar unavailable' }, { status: 503, headers: { 'cache-control': 'no-store' } });
}

export default {
  async fetch(request, env, context) {
    const url = new URL(request.url);
    if (url.pathname === '/api/availability') return availability(env);

    const file = new URL(PAGES[url.pathname] ?? url.pathname, url);
    const [page, calendar] = await Promise.all([
      env.ASSETS.fetch(new Request(file)),
      latest({ ...calendars(env), later: (work) => context.waitUntil(work) }),
    ]);
    if (!page.ok || !page.headers.get('content-type')?.startsWith('text/html')) return page;

    const headers = new Headers(page.headers);
    headers.delete('etag'); // It names the file without the calendar.
    headers.set('cache-control', 'no-cache');
    const html = (await page.text()).replace('</head>', () => `${note(calendar)}\n</head>`);
    return new Response(request.method === 'HEAD' ? null : html, { headers });
  },

  async scheduled(event, env) {
    await refresh(calendars(env));
  },
};
