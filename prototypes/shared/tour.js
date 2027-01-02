// "Look around the house": a photo of the villa whose rooms light up one by one, a plan of
// the same rooms as buttons, and one long row of photos that walks through all of them.
import { rooms as firstPhotos } from './rooms.js';
import { addArrows } from './row.js';

// Each lit room is a cut-out laid over the dark photo: left, top and width in the photo's 1900 × 980 units.
const LIT = [
  { room: 'loft', src: 'media/lit-loft.webp', at: [710, 135, 906] },
  { room: 'bed2', src: 'media/lit-bed2.webp', at: [859, 462, 431] },
  { room: 'living', src: 'media/lit-living.webp', at: [1190, 431, 288] },
  { room: 'bed1', src: 'media/lit-bed1.webp', at: [1359, 442, 234] },
  { room: 'bed3', src: 'media/lit-bed3.webp', at: [894, 644, 379] },
  { room: 'sunken', src: 'media/lit-sunken.webp', at: [1161, 609, 378] },
  { room: 'bed4', src: 'media/lit-bed4.webp', at: [1371, 583, 183] },
  { room: 'pool', src: 'media/lit-pool.webp', at: [0, 424, 468] },
  // The bunk room is at the back, but its own windows show on the pool side, behind the loft stairs.
  { room: 'bunk', src: 'media/lit-bunk.webp', at: [714, 425, 188] },
];

const OUTLINES = {
  loft: '806,145 1285,160 1306,193 1507,182 1539,333 1607,460 1080,535 1023,467 740,447 720,353',
  bed2: '866,486 982,507 1014,497 1045,486 1082,533 1257,512 1257,634 1036,684 992,662 980,655 868,618',
  bunk: '764,474 813,468 855,484 855,547 824,541 814,561 789,559 764,552',
  living: '1257,512 1424,490 1424,602 1257,634',
  bed1: '1424,490 1527,476 1532,520 1574,516 1574,574 1424,603',
  bed3: '900,690 925,697 983,663 1000,690 1036,685 1228,655 1228,805 1045,860 985,812 960,770 905,712',
  sunken: '1228,655 1262,650 1400,625 1466,643 1392,668 1388,752 1505,742 1520,790 1300,850 1228,806',
  bed4: '1395,672 1466,645 1432,632 1512,612 1520,612 1520,712 1395,757',
  pool: '0,500 70,495 318,490 455,530 455,610 195,665 190,572 0,578',
};

const widthOf = (file) => Number(file.match(/-(\d+)\.webp$/)[1]);
const picture = ({ small, large, caption, alt, from }) => {
  const tall = widthOf(small) === 640;
  const sizes = tall ? '(max-width: 1000px) min(80vw, 420px), 21vw' : '(max-width: 1000px) min(100vw, 600px), 43vw';
  return `<figure><img src="${small}" srcset="${small} ${widthOf(small)}w, ${large} ${widthOf(large)}w" sizes="${sizes}" width="${tall ? 640 : 800}" height="${tall ? 853 : 533}" loading="lazy" alt="${alt}"${from ? ` style="object-position: ${from} 50%"` : ''}><figcaption>${caption}</figcaption></figure>`;
};
const article = ({ id, name, where, text, has, photos }) => `
  <article class="room" data-room="${id}">
    <div class="shots">${photos.map((p) => (Array.isArray(p) ? `<div class="pair">${p.map(picture).join('')}</div>` : picture(p))).join('')}</div>
    <div class="about"><h3>${name}</h3><p class="where">${where}</p><p>${text}</p>${has ? `<p class="has">${has}</p>` : ''}</div>
  </article>`;
const button = (id, label) => `<button type="button" data-room="${id}" style="grid-area: ${id}">${label}</button>`;

