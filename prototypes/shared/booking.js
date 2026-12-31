import { createAvailability } from '../../src/lib/calendar/availability.js';
import { addDays, dateIn, nightsBetween, weekday } from '../../src/lib/calendar/dates.js';
import { quote, rupees, villa } from './villa.js';

const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
const DAYS = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
const COUNT = ['', 'One', 'Two', 'Three', 'Four'];
const STORE = 'sierra-trails.stay';

const dayOf = (iso) => Number(iso.slice(8));
const monthOf = (iso) => MONTHS[Number(iso.slice(5, 7)) - 1];
const long = (iso) => `${DAYS[weekday(iso)]} ${dayOf(iso)} ${monthOf(iso)}`;
const short = (iso) => `${DAYS[weekday(iso)].slice(0, 3)} ${dayOf(iso)} ${monthOf(iso).slice(0, 3)}`;
const plural = (n, word) => `${n} ${word}${n === 1 ? '' : 's'}`;
const span = (from, to) =>
  from.slice(0, 7) === to.slice(0, 7)
    ? `${dayOf(from)}–${dayOf(to)} ${monthOf(to).slice(0, 3)}`
    : `${dayOf(from)} ${monthOf(from).slice(0, 3)} – ${dayOf(to)} ${monthOf(to).slice(0, 3)}`;
const nextMonth = (first) => `${addDays(first, 31).slice(0, 7)}-01`;

const arrow = (d) =>
  `<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${d}"/></svg>`;

const COMPONENT = `
<div class="bk-grid">
  <div class="bk-cal">
    <div class="bk-turn">
      <button type="button" data-turn="-1" aria-label="Earlier months">${arrow('M14.5 5.5 8 12l6.5 6.5')}</button>
      <button type="button" data-turn="1" aria-label="Later months">${arrow('M9.5 5.5 16 12l-6.5 6.5')}</button>
    </div>
    <div class="bk-months" data-bk="months"></div>
    <p class="bk-say" role="status" data-bk="say"></p>
    <div class="bk-quick">
      <p id="bk-quick-label">Free weekends</p>
      <div role="group" aria-labelledby="bk-quick-label" data-bk="weekends"></div>
    </div>
  </div>
  <div class="bk-side">
    <dl class="bk-dates">
      <div><dt>Check in, from 2 pm</dt><dd data-bk="in"></dd></div>
      <div><dt>Check out, by 11 am</dt><dd data-bk="out"></dd></div>
    </dl>
    <div class="bk-guests">
      <p><b id="bk-guests-label">Guests</b><span data-bk="guest-note"></span></p>
      <div role="group" aria-labelledby="bk-guests-label">
        <button type="button" data-guests="-1" aria-label="One guest fewer">${arrow('M5 12h14')}</button>
        <output data-bk="guests"></output>
        <button type="button" data-guests="1" aria-label="One guest more">${arrow('M5 12h14M12 5v14')}</button>
      </div>
    </div>
    <div class="bk-price" data-bk="price">
      <p class="bk-each"><b data-bk="each"></b> <span>each, per night</span></p>
      <p class="bk-total" data-bk="total"></p>
      <button type="button" class="bk-more" data-bk="more"></button>
    </div>
    <div class="bk-act">
      <a class="bk-go" data-bk="whatsapp" target="_blank" rel="noopener">Ask for these dates on WhatsApp</a>
      <a class="bk-go bk-alt" data-bk="airbnb" target="_blank" rel="noopener">Book on Airbnb</a>
      <a class="bk-share" data-bk="share" target="_blank" rel="noopener">Send this plan to your group</a>
    </div>
    <p class="bk-fine">Prices are Airbnb’s totals with every fee in, read on 31 December 2026. Airbnb shows the final figure before you pay. Calendar as of <span data-bk="read"></span>.</p>
  </div>
</div>`;

const recall = () => {
  try {
    return JSON.parse(localStorage.getItem(STORE)) ?? {};
  } catch {
    return {};
  }
};

const remember = (stay) => {
  try {
    localStorage.setItem(STORE, JSON.stringify(stay));
  } catch {
    // Storage can be switched off. The stay then lasts until the page is closed.
  }
};

const whatsAppLink = (text, number = '') => `https://wa.me/${number}?text=${encodeURIComponent(text)}`;

/**
 * Draws the calendar in `slot` and wires every [data-book] link to open the same
 * calendar in a dialog. There is only one calendar: it moves between the two places.
 * Returns the few controls a page may need for its own shortcuts, and tells `slot`
 * with a "stay" event whenever the dates or guests change.
 */
