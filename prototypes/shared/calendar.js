// The calendar every page uses: { readOn, busy: [{ start, end }] }.
// On the live site the server writes the newest one into the page (worker/index.js). If it can't vouch for any
// dates it sends { busy: [], unsure: true }, and people choose the dates they would like instead.
// Opened without that server, as in the prototypes, a page uses the saved copy.
import { snapshot } from './snapshot.js';

const sent = globalThis.document?.getElementById('availability');
export const calendarNow = sent ? JSON.parse(sent.textContent) : snapshot;

// A tab that was left open can be days old. When someone comes back to it, it starts again if any dates have changed.
// Their dates, group and name are kept in the browser.
const OLD = 10 * 60_000;
if (sent && calendarNow.readOn) {
  document.addEventListener('visibilitychange', async () => {
    if (document.hidden || Date.now() - Date.parse(calendarNow.readOn) < OLD) return;
    const response = await fetch('/api/availability').catch(() => null);
    if (!response?.ok) return;
    const { busy } = await response.json();
    if (JSON.stringify(busy) !== JSON.stringify(calendarNow.busy)) location.reload();
  });
}
