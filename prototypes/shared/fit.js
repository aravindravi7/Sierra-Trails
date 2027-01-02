// Letters that stretch: finds the type size and letter width that make a line exactly fill a box.
// It needs a typeface whose letters can be made narrower and wider, from 50% to 150%.

const STEPS = [50, 75, 100, 125, 150];
const bench = document.createElement('div');
const ruler = document.createElement('span');
bench.setAttribute('aria-hidden', 'true');
bench.style.cssText = 'position: fixed; left: 0; top: 0; width: 0; height: 0; overflow: hidden; visibility: hidden';
ruler.style.cssText = 'position: absolute; font-size: 100px; font-weight: 900; line-height: 1; letter-spacing: normal; white-space: pre; font-synthesis: none';
bench.append(ruler);
document.body.append(bench);
const known = new Map();

/** How wide the words are at 100px, from the narrowest letters to the widest. */
export function widths(words) {
  if (!known.has(words)) {
    ruler.textContent = words;
    known.set(words, STEPS.map((step) => {
      ruler.style.fontStretch = `${step}%`;
      return ruler.getBoundingClientRect().width;
    }));
  }
  return known.get(words);
}
/** Forget every measurement, for when the typeface has just arrived. */
export const forget = () => known.clear();

/** How far the words reach above and below the baseline. */
const reach = (words) => ({ up: /[bdfhklij]/.test(words) ? 0.79 : /t/.test(words) ? 0.73 : 0.68, down: /[gjpqy]/.test(words) ? 0.15 : /,/.test(words) ? 0.09 : 0.01 });
export const BASE = 0.7775; // from the top of the line box to the baseline, as a share of the type size

/** The type size, letter width and baseline that make the words exactly fill a box. */
export function fit(words, width, height) {
  const at = widths(words);
  const { up, down } = reach(words);
  let size = height / (up + down);
  let stretch = 150;
  let gap = 0;
  const want = (width * 100) / size;
  if (want <= at[0]) {
    size = (width * 100) / at[0];
    stretch = 50;
  } else if (want < at[4]) {
    const k = at.findIndex((w) => w >= want);
    stretch = 50 + 25 * (k - 1 + (want - at[k - 1]) / (at[k] - at[k - 1]));
  } else gap = Math.min((((want - at[4]) / Math.max(1, words.length - 1)) * size) / 100, size * 0.09);
  return { size, stretch, gap, base: (height - (up + down) * size) / 2 + up * size };
}
/** Width of the words at one letter width, between the measured ones. */
export function widthAt(words, stretch) {
  const at = widths(words);
  const k = Math.min(3, Math.floor((stretch - 50) / 25));
  return at[k] + (at[k + 1] - at[k]) * ((stretch - 50) / 25 - k);
}

/** Sizes a heading written as <h2 class="fit"><span>…</span></h2>. Several spans become several full lines. */
export function headline(title) {
  const most = Number(title.dataset.most) || 0.085;
  const { paddingLeft, paddingRight } = getComputedStyle(title);
  const row = title.clientWidth - parseFloat(paddingLeft) - parseFloat(paddingRight);
  for (const line of title.querySelectorAll('span')) {
    const { size, stretch, gap } = fit(line.textContent, row, Math.min(Math.max(38, innerWidth * most), 150));
    line.style.cssText = `font-size: ${size}px; font-stretch: ${stretch}%; letter-spacing: ${gap}px`;
  }
}
/** Fits every .fit heading now, again when the typeface arrives, and whenever the window changes width. */
export function fitHeadings() {
  const all = () => document.querySelectorAll('.fit').forEach(headline);
  let width = innerWidth;
  all();
  document.fonts.ready.then(() => {
    forget();
    all();
  });
  addEventListener('resize', () => {
    if (innerWidth !== width) all();
    width = innerWidth;
  });
}
