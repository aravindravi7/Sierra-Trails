// Serves the menu from the owner's Google Sheet, so a changed dish or price needs no developer.
// MENU_SHEET_URL is the sheet's "Publish to web" link in CSV format. Whenever the sheet can't
// be read or makes no sense, guests get the copy saved with the site instead.
import { readFile } from 'node:fs/promises';
import { readMenu } from '../src/lib/menu/menu.js';

const SAVED = new URL('../prototypes/shared/menu.csv', import.meta.url);

export async function GET() {
  let menu;
  try {
    const response = await fetch(process.env.MENU_SHEET_URL, { signal: AbortSignal.timeout(5000) });
    if (!response.ok) throw new Error(`the sheet answered ${response.status}`);
    menu = readMenu(await response.text());
  } catch (error) {
    console.error('Menu sheet not used:', error.message);
    menu = readMenu(await readFile(SAVED, 'utf8'));
  }
  return Response.json({ menu }, { headers: { 'cache-control': 'public, s-maxage=300, stale-while-revalidate=86400' } });
}
