// Reads the menu from a spreadsheet saved as CSV. The first row names the columns:
// group, dish, details, kind (veg, egg or meat), price, show (no hides a dish).

/** Splits CSV text into rows of cells. Cells in "quotes" may hold commas, quotes and line breaks. */
function rowsOf(text) {
  const rows = [[]];
  let cell = '';
  let quoted = false;
  const source = text.replace(/^\uFEFF/, '').replace(/\r\n?/g, '\n');
  for (let i = 0; i < source.length; i++) {
    const c = source[i];
    if (quoted && c === '"' && source[i + 1] === '"') cell += source[++i];
    else if (c === '"') quoted = !quoted;
    else if (c === ',' && !quoted) {
      rows.at(-1).push(cell.trim());
      cell = '';
    } else if (c === '\n' && !quoted) {
      rows.at(-1).push(cell.trim());
      cell = '';
      rows.push([]);
    } else cell += c;
  }
  rows.at(-1).push(cell.trim());
  return rows.filter((row) => row.some(Boolean));
}

// People type these in many ways. Anything unclear counts as meat, so nobody is misled.
const kindOf = (text) => (/^(veg|vegetarian|v|green)$/i.test(text) ? 'veg' : /^egg/i.test(text) ? 'egg' : 'meat');

/** Returns [{ group, dishes: [{ dish, details, kind, price }] }], in the order of the sheet. */
export function readMenu(text) {
  const [head = [], ...rows] = rowsOf(text);
  const at = Object.fromEntries(head.map((name, i) => [name.toLowerCase(), i]));
  if (!('group' in at) || !('dish' in at)) throw new Error('The menu sheet needs the columns "group" and "dish"');
  const menu = new Map();
  for (const row of rows) {
    const cell = (name) => row[at[name]] ?? '';
    if (!cell('dish') || /^(no|n|hide|false)$/i.test(cell('show'))) continue;
    if (!menu.has(cell('group'))) menu.set(cell('group'), []);
    menu.get(cell('group')).push({
      dish: cell('dish'),
      details: cell('details'),
      kind: kindOf(cell('kind')),
      price: Number(cell('price').replace(/[^\d.]/g, '')) || null,
    });
  }
  if (!menu.size) throw new Error('The menu sheet has no dishes');
  return [...menu].map(([group, dishes]) => ({ group, dishes }));
}
