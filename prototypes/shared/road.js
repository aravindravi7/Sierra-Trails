// The last stretch to the villa as a painted road you drive along. The road rises and falls
// like the real track, and the far horizon is the real skyline seen from the house.
import * as art from './lorry.js';

const { INK, PAINT } = art;

// Heights along the track in metres, one every 20 m, from Copernicus DEM GLO-30.
const HEIGHTS = [
  1119.6, 1120.8, 1123.1, 1126.5, 1130.4, 1134.4, 1138.7, 1142.6, 1144.5, 1143.6, 1141.2, 1138.4, 1136.1, 1134.5, 1133.2, 1131.3, 1128.5, 1125.3,
  1122, 1118.4, 1114.5, 1110.6, 1107.4, 1105.3, 1103.6, 1101.7, 1099.7, 1097.2, 1093.5, 1088.7, 1083.5, 1077.8, 1072.1, 1066.6, 1061.1, 1057,
];
// The skyline from the north-east round to the south-west, every three degrees.
const SKYLINE = [
  112, 109, 113, 119, 128, 136, 142, 139, 132, 120, 109, 100, 90, 102, 118, 127, 134, 140, 140, 141, 132, 119, 100, 74, 43, 6, 9, 11, 17, 14,
  15, 19, 28, 31, 31, 44, 38, 14, 19, 48, 78, 106, 125, 135, 134, 138, 141, 142, 133, 125, 117, 110, 106, 93, 81, 65, 61, 63, 71, 78,
];
const NOTCH = 24.6; // where the winter sun comes up, as a position in SKYLINE
const STEP = 220; // painted pixels for 20 m of track
const RISE = 7.4; // painted pixels for a metre of height
export const LENGTH = (HEIGHTS.length - 1) * STEP;
const STOP = LENGTH - 210; // where the Pajero parks
const TAR = 1240; // where the tar ends

const clamp = (low, value, high) => Math.min(high, Math.max(low, value));
const smooth = (from, to, x) => {
  const t = clamp(0, (x - from) / (to - from), 1);
  return t * t * (3 - 2 * t);
};

/** Metres above the sea at a point on the road. */
export function heightAt(x) {
  const at = clamp(0, x / STEP, HEIGHTS.length - 1.001);
  const i = Math.floor(at);
  const t = at - i;
  const [a, b, c, d] = [-1, 0, 1, 2].map((k) => HEIGHTS[clamp(0, i + k, HEIGHTS.length - 1)]);
  return b + 0.5 * t * (c - a + t * (2 * a - 5 * b + 4 * c - d + t * (3 * (b - c) + d - a)));
}
/** How far down the picture the road is. Smooth tar at first, then ruts and stones. */
export function roadY(x) {
  const rough = smooth(TAR, TAR + 260, x) * (1 - smooth(STOP - 260, STOP, x));
  const ruts = Math.sin(x * 0.024) * 4.5 + Math.sin(x * 0.055 + 1) * 3 + Math.sin(x * 0.103 + 2) * 1.6;
  return -(heightAt(x) - HEIGHTS[0]) * RISE + ruts * rough;
}

// ---- the light, from first sun to stars ----

const rgb = (hex) => [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16));
const DAY = [
  { at: 0, top: '#1698ab', mid: '#ffdc6b', low: '#ff8f45', far: '#6a62b4', sea: '#fff0cf', hill: '#23858a', near: '#2f9a55', night: 0 },
  { at: 0.3, top: '#1d9fd6', mid: '#93e2e4', low: '#fff2bd', far: '#5b9fc6', sea: '#ffffff', hill: '#36a67c', near: '#58b548', night: 0 },
  { at: 0.52, top: '#2b93d4', mid: '#a6e3dc', low: '#fff0b0', far: '#5f96c4', sea: '#ffffff', hill: '#3aa274', near: '#66b344', night: 0 },
  { at: 0.64, top: '#4c8fd8', mid: '#ffdf9e', low: '#ffc24d', far: '#7f6db8', sea: '#fff0cf', hill: '#3b9078', near: '#7aa93f', night: 0.03 },
  { at: 0.75, top: '#4a55bd', mid: '#ff9668', low: '#ffd052', far: '#8a4b9e', sea: '#ffd2b4', hill: '#3c7d80', near: '#6f9a3d', night: 0.12 },
  { at: 0.87, top: '#2a1c70', mid: '#cc3580', low: '#ff7f3f', far: '#4b2a80', sea: '#e98aa0', hill: '#2c4683', near: '#2f6a5e', night: 0.42 },
  { at: 1, top: '#120c40', mid: '#38207c', low: '#7a3398', far: '#241c60', sea: '#6a4fa8', hill: '#1c2f66', near: '#1a4a5a', night: 0.72 },
].map((key) => Object.fromEntries(Object.entries(key).map(([name, value]) => [name, typeof value === 'string' ? rgb(value) : value])));