// The courtyard is behind the house, so like the bunk room it has no window of its own on this photo.
const tourOf = (rooms, court) => `
  <div>
    <div class="estate"><div class="pan">
      <img src="media/estate-1600.webp" srcset="media/estate-900.webp 900w, media/estate-1600.webp 1600w" sizes="(max-width: 1000px) 175vw, 52vw" width="1600" height="825" loading="lazy" alt="The house at dusk seen from the hillside, with the pool to its left">
      ${LIT.map(({ room, src, at: [x, y, w] }) => `<img class="lit" data-room="${room}" src="${src}" style="--x: ${x}; --y: ${y}; --w: ${w}" loading="lazy" alt="">`).join('')}
      <svg viewBox="0 0 1900 980" aria-hidden="true">${Object.entries(OUTLINES).map(([room, points]) => `<polygon class="hit" data-room="${room}" points="${points}"/>`).join('')}</svg>
    </div></div>
    <div class="plan${court ? ' with-court' : ''}" role="group" aria-label="Rooms, placed as in the photo">
      ${button('loft', '<span>Loft</span>')}
      <p style="grid-area: first">First floor</p>
      ${button('bed2', 'Bedroom two')}${button('living', 'Living and dining')}${button('bunk', 'Bunk room')}${button('bed1', 'Bedroom one')}${court ? button('court', 'Courtyard') : ''}
      <p style="grid-area: ground">Ground floor</p>
      ${button('bed3', 'Bedroom three')}${button('sunken', 'Sunken living')}${button('bed4', 'Bedroom four')}
      ${button('pool', 'Pool')}
    </div>
  </div>
  <div class="stroll">
    <p class="unseen" aria-live="polite"></p>
    <div class="walk" tabindex="0" role="group" aria-label="Photos, room by room">${rooms.map(article).join('')}</div>
  </div>`;

/** Fills an empty <div class="tour"> and brings it to life. Needs tour.css. */
export function mountTour(tour, rooms = firstPhotos) {
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  tour.innerHTML = tourOf(rooms, rooms.some(({ id }) => id === 'court'));
  const walk = tour.querySelector('.walk');
  const articles = [...walk.querySelectorAll('.room')];
  const lamps = [...tour.querySelectorAll('.lit, .plan button')];
  const spoken = tour.querySelector('[aria-live]');
  let inside = articles[0];
  let greeting = false;

  const light = (lit) => lamps.forEach((lamp) => lamp.classList.toggle('on', lit.includes(lamp.dataset.room)));
  // Photos further along the row load only when someone is about to reach them.
  const ready = (room) => room?.querySelectorAll('img').forEach((photo) => (photo.loading = 'eager'));

  function show(room) {
    inside = room;
    greeting = false;
    tour.dataset.at = room.dataset.room;
    light([room.dataset.room]);
    for (const other of articles) other.classList.toggle('on', other === room);
    for (const button of tour.querySelectorAll('.plan button')) {
      if (button.dataset.room === room.dataset.room) button.setAttribute('aria-current', 'true');
      else button.removeAttribute('aria-current');
    }
  }
  function enter(room) {
    show(room);
    for (const near of [room, room.nextElementSibling, room.previousElementSibling]) ready(near);
  }
  const pointedAt = (event) => {
    const name = event.target.closest?.('.plan button, .hit')?.dataset.room;
    return articles.find((room) => room.dataset.room === name);
  };

  tour.addEventListener('click', (event) => {
    const room = pointedAt(event);
    if (!room) return;
    walk.scrollTo({ left: room.offsetLeft - articles[0].offsetLeft, behavior: 'instant' });
    if (room !== inside && !still) walk.animate({ opacity: [0.2, 1] }, 350);
    enter(room);
    spoken.textContent = [...room.querySelectorAll('h3, .where')].map((line) => line.textContent).join(', ');
  });
  tour.addEventListener('pointerover', (event) => {
    const room = event.pointerType === 'mouse' ? pointedAt(event) : undefined;
    for (const lamp of lamps) lamp.classList.toggle('hint', lamp.dataset.room === room?.dataset.room);
    ready(room);
  });
  tour.addEventListener('pointerleave', () => lamps.forEach((lamp) => lamp.classList.remove('hint')));
  walk.addEventListener(
    'scroll',
    () => {
      const middle = walk.scrollLeft + walk.clientWidth / 2;
      const room = articles.findLast((candidate) => candidate.offsetLeft <= middle) ?? articles[0];
      if (room !== inside) enter(room);
    },
    { passive: true },
  );
  addArrows(walk);
  show(inside);

  // The first time the house comes into view, its lights go on one after another.
  new IntersectionObserver(
    async ([entry], watch) => {
      if (!entry.isIntersecting) return;
      watch.disconnect();
      enter(inside);
      if (still) return;
      greeting = true;
      const lit = [inside.dataset.room];
      for (const room of ['bed1', 'bed2', 'loft', 'sunken', 'bed3', 'bed4', 'pool']) {
        await new Promise((resume) => setTimeout(resume, 170));
        if (!greeting) return;
        light([...lit, room]);
        lit.push(room);
      }
      await new Promise((resume) => setTimeout(resume, 900));
      if (greeting) light([inside.dataset.room]);
    },
    { threshold: 0.6 },
  ).observe(tour.querySelector('.estate'));
}
