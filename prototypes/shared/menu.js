// The menu for the prototypes, read from the saved copy of the sheet. The finished site asks
// /api/menu instead, which returns the same shape from the owner's Google Sheet.
import { readMenu } from '../../src/lib/menu/menu.js';

export const loadMenu = async () => readMenu(await (await fetch('shared/menu.csv')).text());