function light(t) {
  const i = clamp(0, DAY.findIndex((key) => key.at >= t) - 1, DAY.length - 2);
  const [a, b] = [DAY[i], DAY[i + 1]];
  const k = clamp(0, (t - a.at) / (b.at - a.at), 1);
  return Object.fromEntries(Object.keys(a).map((name) => [name, Array.isArray(a[name]) ? a[name].map((v, n) => Math.round(v + (b[name][n] - v) * k)) : a[name] + (b[name] - a[name]) * k]));
}
const css = (c, alpha = 1) => `rgb(${c[0]} ${c[1]} ${c[2]} / ${alpha})`;
const tint = (c, k) => c.map((v) => Math.round(k > 0 ? v + (255 - v) * k : v * (1 + k)));

// ---- what stands where ----

const roll = art.dice(42);
const between = (a, b) => a + roll() * (b - a);
const PLANTS = [];
const plant = (kind, x, size = 1, lift = 0) => PLANTS.push({ kind, x, size, lift });
plant('bus', 790, 1.14, -5);
plant('carA', 1120, 0.98, -3);
for (const [x, kind] of [[-250, 'oakA'], [-150, 'bushA'], [-40, 'oakB'], [420, 'bushB'], [1250, 'bushA'], [1500, 'rock'], [1570, 'bushB'], [1650, 'grass'], [2080, 'oakB'], [2170, 'oakA'], [2240, 'bushA'], [2560, 'grass'], [2620, 'rock'], [2860, 'bushB'], [2930, 'grass'], [3090, 'bushA']]) plant(kind, x, between(0.85, 1.1));
for (let x = 3150; x < 4900; x += between(105, 190)) plant(['oakA', 'jack', 'oakB', 'banana', 'jack', 'bushA'][Math.floor(roll() * 6)], x, between(0.86, 1.16));
for (let x = 4600; x < 6350; x += between(120, 200)) plant(roll() < 0.72 ? 'cardamom' : 'oakA', x, between(0.9, 1.2));
for (let x = 6350; x < LENGTH + 40; x += between(150, 240)) plant(['bushA', 'bushB', 'grass', 'banana'][Math.floor(roll() * 4)], x, between(0.8, 1.05));
for (let x = TAR + 90; x < LENGTH; x += between(70, 160)) plant('grass', x, between(0.7, 1.1));
PLANTS.sort((a, b) => a.size - b.size);
const LAMPS = [];
for (let x = 6480; x <= LENGTH + 60; x += 190) LAMPS.push(x);
const STREAM = 5560;

const SPRITES = {
  oakA: [art.oak(1), art.oakBox, 0.92], oakB: [art.oak(5), art.oakBox, 0.76], jack: [art.jack(2), art.jackBox, 1.05], banana: [art.banana(3), art.bananaBox, 0.86],
  cardamom: [art.cardamom(1), art.cardamomBox, 0.95], grass: [art.grass(1), art.grassBox, 0.8], bushA: [art.bush(1), art.bushBox, 0.82], bushB: [art.bush(2), art.bushBox, 0.78],
  rock: [art.rock(), art.rockBox, 0.7], bus: [art.bus(), art.busBox, 1], carA: [art.car(PAINT.canary, PAINT.vermilion), art.carBox, 1],
  medal: [`<g transform="translate(60 60)">${art.medallion()}</g>`, { w: 120, h: 120 }, 1], medalB: [`<g transform="translate(60 60)">${art.medallion(PAINT.magenta, PAINT.peacock, PAINT.canary)}</g>`, { w: 120, h: 120 }, 1],
  band: [art.lotusBand(), { w: 96, h: 40 }, 1],
};