export function mountBooking(slot, { busy, readOn }) {
  const calendar = createAvailability({ busy, today: dateIn(villa.timeZone) });
  const weekends = calendar.openWeekends(4);
  const calm = matchMedia('(prefers-reduced-motion: reduce)');

  const root = document.createElement('div');
  root.className = 'bk';
  root.innerHTML = COMPONENT;
  const part = Object.fromEntries([...root.querySelectorAll('[data-bk]')].map((n) => [n.dataset.bk, n]));
  const cells = new Map();

  const stay = { checkIn: null, checkOut: null, guests: villa.guests.included };
  let preview = null;

  const choosingEnd = () => Boolean(stay.checkIn && !stay.checkOut);
  const nights = () => (stay.checkOut ? nightsBetween(stay.checkIn, stay.checkOut) : 0);
  const say = (text) => (part.say.textContent = text);
  const keep = () => {
    remember(stay);
    slot.dispatchEvent(new CustomEvent('stay', { detail: { ...stay } }));
  };

  function drawMonths() {
    const { today, horizon } = calendar;
    for (let first = `${today.slice(0, 7)}-01`; first < horizon; first = nextMonth(first)) {
      const month = document.createElement('section');
      month.className = 'bk-month';
      month.dataset.month = first.slice(0, 7);
      month.innerHTML = `<h3>${monthOf(first)} ${first.slice(0, 4)}</h3>
        <div class="bk-week" aria-hidden="true">${['Mo', 'Tu', 'We', 'Th', 'Fr', 'Sa', 'Su'].map((d) => `<span>${d}</span>`).join('')}</div>`;
      const grid = document.createElement('div');
      grid.className = 'bk-days';
      grid.style.setProperty('--first', ((weekday(first) + 6) % 7) + 1);
      for (let day = first; day < nextMonth(first); day = addDays(day, 1)) {
        const cell = document.createElement('button');
        cell.type = 'button';
        cell.dataset.day = day;
        cell.tabIndex = -1;
        cell.append(dayOf(day));
        cells.set(day, cell);
        grid.append(cell);
      }
      month.append(grid);
      part.months.append(month);
    }
  }

  function paint() {
    const lastExit = choosingEnd() ? calendar.latestCheckOut(stay.checkIn) : null;
    const end = stay.checkOut ?? (preview && calendar.canStay(stay.checkIn, preview) ? preview : null);
    for (const [day, cell] of cells) {
      const canLeave = lastExit !== null && day > stay.checkIn && day <= lastExit;
      const usable = calendar.isNightOpen(day) || canLeave;
      let range = '';
      if (day === stay.checkIn) range = end ? 'start' : 'only';
      else if (end && day === end) range = 'end';
      else if (end && day > stay.checkIn && day < end) range = 'mid';
      const state = usable ? 'open' : day < calendar.today ? 'past' : 'taken';
      const meaning = { start: 'check-in', only: 'check-in', end: 'check-out', mid: 'in your stay' }[range];
      cell.dataset.state = state;
      cell.dataset.range = range;
      cell.setAttribute('aria-disabled', String(!usable));
      cell.setAttribute('aria-label', [long(day), meaning ?? (state === 'taken' ? 'booked' : '')].filter(Boolean).join(', '));
      if (day === calendar.today) cell.setAttribute('aria-current', 'date');
    }
  }

  const cursor = () => stay.checkIn ?? calendar.today;

  function moveCursor(day) {
    for (const cell of root.querySelectorAll('[data-day][tabindex="0"]')) cell.tabIndex = -1;
    cells.get(day).tabIndex = 0;
  }

  function showMonth(day, smooth = false) {
    const month = part.months.querySelector(`[data-month="${day.slice(0, 7)}"]`);
    if (!month) return;
    part.months.scrollTo({
      left: month.offsetLeft - part.months.offsetLeft,
      behavior: smooth && !calm.matches ? 'smooth' : 'instant',
    });
  }

  function drawPlan() {
    const n = nights();
    const { guests } = stay;
    const over = guests - villa.guests.included;
    part.in.textContent = stay.checkIn ? short(stay.checkIn) : 'Pick a day';
    part.out.textContent = stay.checkOut ? short(stay.checkOut) : 'Pick a day';
    part.guests.textContent = guests;
    part['guest-note'].textContent =
      over > 0
        ? `${plural(over, 'guest')} over 12 adds ${rupees(quote(1, guests).total - quote(1, villa.guests.included).total)} a night`
        : 'Same price for any group up to 12';
    root.querySelector('[data-guests="-1"]').disabled = guests <= 1;
    root.querySelector('[data-guests="1"]').disabled = guests >= villa.guests.max;

    part.price.hidden = !n;
    if (n) {
      const price = quote(n, guests);
      const longer = addDays(stay.checkOut, 1);
      part.each.textContent = rupees(price.perPersonNight);
      part.total.textContent = `${rupees(price.total)} in total for ${plural(n, 'night')} and ${plural(guests, 'guest')}`;
      part.more.hidden = !calendar.canStay(stay.checkIn, longer);
      part.more.textContent = `Stay one more night for ${rupees(quote(n + 1, guests).total - price.total)}`;
    }

    const when = n ? `${short(stay.checkIn)} to ${short(stay.checkOut)} ${stay.checkOut.slice(0, 4)}, ${plural(n, 'night')}` : '';
    const booking = n
      ? `${villa.airbnb}?${new URLSearchParams({ check_in: stay.checkIn, check_out: stay.checkOut, adults: guests })}`
      : villa.airbnb;
    part.airbnb.href = booking;
    part.whatsapp.textContent = n ? 'Ask for these dates on WhatsApp' : 'Ask about dates on WhatsApp';
    part.whatsapp.href = whatsAppLink(
      n
        ? `Hi Sierra Trails! Is the villa free from ${when}? We are ${plural(guests, 'guest')}.`
        : `Hi Sierra Trails! Which dates are free for ${plural(guests, 'guest')}?`,
      villa.whatsapp,
    );
    part.share.hidden = !n;
    part.share.href = whatsAppLink(
      [
        'Sierra Trails, Parunthumpara: a private villa with an infinity pool, all ours.',
        when,
        n && `${rupees(quote(n, guests).total)} in total on Airbnb, ${rupees(quote(n, guests).perPerson)} each for ${guests} of us.`,
        booking,
      ].join('\n'),
    );

    for (const chip of part.weekends.children) {
      chip.setAttribute('aria-pressed', String(chip.dataset.from === stay.checkIn && chip.dataset.to === stay.checkOut));
    }
    bar.querySelector('p').innerHTML = n
      ? `<b>${span(stay.checkIn, stay.checkOut)}</b><span>${rupees(quote(n, guests).perPersonNight)} each a night for ${guests}</span>`
      : `<b>${stay.checkIn ? `From ${short(stay.checkIn)}` : 'Pick your dates'}</b><span>The whole villa, up to ${villa.guests.max} guests</span>`;
  }

  function update() {
    paint();
    moveCursor(cursor());
    drawPlan();
    keep();
  }

  function pick(day) {
    const choosing = choosingEnd();
    preview = null;
    if (choosing && calendar.canStay(stay.checkIn, day)) {
      stay.checkOut = day;
      say('');
    } else if (calendar.canCheckIn(day)) {
      const blocked = choosing && day > stay.checkIn;
      say(
        blocked
          ? `Another group arrives on ${long(calendar.latestCheckOut(stay.checkIn))}, so your check-in is now ${long(day)}. Pick the day you leave.`
          : `Checking in on ${long(day)}. Now pick the day you leave.`,
      );
      stay.checkIn = day;
      stay.checkOut = null;
    } else {
      say(day < calendar.today ? 'That day has passed.' : `${long(day)} is booked.`);
      return;
    }
    update();
  }

  function setStay(checkIn, checkOut) {
    Object.assign(stay, { checkIn, checkOut });
    say('');
    update();
    showMonth(checkIn, true);
  }

  function setGuests(guests) {
    stay.guests = Math.min(villa.guests.max, Math.max(1, guests));
    drawPlan();
    keep();
  }

  // ---- the dialog and the phone bar ----

  const dialog = document.createElement('dialog');
  dialog.className = 'bk-dialog';
  dialog.setAttribute('aria-labelledby', 'bk-title');
  dialog.innerHTML = `<header><h2 id="bk-title">Choose your dates</h2>
    <button type="button" aria-label="Close">${arrow('M6 6l12 12M18 6 6 18')}</button></header><div></div>`;

  const bar = document.createElement('aside');
  bar.className = 'bk-bar';
  bar.setAttribute('aria-label', 'Your dates');
  bar.innerHTML = '<p></p><a href="#book" data-book>Check dates</a>';

  function open() {
    slot.style.minHeight = `${slot.offsetHeight}px`; // Hold the gap so the page behind doesn't jump.
    dialog.lastElementChild.append(root);
    dialog.showModal();
    showMonth(cursor());
    cells.get(cursor()).focus({ preventScroll: true });
  }

  dialog.addEventListener('close', () => {
    slot.append(root);
    slot.style.minHeight = '';
    showMonth(cursor());
  });
  dialog.addEventListener('click', (event) => {
    if (event.target === dialog || event.target.closest('header button')) dialog.close();
  });
  document.addEventListener('click', (event) => {
    if (!event.target.closest('[data-book]')) return;
    event.preventDefault();
    open();
  });

  // ---- the calendar's own controls ----

  root.addEventListener('click', (event) => {
    const button = event.target.closest('button');
    if (!button) return;
    if (button.dataset.day) pick(button.dataset.day);
    if (button.dataset.from) setStay(button.dataset.from, button.dataset.to);
    if (button.dataset.guests) setGuests(stay.guests + Number(button.dataset.guests));
    if (button === part.more) setStay(stay.checkIn, addDays(stay.checkOut, 1));
    if (button.dataset.turn) {
      const step = part.months.children[1].offsetLeft - part.months.children[0].offsetLeft;
      part.months.scrollBy({ left: step * Number(button.dataset.turn), behavior: calm.matches ? 'instant' : 'smooth' });
    }
  });

  root.addEventListener('pointerover', (event) => {
    const day = event.target.closest?.('[data-day]')?.dataset.day ?? null;
    if (event.pointerType !== 'mouse' || !choosingEnd() || day === preview) return;
    preview = day;
    paint();
  });

  part.months.addEventListener('keydown', (event) => {
    const from = event.target.dataset.day;
    const step = { ArrowLeft: -1, ArrowRight: 1, ArrowUp: -7, ArrowDown: 7, PageUp: -28, PageDown: 28 }[event.key];
    if (!from || !step) return;
    const to = addDays(from, step);
    if (!cells.has(to)) return;
    event.preventDefault();
    moveCursor(to);
    cells.get(to).focus({ preventScroll: true });
    showMonth(to);
  });

  part.months.addEventListener(
    'scroll',
    () => {
      const { scrollLeft, scrollWidth, clientWidth } = part.months;
      root.querySelector('[data-turn="-1"]').disabled = scrollLeft < 8;
      root.querySelector('[data-turn="1"]').disabled = scrollLeft > scrollWidth - clientWidth - 8;
    },
    { passive: true },
  );

  // ---- first paint ----

  part.weekends.append(
    ...weekends.map((w) => {
      const chip = document.createElement('button');
      chip.type = 'button';
      Object.assign(chip.dataset, { from: w.checkIn, to: w.checkOut });
      chip.textContent = span(w.checkIn, w.checkOut);
      return chip;
    }),
  );
  part.read.textContent = `${dayOf(readOn)} ${monthOf(readOn)} ${readOn.slice(0, 4)}`;

  const saved = recall();
  if (saved.checkIn && saved.checkOut && calendar.canStay(saved.checkIn, saved.checkOut)) {
    Object.assign(stay, { checkIn: saved.checkIn, checkOut: saved.checkOut });
  } else if (weekends[0]) {
    Object.assign(stay, weekends[0]);
  }
  if (Number.isInteger(saved.guests)) stay.guests = Math.min(villa.guests.max, Math.max(1, saved.guests));

  if (weekends[0]) {
    const { checkIn, checkOut } = weekends[0];
    const left = weekends.filter((w) => w.checkIn.slice(0, 7) === checkIn.slice(0, 7)).length;
    const fill = (name, text) => document.querySelectorAll(`[data-${name}]`).forEach((n) => (n.textContent = text));
    fill('next-weekend', span(checkIn, checkOut));
    fill('weekends-left', `${COUNT[left]} free weekend${left === 1 ? '' : 's'} left in ${monthOf(checkIn)}`);
  }

  drawMonths();
  slot.replaceChildren(root);
  document.body.append(dialog, bar);
  update();
  showMonth(cursor());
  part.months.dispatchEvent(new Event('scroll'));

  new IntersectionObserver(([entry]) => {
    bar.inert = entry.isIntersecting;
  }).observe(slot);

  /** The coming weekends, free or not, soonest first. */
  function weekendsAhead(count) {
    const friday = addDays(calendar.today, (12 - weekday(calendar.today)) % 7);
    return Array.from({ length: count }, (_, i) => {
      const checkIn = addDays(friday, i * 7);
      const checkOut = addDays(checkIn, 2);
      return { checkIn, checkOut, label: span(checkIn, checkOut), free: calendar.canStay(checkIn, checkOut) };
    });
  }

  return { open, setGuests, setStay, weekends: weekendsAhead, guests: stay.guests };
}