async function paintSprites(scale) {
  const made = {};
  await Promise.all(Object.entries(SPRITES).map(async ([name, [inside, box, size]]) => {
    const w = Math.ceil(box.w * size * scale);
    const h = Math.ceil(box.h * size * scale);
    const picture = new Image();
    picture.src = `data:image/svg+xml,${encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${box.w} ${box.h}">${inside}</svg>`)}`;
    // Some browsers won't decode a drawing ahead of time, but still load it.
    await picture.decode().catch(() => picture.complete || new Promise((resume) => (picture.onload = picture.onerror = resume)));
    const canvas = document.createElement('canvas');
    canvas.width = w;
    canvas.height = h;
    canvas.getContext('2d').drawImage(picture, 0, 0, w, h);
    made[name] = { canvas, w: box.w * size, h: box.h * size };
  }));
  return made;
}

// ---- the horn ----

let sound = null;
/** The little tune of a Kerala bus horn. */
function toot() {
  sound ??= new AudioContext();
  sound.resume();
  const start = sound.currentTime + 0.01;
  const out = sound.createGain();
  out.gain.value = 0.16;
  const tone = sound.createBiquadFilter();
  tone.type = 'bandpass';
  tone.frequency.value = 1150;
  tone.Q.value = 0.7;
  tone.connect(out).connect(sound.destination);
  for (const [at, note, long] of [[0, 392, 0.13], [0.15, 523.3, 0.13], [0.3, 659.3, 0.13], [0.45, 523.3, 0.13], [0.6, 659.3, 0.42]]) {
    for (const detune of [0, 7, -1200]) {
      const reed = sound.createOscillator();
      const breath = sound.createGain();
      reed.type = 'sawtooth';
      reed.frequency.value = note;
      reed.detune.value = detune;
      breath.gain.setValueAtTime(0, start + at);
      breath.gain.linearRampToValueAtTime(0.5, start + at + 0.012);
      breath.gain.setValueAtTime(0.5, start + at + long - 0.03);
      breath.gain.linearRampToValueAtTime(0, start + at + long);
      reed.connect(breath).connect(tone);
      reed.start(start + at);
      reed.stop(start + at + long + 0.02);
    }
  }
}

/**
 * Brings the painted road to life inside `stage`, which holds a canvas, the boards ([data-at]),
 * the herds ([data-herd]), the jeep and the villa. `tell` hears about every frame.
 * Returns { press, release, horn, skip, restart }.
 */
export async function openRoad(stage, tell) {
  const canvas = stage.querySelector('canvas');
  const paint = canvas.getContext('2d', { alpha: false });
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const boards = [...stage.querySelectorAll('[data-at]')].map((element) => ({ element, x: Number(element.dataset.at), shown: null }));
  const herds = [...stage.querySelectorAll('[data-herd]')].map((element) => ({ element, x: Number(element.dataset.herd), gone: 0, waited: 0 }));
  const jeep = stage.querySelector('.jeep');
  const [body, rear, front] = jeep.querySelectorAll('[data-part]');
  const beam = jeep.querySelector('.beam');
  const villa = stage.querySelector('.villa');
  const pool = stage.querySelector('.pool');

  let view = { w: 0, h: 0, k: 1, W: 0, H: 0, dpr: 1, jeep: 0.6 };
  let sprites = null;
  const car = { x: 60, v: 0, pedal: false, rear: { y: 0, v: 0 }, front: { y: 0, v: 0 }, tilt: 0, turn: 0 };
  const camera = { x: 60, y: 0 };
  let rush = null; // a quick ride to one end of the road
  let dust = [];
  let honk = -9;
  let arrived = false;
  const birds = Array.from({ length: 7 }, (_, i) => ({ x: 0.5 + ((i * 37) % 40) / 100, y: 0.2 + ((i * 23) % 17) / 100, size: 0.7 + ((i * 13) % 7) / 10, up: 0 }));
  const stars = Array.from({ length: 90 }, () => [roll(), roll() * 0.62, 0.6 + roll() * 1.5]);

  async function measure() {
    const w = stage.clientWidth;
    const h = stage.clientHeight;
    const k = clamp(0.5, Math.min(h / 860, w / 720), 1.3);
    const dpr = Math.min(devicePixelRatio || 1, 2);
    const fresh = !sprites || Math.abs(k * dpr - view.k * view.dpr) > 0.01;
    view = { w, h, k, W: w / k, H: h / k, dpr, jeep: clamp(0.36, 0.6 * k, 0.72) };
    canvas.width = Math.round(w * dpr);
    canvas.height = Math.round(h * dpr);
    stage.style.setProperty('--tall', `${Math.round(212 * view.jeep)}px`);
    if (fresh) sprites = await paintSprites(k * dpr);
  }

  const horizon = () => view.H * (view.w < 700 ? 0.47 : 0.5);
  const anchor = () => (view.w < 700 ? 0.2 : 0.24);
  const ground = () => (view.w < 700 ? 0.66 : 0.7);
  const toX = (x) => x - camera.x + view.W * anchor();
  const toY = (y) => y - camera.y + view.H * ground();

  // ---- the painting ----

  function ridge(from, y, fill, stroke) {
    paint.beginPath();
    paint.moveTo(-4, view.H + 4);
    for (let x = -4; x <= view.W + 24; x += 20) paint.lineTo(x, y(x + from));
    paint.lineTo(view.W + 24, view.H + 4);
    paint.closePath();
    paint.fillStyle = fill;
    paint.fill();
    if (stroke) {
      paint.strokeStyle = stroke;
      paint.lineWidth = 3;
      paint.stroke();
    }
  }

  /** A bank of cloud: round heads of different sizes with a painted curl in each. */
  function clouds(from, y, size, fill, curl) {
    const first = Math.floor(from / size) - 1;
    const heads = [];
    for (let i = first; (i - 1) * size - from < view.W; i++) {
      const n = Math.sin(i * 2.39);
      heads.push([i * size - from + n * size * 0.2, y + Math.cos(i * 1.31) * size * 0.16, size * (0.74 + n * 0.2)]);
    }
    paint.fillStyle = fill;
    paint.beginPath();
    for (const [x, cy, r] of heads) {
      paint.moveTo(x + r, cy);
      paint.arc(x, cy, r, 0, 7);
    }
    paint.rect(-10, y, view.W + 20, view.H - y);
    paint.fill('nonzero');
    paint.strokeStyle = curl;
    paint.lineWidth = 3.5;
    paint.lineCap = 'round';
    paint.beginPath();
    for (const [x, cy, r] of heads) {
      paint.moveTo(x + Math.cos(3.7) * r * 0.74, cy + Math.sin(3.7) * r * 0.74);
      paint.arc(x, cy, r * 0.74, 3.7, 5.2);
      paint.moveTo(x + Math.cos(4) * r * 0.5, cy + Math.sin(4) * r * 0.5);
      paint.arc(x, cy, r * 0.5, 4, 5);
    }
    paint.stroke();
  }

  function sky(t, now) {
    const { W, H } = view;
    const day = light(t);
    const line = horizon();
    const wash = paint.createLinearGradient(0, 0, 0, line + 60);
    wash.addColorStop(0, css(day.top));
    wash.addColorStop(0.58, css(day.mid));
    wash.addColorStop(1, css(day.low));
    paint.fillStyle = wash;
    paint.fillRect(0, 0, W, H);

    const drift = camera.x * 0.05;
    const sunX = W * (view.w < 700 ? 0.6 : 0.64) - drift * 0.4;
    const morning = 1 - smooth(0.12, 0.5, t);
    const evening = smooth(0.52, 0.66, t) * (1 - smooth(0.84, 0.94, t));
    // First sun in the gap of the real skyline, and the last of it behind the driver.
    for (const [show, x, y] of [[morning, sunX, line - 46 - smooth(0, 0.5, t) * H * 0.7], [evening, W * 0.2, line - 190 + smooth(0.56, 0.92, t) * 210]]) {
      if (show <= 0.01) continue;
      paint.save();
      paint.translate(x, y);
      paint.rotate(now * 0.00003 + camera.x * 0.00006);
      paint.beginPath();
      const far = Math.hypot(W, H) * 1.1;
      for (let i = 0; i < 18; i++) {
        const a = (i / 18) * Math.PI * 2;
        paint.moveTo(0, 0);
        paint.lineTo(Math.cos(a) * far, Math.sin(a) * far);
        paint.lineTo(Math.cos(a + 0.17) * far, Math.sin(a + 0.17) * far);
      }
      paint.fillStyle = `rgb(255 240 150 / ${0.42 * show})`;
      paint.fill();
      paint.restore();
      for (const [r, fill] of [[112, `rgb(255 214 70 / ${0.5 * show})`], [84, `rgb(255 203 31 / ${show})`], [62, `rgb(255 241 168 / ${show})`]]) {
        paint.beginPath();
        paint.arc(x, y, r, 0, 7);
        paint.fillStyle = fill;
        paint.fill();
      }
    }

    const night = smooth(0.84, 1, t);
    if (night > 0) {
      paint.fillStyle = `rgb(255 246 214 / ${night})`;
      for (const [x, y, r] of stars) {
        const twinkle = 0.7 + 0.3 * Math.sin(now * 0.002 + x * 90);
        paint.beginPath();
        paint.arc(x * W, y * H * 0.8, r * twinkle, 0, 7);
        paint.fill();
      }
      const moon = { x: W * (view.w < 700 ? 0.24 : 0.4), y: H * 0.17 };
      paint.beginPath();
      paint.arc(moon.x, moon.y, 40, 0, 7);
      paint.fill();
      paint.fillStyle = css(day.top, night);
      paint.beginPath();
      paint.arc(moon.x + 17, moon.y - 9, 35, 0, 7);
      paint.fill();
    }

    // Painters' birds.
    if (t < 0.9) {
      paint.strokeStyle = `rgb(27 16 54 / ${1 - smooth(0.7, 0.9, t)})`;
      paint.lineWidth = 3.4;
      paint.lineCap = 'round';
      for (const bird of birds) {
        bird.up = Math.max(0, bird.up - 0.004);
        const flap = Math.sin(now * (0.006 + bird.up * 0.02) * bird.size + bird.x * 40) * 6;
        const x = ((bird.x * W * 1.2 + now * 0.012 * bird.size - drift * 1.5) % (W + 120) + W + 120) % (W + 120) - 60;
        const y = bird.y * H - bird.up * 120;
        const s = 13 * bird.size;
        paint.beginPath();
        paint.moveTo(x - s * 1.5, y - flap);
        paint.quadraticCurveTo(x - s * 0.6, y - s * 0.7, x, y);
        paint.quadraticCurveTo(x + s * 0.6, y - s * 0.7, x + s * 1.5, y - flap);
        paint.stroke();
      }
    }

    // The horizon is the real one. Cloud lies in the valley below it until the sun is high.
    const span = 44;
    const shift = NOTCH * span - W * (view.w < 700 ? 0.6 : 0.64) + drift * 0.4;
    const skyline = (x) => {
      const at = clamp(0, x / span, SKYLINE.length - 1.001);
      const i = Math.floor(at);
      const k = at - i;
      return line + 26 - (SKYLINE[i] + (SKYLINE[i + 1] - SKYLINE[i]) * k * k * (3 - 2 * k)) * 1.12;
    };
    ridge(shift, skyline, css(day.far));
    ridge(shift, (x) => skyline(x) + 22 + Math.sin(x * 0.02) * 6, css(tint(day.far, -0.12)));
    const mist = 1 - smooth(0.2, 0.5, t) * 0.55;
    paint.globalAlpha = mist;
    clouds(drift * 1.3 + now * 0.004, line + 34, 74, css(tint(day.sea, -0.07)), css(tint(day.sea, -0.2)));
    clouds(drift * 1.7 + 60 + now * 0.007, line + 74, 58, css(day.sea), css(tint(day.sea, -0.15)));
    paint.globalAlpha = 1;

    // Two rows of round grass hills, painted in bands.
    const fall = (camera.y * 0.12);
    const hill = (x) => line + 122 - fall * 0.4 + Math.sin(x * 0.0031 + 1.2) * 52 + Math.sin(x * 0.0074) * 20;
    const from = camera.x * 0.14;
    ridge(from, hill, css(day.hill), css(tint(day.hill, 0.28)));
    for (let band = 1; band < 5; band++) ridge(from, (x) => hill(x) + band * 27 + Math.sin(x * 0.011 + band * 1.3) * 7, css(tint(day.hill, -0.085 * band)));
    const slope = (x) => line + 222 - fall + Math.sin(x * 0.0024 + 4.1) * 66 + Math.sin(x * 0.0061 + 2) * 22;
    const close = camera.x * 0.33;
    ridge(close, slope, css(day.near), css(tint(day.near, 0.32)));
    for (let band = 1; band < 6; band++) {
      const edge = (x) => slope(x) + band * 34 + Math.sin(x * 0.009 + band * 1.9) * 9;
      ridge(close, edge, css(tint(day.near, -0.08 * band)));
      // Rows of bushes along each band, as a planted hillside looks from across the valley.
      paint.fillStyle = css(tint(day.near, -0.08 * band - 0.17));
      paint.beginPath();
      for (let x = Math.ceil(close / 27) * 27; x < close + W + 27; x += 27) {
        const y = edge(x) + 14;
        paint.moveTo(x - close + 8, y);
        paint.arc(x - close, y, 8, 0, Math.PI, true);
      }
      paint.fill();
    }
    for (let x = Math.floor(close / 170) * 170; x < close + W + 170; x += 170) {
      const n = Math.abs(Math.sin(x * 12.9898)) * 1;
      if (n < 0.35) continue;
      const { canvas: tree, w, h } = sprites[n > 0.7 ? 'oakA' : 'jack'];
      const size = 0.34 + n * 0.1;
      paint.drawImage(tree, x - close + n * 60, slope(x + n * 60) + 12 - h * size, w * size, h * size);
    }
    return day;
  }

  /** One sprite with its foot on the road. */
  function stand({ canvas: picture, w, h }, x, size, lift = 0) {
    const at = toX(x);
    if (at < -w * size || at > view.W + w * size) return;
    paint.drawImage(picture, at - (w * size) / 2, toY(roadY(x)) - h * size + 8 + lift, w * size, h * size);
  }

  function follow(offset) {
    paint.beginPath();
    for (let x = -30; x <= view.W + 40; x += 14) {
      const y = toY(roadY(x + camera.x - view.W * anchor())) + offset;
      x === -30 ? paint.moveTo(x, y) : paint.lineTo(x, y);
    }
  }
  const WORDS = ['Horn OK please', 'Sierra Trails', 'Good friends', 'Hill route', 'Sound horn'];

  function road(day) {
    const { W, H } = view;
    for (const { kind, x, size, lift } of PLANTS) stand(sprites[kind], x, size, lift);

    follow(4);
    paint.lineTo(W + 40, H + 10);
    paint.lineTo(-30, H + 10);
    paint.closePath();
    paint.fillStyle = PAINT.soil;
    paint.fill();

    // Below the road the hill is painted like the side of a lorry.
    const from = camera.x - W * anchor();
    const board = 430;
    for (let n = Math.floor((from - board) / board); n * board < from + W; n++) {
      const x = n * board + board / 2;
      const at = toX(x);
      const angle = Math.atan2(roadY(x + 150) - roadY(x - 150), 300);
      paint.save();
      paint.translate(at, toY(roadY(x)) + 102);
      paint.rotate(angle);
      const tone = [PAINT.peacock, PAINT.violet, PAINT.bottle][((n % 3) + 3) % 3];
      paint.beginPath();
      paint.roundRect(-board / 2 + 12, 0, board - 24, 190, 16);
      paint.fillStyle = tone;
      paint.fill();
      paint.lineWidth = 5;
      paint.strokeStyle = PAINT.canary;
      paint.stroke();
      paint.beginPath();
      paint.roundRect(-board / 2 + 22, 10, board - 44, 170, 10);
      paint.lineWidth = 2.5;
      paint.strokeStyle = PAINT.cream;
      paint.stroke();
      if (n % 2) {
        paint.drawImage(sprites.medal.canvas, -60, 35, 120, 120);
        paint.drawImage(sprites.medalB.canvas, -172, 58, 74, 74);
        paint.drawImage(sprites.medalB.canvas, 98, 58, 74, 74);
      } else {
        const words = WORDS[((n / 2) % WORDS.length + WORDS.length) % WORDS.length];
        paint.font = `46px Shrikhand`;
        paint.textAlign = 'center';
        paint.textBaseline = 'middle';
        paint.fillStyle = PAINT.vermilion;
        paint.fillText(words, 4, 100);
        paint.fillStyle = PAINT.canary;
        paint.fillText(words, 0, 95);
      }
      paint.restore();
    }

    paint.lineJoin = 'round';
    follow(58);
    paint.lineWidth = 62;
    paint.strokeStyle = PAINT.soil;
    paint.stroke();
    const { canvas: band } = sprites.band;
    for (let x = Math.floor(from / 96) * 96; x < from + W + 96; x += 96) {
      const a = toY(roadY(x));
      const b = toY(roadY(x + 96));
      paint.save();
      paint.translate(toX(x), a + 40);
      paint.rotate(Math.atan2(b - a, 96));
      paint.drawImage(band, 0, 0, Math.hypot(96, b - a) + 1.6, 40);
      paint.restore();
    }
    // Tar until the parking spot, then bare red earth.
    follow(16);
    paint.lineWidth = 32;
    paint.strokeStyle = PAINT.earth;
    paint.stroke();
    const tar = toX(TAR);
    if (tar > 0) {
      paint.save();
      paint.beginPath();
      paint.rect(-40, 0, tar + 40, H);
      paint.clip();
      follow(16);
      paint.strokeStyle = '#3d3560';
      paint.stroke();
      follow(15);
      paint.setLineDash([34, 30]);
      paint.lineDashOffset = from;
      paint.lineWidth = 4;
      paint.strokeStyle = PAINT.cream;
      paint.stroke();
      paint.setLineDash([]);
      paint.restore();
    }
    follow(2);
    paint.lineWidth = 6;
    paint.strokeStyle = tar > W ? '#6a5f96' : '#f0a35e';
    paint.stroke();
    paint.fillStyle = '#8f4a2a';
    paint.beginPath();
    for (let x = Math.max(Math.ceil((TAR + 40) / 46) * 46, Math.floor(from / 46) * 46); x < from + W + 46; x += 46) {
      const n = Math.abs(Math.sin(x * 7.13));
      paint.ellipse(toX(x) + n * 30, toY(roadY(x)) + 12 + n * 13, 5 + n * 5, 2.5 + n * 2, 0, 0, 7);
      paint.closePath();
    }
    paint.fill();

    // The stream that runs under the wheels.
    const water = toX(STREAM);
    if (water > -300 && water < W + 300) {
      const y = toY(roadY(STREAM));
      paint.fillStyle = PAINT.sea;
      paint.beginPath();
      paint.ellipse(water, y + 15, 118, 19, Math.atan2(roadY(STREAM + 80) - roadY(STREAM - 80), 160), 0, 7);
      paint.fill();
      paint.strokeStyle = '#c9fbf2';
      paint.lineWidth = 4;
      paint.beginPath();
      for (const [dx, dy, l] of [[-60, 10, 44], [10, 18, 56], [-20, 24, 30], [54, 12, 30]]) {
        paint.moveTo(water + dx, y + dy + dx * 0.1);
        paint.quadraticCurveTo(water + dx + l / 2, y + dy - 6 + dx * 0.1, water + dx + l, y + dy + (dx + l) * 0.1);
      }
      paint.stroke();
    }

    for (const puff of dust) {
      paint.fillStyle = puff.wet ? `rgb(201 251 242 / ${puff.life})` : `rgb(240 178 120 / ${puff.life * 0.85})`;
      paint.beginPath();
      paint.arc(toX(puff.x), toY(puff.y), puff.r, 0, 7);
      paint.fill();
    }

    if (day.night > 0.01) {
      paint.globalCompositeOperation = 'multiply';
      paint.fillStyle = `rgb(74 60 150 / ${day.night * 0.72})`;
      paint.fillRect(0, 0, W, H);
      paint.globalCompositeOperation = 'source-over';
    }
    // Strings of lamps show the way in.
    const glow = smooth(0.1, 0.5, day.night);
    paint.lineWidth = 3;
    LAMPS.forEach((x, i) => {
      const at = toX(x);
      if (at < -220 || at > W + 220) return;
      const foot = toY(roadY(Math.min(x, LENGTH)));
      const top = foot - 176;
      paint.strokeStyle = INK;
      paint.lineWidth = 6;
      paint.beginPath();
      paint.moveTo(at, foot + 4);
      paint.lineTo(at, top);
      paint.stroke();
      if (i === LAMPS.length - 1) return;
      const next = toX(LAMPS[i + 1]);
      const nextTop = toY(roadY(Math.min(LAMPS[i + 1], LENGTH))) - 176;
      const dip = (k) => top + (nextTop - top) * k + Math.sin(k * Math.PI) * 34;
      paint.lineWidth = 2.5;
      paint.beginPath();
      for (let k = 0; k <= 1.001; k += 0.1) paint.lineTo(at + (next - at) * k, dip(k));
      paint.stroke();
      for (let k = 0.1; k < 1; k += 0.2) {
        const lx = at + (next - at) * k;
        const ly = dip(k) + 9;
        if (glow > 0) {
          paint.fillStyle = `rgb(255 203 70 / ${0.28 * glow})`;
          paint.beginPath();
          paint.arc(lx, ly, 22, 0, 7);
          paint.fill();
        }
        paint.fillStyle = glow > 0.4 ? '#ffe89a' : PAINT.canary;
        paint.beginPath();
        paint.arc(lx, ly, 6.5, 0, 7);
        paint.fill();
      }
    });
  }

  // ---- moving things ----

  const wheelbase = () => 252 * (view.jeep / view.k);

  function drive(dt, now) {
    const before = car.x;
    if (rush) {
      rush.t = Math.min(1, rush.t + dt / rush.time);
      const k = rush.t < 0.5 ? 2 * rush.t ** 2 : 1 - (2 - 2 * rush.t) ** 2 / 2;
      car.x = rush.from + (rush.to - rush.from) * k;
      car.v = (car.x - before) / dt;
      for (const herd of herds) herd.gone = car.x > herd.x - 400 ? 1 : 0;
      if (rush.t === 1) {
        rush = null;
        car.v = 0;
      }
    } else {
      // It eases off beside each board, so there is time to read.
      const near = boards.reduce((most, b) => Math.max(most, Math.exp(-(((b.x - car.x - 330) / 210) ** 2))), 0);
      let top = 330 * (1 - 0.42 * near);
      const nose = car.x + wheelbase() * 1.42;
      for (const herd of herds) {
        const gap = herd.x - (herd.element.offsetWidth * view.jeep) / (1.2 * view.k) - nose;
        if (herd.gone || gap < -60 || gap > 300) continue;
        top = Math.min(top, Math.max(0, gap - 34) * 2.2);
        if (gap < 80) {
          herd.waited += dt;
          if (herd.waited > 4.5) scatter(herd); // They get bored, horn or no horn.
        }
      }
      top = Math.min(top, Math.max(0, STOP - car.x) * 1.5 + (car.x < STOP - 1 ? 14 : 0));
      const want = car.pedal ? top : 0;
      car.v += clamp(-620 * dt, want - car.v, (car.pedal ? 300 : 250) * dt);
      if (!car.pedal) car.v = Math.max(0, car.v - 110 * dt);
      car.v = Math.min(car.v, Math.max(top, car.v - 900 * dt));
      car.x = Math.min(STOP, car.x + car.v * dt);
    }
    const speed = car.v;
    car.turn += ((car.x - before) / (47 * (view.jeep / view.k))) * 57.3;

    // Each axle hangs on its own spring.
    const base = wheelbase();
    const hum = Math.sin(now * 0.05) * (car.pedal ? 0.5 : 0.35);
    for (const [axle, x] of [[car.rear, car.x], [car.front, car.x + base]]) {
      const to = roadY(x);
      if (rush || Math.abs(axle.y - to) > 90) Object.assign(axle, { y: to, v: 0 });
      axle.v += ((to - axle.y) * 210 - axle.v * 15) * dt;
      axle.y += axle.v * dt;
    }
    const squat = clamp(-1.6, (speed - (car.last ?? speed)) * 0.09, 2.2);
    car.last = speed;
    car.tilt += (squat - car.tilt) * Math.min(1, dt * 7);

    camera.x += (car.x + speed * 0.16 - camera.x) * (rush ? 1 : 1 - Math.exp(-dt * 5));
    camera.y += (roadY(car.x + base * 0.5 + 120) - camera.y) * (rush ? 1 : 1 - Math.exp(-dt * 4));

    const wet = Math.abs(car.x + base * 0.5 - STREAM) < 170;
    if (speed > 90 && car.x > TAR && dust.length < 46 && Math.random() < dt * (wet ? 70 : 26)) {
      dust.push({ x: car.x - 20 - Math.random() * 20 + (wet && Math.random() < 0.5 ? base : 0), y: roadY(car.x) - 6, vx: -speed * 0.12 - Math.random() * 30, vy: wet ? -190 - Math.random() * 120 : -26 - Math.random() * 34, r: wet ? 5 + Math.random() * 5 : 8 + Math.random() * 9, life: 0.9, wet });
    }
    for (const puff of dust) {
      puff.x += puff.vx * dt;
      puff.y += puff.vy * dt;
      if (puff.wet) puff.vy += 720 * dt;
      else puff.r += 26 * dt;
      puff.life -= dt * (puff.wet ? 1.3 : 1.1);
    }
    dust = dust.filter((puff) => puff.life > 0);

    if (!arrived && car.x > STOP - 3) {
      arrived = true;
      stage.classList.add('arrived');
    }
    return hum;
  }

  function scatter(herd) {
    if (herd.gone) return;
    herd.gone = 1;
    herd.element.classList.add('gone');
  }

  function place(hum) {
    const { k, w } = view;
    for (const board of boards) {
      const x = toX(board.x) * k;
      const show = x > -420 && x < w + 420;
      if (show !== board.shown) board.element.style.visibility = (board.shown = show) ? '' : 'hidden';
      if (show) board.element.style.transform = `translate3d(${x}px, ${toY(roadY(board.x)) * k + 6}px, 0) translate(-50%, -100%)`;
    }
    for (const herd of herds) {
      herd.element.style.transform = `translate3d(${toX(herd.x) * k}px, ${toY(roadY(herd.x)) * k + 14 * k}px, 0) translate(-50%, -100%) scale(${view.jeep / 0.6})`;
    }
    // When the Pajero stops, the villa fills the far side of the picture with the pool in front of it.
    const narrow = w < 700;
    const end = STOP + view.W * (1 - anchor());
    const size = narrow ? (w * 0.9) / 1010 : Math.min((w * 0.5) / 1010, (view.h * 0.6) / 740);
    const floor = toY(roadY(LENGTH)) * k;
    const lift = narrow ? 26 : 62 * k;
    villa.style.transform = `translate3d(${toX(end) * k - 1010 * size - (narrow ? w * 0.02 : 18)}px, ${floor - lift}px, 0) translateY(-100%) scale(${size})`;
    if (size !== view.villa) {
      // Its garden slope ends where the road begins.
      view.villa = size;
      villa.style.clipPath = `inset(-60px -400px ${-(lift / size + 4)}px -200px)`;
    }
    const wide = narrow ? 0.44 : size * 0.98;
    pool.style.transform = `translate3d(${narrow ? toX(end) * k - 620 * wide + 70 : toX(STOP) * k + 252 * view.jeep + 150 * k}px, ${floor + 10 * k}px, 0) translateY(-100%) scale(${wide})`;

    const s = view.jeep;
    const base = wheelbase();
    const x = toX(car.x) * k;
    const y = (value) => toY(value) * k;
    const angle = (Math.atan2(car.front.y - car.rear.y, base) * 180) / Math.PI - car.tilt;
    const middle = { x: x + (base * k) / 2, y: (y(car.rear.y) + y(car.front.y)) / 2 };
    body.style.transform = `translate(${middle.x}px, ${middle.y + hum}px) rotate(${angle}deg) scale(${s}) translate(-242px, -247px)`;
    rear.style.transform = `translate(${x}px, ${y(roadY(car.x)) - 47 * s}px) rotate(${car.turn}deg) scale(${s})`;
    front.style.transform = `translate(${x + base * k}px, ${y(roadY(car.x + base)) - 47 * s}px) rotate(${car.turn + 20}deg) scale(${s})`;
  }

  let last = 0;
  let running = false;
  let seen = true;
  function frame(now) {
    if (!running) return;
    // Parked, only birds and clouds move, so a third of the frames is plenty and saves the battery.
    if (!car.pedal && !rush && car.v < 1 && now - last < 46) {
      requestAnimationFrame(frame);
      return;
    }
    const dt = clamp(0.001, (now - last) / 1000, 0.034);
    last = now;
    const hum = drive(dt, now);
    const t = clamp(0, car.x / STOP, 1);
    paint.setTransform(view.dpr * view.k, 0, 0, view.dpr * view.k, 0, 0);
    const day = sky(t, now);
    road(day);
    place(hum);
    beam.style.opacity = smooth(0.12, 0.5, day.night);
    stage.style.setProperty('--night', day.night.toFixed(3));
    const ahead = herds.find((herd) => !herd.gone && herd.waited > 0.25);
    tell({ share: t, left: Math.round(((STOP - car.x) / STEP) * 20), height: Math.round(heightAt(car.x)), blocked: ahead?.element.dataset.kind, arrived, moving: car.v > 5 });
    requestAnimationFrame(frame);
  }
  function wake() {
    const should = seen && !document.hidden;
    if (should && !running) {
      running = true;
      last = performance.now();
      requestAnimationFrame(frame);
    } else if (!should) {
      running = false;
      car.pedal = false;
    }
  }

  await document.fonts.load('46px Shrikhand').catch(() => {});
  await measure();
  camera.y = roadY(car.x + wheelbase() * 0.5 + 120);
  for (const [axle, x] of [[car.rear, car.x], [car.front, car.x + wheelbase()]]) axle.y = roadY(x);
  if (calm) {
    car.x = camera.x = STOP;
    for (const herd of herds) scatter(herd);
    camera.y = roadY(STOP + wheelbase() * 0.5 + 120);
    for (const [axle, x] of [[car.rear, car.x], [car.front, car.x + wheelbase()]]) axle.y = roadY(x);
  }
  new ResizeObserver(() => measure()).observe(stage);
  new IntersectionObserver(([entry]) => {
    seen = entry.isIntersecting;
    wake();
  }).observe(stage);
  document.addEventListener('visibilitychange', wake);
  wake();

  const ride = (to, time) => {
    rush = { from: car.x, to, t: 0, time };
  };
  return {
    press() {
      if (!arrived) car.pedal = true;
    },
    release() {
      car.pedal = false;
    },
    horn() {
      honk = performance.now();
      try {
        toot();
      } catch {
        // Some browsers refuse sound. The goats still move.
      }
      for (const bird of birds) bird.up = 1;
      for (const herd of herds) if (herd.x - car.x < 900 && herd.x > car.x) scatter(herd);
    },
    skip: () => ride(STOP, 2.6),
    restart() {
      arrived = false;
      stage.classList.remove('arrived');
      for (const herd of herds) {
        Object.assign(herd, { gone: 0, waited: 0 });
        herd.element.classList.remove('gone');
      }
      ride(60, 2.2);
    },
    jump(share) {
      car.x = camera.x = 60 + (STOP - 60) * share;
      camera.y = roadY(car.x + wheelbase() * 0.5 + 120);
      for (const herd of herds) if (herd.x < car.x + 500) scatter(herd);
    },
  };
}
