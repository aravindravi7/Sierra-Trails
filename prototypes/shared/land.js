// A WebGL2 model of the real hills around the villa: 4.8 km across in detail, and a coarser
// ring of land out to 9 km for the horizon. Heights come from 30 m Copernicus elevation,
// colours from Sentinel-2 satellite photos, buildings and the track from open maps.
// Places are given in metres east and north of the house.
import { houses } from './houses.js';

const HALF = 2400;
const CELLS = 256;
const FAR = 9000; // the ring of land beyond reaches this far
const SIDE = CELLS + 1;
const HOME = 1043; // metres above the sea at the pool deck
const FLOOR = 170; // where the model is cut off below
const STRETCH = 1.15; // heights are drawn a touch taller than life, as on most relief models
const RAD = Math.PI / 180;

/** The off-road track, from the clearing beside the view-point road to the house. */
export const track = [
  [-640, 128], [-592, 142], [-545, 176], [-502, 192], [-466, 160], [-428, 120], [-392, 112], [-346, 132],
  [-298, 149], [-248, 150], [-200, 131], [-150, 97], [-104, 66], [-62, 43], [-34, 24],
];

// ---- shaders ----

const COMMON = `#version 300 es
precision highp float;
precision highp int;
uniform mat4 camera;
uniform sampler2D picture;
uniform float cloud, dusk, haze;
const vec3 SUN = vec3(0.828, 0.423, 0.369); // half past seven on a winter morning
vec4 project(vec3 p) { return camera * vec4(p.x, (p.y - ${HOME}.0) * ${STRETCH}, p.z, 1.0); }
vec3 ground(vec2 p, float blur) { return textureLod(picture, p / ${2 * HALF}.0 + 0.5, blur).rgb; }
float hash(vec2 p) { return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5); }
/* evening: the light goes blue, the house and its yard glow */
vec3 evening(vec3 c, vec3 p) {
  float grey = dot(c, vec3(0.3, 0.59, 0.11));
  vec3 night = mix(vec3(grey), c, 0.8) * vec3(0.31, 0.37, 0.37) + vec3(0.004, 0.010, 0.016);
  vec2 d = p.xz - vec2(6.0, 8.0); night += c * vec3(1.0, 0.60, 0.26) * exp(-dot(d, d) / 420.0) * 0.55;
  return mix(c, night, dusk);
}
/* air between the eye and the hills: only wanted when the camera is down among them */
vec3 airy(vec3 c, vec4 seen) {
  vec3 air = mix(vec3(0.80, 0.87, 0.90), vec3(0.29, 0.34, 0.41), dusk);
  return mix(c, air, 1.0 - exp(-seen.w * haze / 3600.0));
}
/* whatever lies under the cloud fades into it */
vec3 misty(vec3 c, float height) {
  vec3 mist = mix(vec3(0.84, 0.90, 0.94), vec3(0.17, 0.22, 0.31), dusk);
  return mix(c, mist, smoothstep(cloud + 35.0, cloud - 60.0, height) * 0.92);
}
`;

const LAND = [
  `${COMMON}
in vec3 spot; in float below;
out vec3 at; out float under; out vec4 seen;
void main() { at = spot; under = below; gl_Position = seen = project(spot); }`,
  `${COMMON}
uniform float lines; uniform bool wall;
in vec3 at; in float under; in vec4 seen;
out vec4 colour;
float contour(float every, float width) {
  float a = at.y / every, w = fwidth(a);
  return (1.0 - smoothstep(width - 0.5, width + 0.5, abs(fract(a - 0.5) - 0.5) / w)) * (1.0 - smoothstep(0.2, 0.5, w));
}
float grain(vec2 p) {
  vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
void main() {
  if (wall) {
    /* a slice through the hill: dark soil, red laterite, then rock */
    float wave = under + grain(vec2(at.x + at.z, at.y) / 60.0) * 26.0;
    vec3 c = mix(vec3(0.24, 0.17, 0.10), vec3(0.60, 0.31, 0.18), smoothstep(8.0, 34.0, wave));
    c = mix(c, vec3(0.44, 0.35, 0.29), smoothstep(60.0, 240.0, wave));
    c *= 0.93 + 0.10 * grain(vec2((at.x + at.z) / 260.0, at.y / 16.0));
    vec3 side = normalize(cross(dFdx(at), dFdy(at)));
    c *= 0.62 + 0.62 * max(dot(side, SUN), 0.0);
    c = mix(c, ground(at.xz, 2.0), step(0.04, haze)); /* among the hills there is no cut edge to show */
    colour = vec4(airy(evening(c, at), seen), 1.0);
    return;
  }
  vec3 c = texture(picture, at.xz / ${2 * HALF}.0 + 0.5).rgb;
  /* up close the satellite photo runs out of detail, so add blades of grass */
  float close = 1.0 - smoothstep(0.25, 1.6, max(fwidth(at.x), fwidth(at.z)));
  vec2 blade = mat2(0.8, 0.6, -0.6, 0.8) * at.xz;
  float tuft = grain(blade * vec2(1.7, 0.7)) * 0.5 + grain(blade * vec2(0.45, 0.31)) * 0.32 + grain(at.xz * 0.11) * 0.18;
  c *= 1.0 + close * (tuft - 0.5) * 0.42;
  c = mix(c, vec3(1.0, 0.98, 0.9), max(contour(20.0, 0.5) * 0.20, contour(100.0, 0.9) * 0.42) * lines);
  colour = vec4(airy(misty(evening(c, at), at.y), seen), 1.0);
}`,
];

const BEYOND = [
  `${COMMON}
in vec3 spot;
out vec3 at; out vec4 seen;
void main() { at = spot; gl_Position = seen = project(spot); }`,
  `${COMMON}
in vec3 at; in vec4 seen;
out vec4 colour;
void main() {
  if (max(abs(at.x), abs(at.z)) < ${HALF}.0) discard;
  vec3 c = texture(picture, at.xz / ${2 * FAR}.0 + 0.5).rgb;
  float a = smoothstep(0.03, 0.2, haze);
  colour = vec4(airy(misty(evening(c, at), at.y), seen) * a, a);
}`,
];

const SKY = [
  `#version 300 es
out vec2 at;
void main() { at = vec2(gl_VertexID == 1 ? 3.0 : -1.0, gl_VertexID == 2 ? 3.0 : -1.0); gl_Position = vec4(at, 0.9999, 1.0); }`,
  `#version 300 es
precision highp float;
uniform float haze, dusk, horizon, wide; uniform vec3 sun;
in vec2 at; out vec4 colour;
void main() {
  float up = max(at.y - horizon, 0.0);
  vec3 low = mix(vec3(0.80, 0.87, 0.90), vec3(0.92, 0.66, 0.51), dusk), high = mix(vec3(0.42, 0.63, 0.80), vec3(0.36, 0.48, 0.66), dusk);
  vec3 c = mix(low, high, 1.0 - exp(-up * 1.35));
  float d = length((at - sun.xy) * vec2(wide, 1.0));
  c += vec3(1.0, 0.78, 0.48) * (exp(-d * 2.6) * 0.5 + exp(-d * 0.9) * 0.18) * step(0.0, sun.z) * (1.0 - dusk);
  float a = smoothstep(0.03, 0.2, haze);
  c += (fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453) - 0.5) / 200.0; /* keeps the gradient from banding */
  colour = vec4(clamp(c, 0.0, 1.0) * a, a);
}`,
];

const TREES = [
  `${COMMON}
in vec3 corner, face; in vec4 tree;
out vec3 tint, leaf;
void main() {
  float vary = hash(tree.xz), turn = vary * 6.28;
  mat2 spin = mat2(cos(turn), sin(turn), -sin(turn), cos(turn));
  vec3 q = corner, n = face; q.xz = spin * q.xz; n.xz = spin * n.xz;
  vec3 p = tree.xyz + q * tree.w * vec3(0.52, 0.42 + vary * 0.2, 0.52) + vec3(0, tree.w * 0.36, 0);
  vec3 leaves = mix(vec3(0.13, 0.25, 0.09), vec3(0.33, 0.42, 0.14), vary * vary);
  vec3 c = mix(ground(tree.xz, 3.0), leaves, 0.62);
  c *= 0.42 + 0.80 * max(dot(n, SUN), 0.0) + 0.34 * (q.y * 0.5 + 0.5);
  leaf = corner * tree.w * 0.9 + tree.xyz;
  gl_Position = project(p);
  tint = airy(misty(evening(c, p), p.y), gl_Position);
}`,
  `#version 300 es
precision highp float;
in vec3 tint, leaf; out vec4 colour;
float hash(vec3 p) { return fract(sin(dot(p, vec3(41.3, 289.1, 97.7))) * 43758.5); }
float speckle(vec3 p) {
  vec3 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
  vec4 low = vec4(hash(i), hash(i + vec3(1, 0, 0)), hash(i + vec3(0, 1, 0)), hash(i + vec3(1, 1, 0)));
  vec4 high = vec4(hash(i + vec3(0, 0, 1)), hash(i + vec3(1, 0, 1)), hash(i + vec3(0, 1, 1)), hash(i + vec3(1, 1, 1)));
  vec4 k = mix(low, high, f.z); vec2 m = mix(k.xz, k.yw, f.x); return mix(m.x, m.y, f.y);
}
void main() {
  float close = smoothstep(0.8, 0.1, max(fwidth(leaf.x), fwidth(leaf.y)));
  colour = vec4(tint * (1.0 + close * (speckle(leaf * 0.9) * 0.6 + speckle(leaf * 2.3) * 0.4 - 0.5) * 0.9), 1.0);
}`,
];

const PLAIN = `#version 300 es
precision mediump float;
in vec3 tint; out vec4 colour;
void main() { colour = vec4(tint, 1.0); }`;

const HOUSES = [
  `${COMMON}
in vec3 corner, face; in vec3 place; in vec3 size;
out vec3 tint;
void main() {
  float s = sin(size.z), c = cos(size.z), h = 3.4 + hash(place.xz) * 1.6;
  vec2 turnX = vec2(c, -s), turnZ = vec2(s, c);
  vec2 q = corner.x * size.x * turnX + corner.z * size.y * turnZ, n = face.x * turnX + face.z * turnZ;
  vec3 p = place + vec3(q.x, corner.y * h, q.y), normal = vec3(n.x, face.y, n.y);
  float kind = hash(place.zx + 3.0);
  vec3 roof = kind < 0.34 ? vec3(0.66, 0.36, 0.25) : kind < 0.6 ? vec3(0.86, 0.86, 0.82) : kind < 0.78 ? vec3(0.45, 0.58, 0.68) : vec3(0.74, 0.70, 0.62);
  vec3 paint = (face.y > 0.1 ? roof : vec3(0.92, 0.88, 0.80)) * (0.52 + 0.62 * max(dot(normal, SUN), 0.0));
  vec3 night = paint * vec3(0.36, 0.42, 0.50) + (face.y > 0.1 ? 0.0 : step(0.45, hash(place.xz + 9.0))) * vec3(0.95, 0.62, 0.28);
  gl_Position = project(p);
  tint = airy(misty(mix(paint, night, dusk), p.y), gl_Position);
}`,
  PLAIN,
];

const VILLA = [
  `${COMMON}
uniform float scale;
in vec3 corner, face, paint; in float glow;
out vec3 tint;
void main() {
  vec3 p = vec3(0, ${HOME}.0, 0) + corner * scale;
  float glass = max(glow, 0.0), lit = abs(glow);
  vec3 day = mix(paint, vec3(0.24, 0.29, 0.31), glass) * (0.56 + 0.64 * max(dot(face, SUN), 0.0));
  vec3 night = paint * (vec3(0.44, 0.50, 0.60) * (1.0 - lit) + lit * vec3(0.95, 0.88, 0.80));
  gl_Position = project(p);
  tint = airy(misty(mix(day, night, dusk), p.y), gl_Position);
}`,
  PLAIN,
];

const TRACK = [
  `${COMMON}
uniform float wide;
in vec3 spot; in vec3 side;
out float along;
void main() { along = side.z; gl_Position = project(spot + vec3(side.x * wide, 1.5 + wide * 0.25, side.y * wide)); gl_Position.z -= 0.0004 * gl_Position.w; }`,
  `#version 300 es
precision highp float;
uniform float drawn, wide; uniform vec3 ink;
in float along; out vec4 colour;
void main() {
  if (along > drawn || fract(along / (wide * 5.0)) > 0.62) discard;
  colour = vec4(ink, 1.0);
}`,
];

const CLOUD = [
  `${COMMON}
uniform float layer;
in vec3 spot;
out vec2 at; out float gap; out vec4 seen;
void main() {
  float height = cloud + layer * 62.0;
  at = spot.xz; gap = height - spot.y;
  gl_Position = seen = project(vec3(spot.x, height, spot.z));
}`,
  `#version 300 es
precision highp float;
uniform sampler2D fluff;
uniform float layer, drift, dusk, haze, soft; uniform bool outer;
in vec2 at; in float gap; in vec4 seen;
out vec4 colour;
void main() {
  if (gap < 0.0 || (outer && max(abs(at.x), abs(at.y)) < ${HALF + 420}.0)) discard;
  vec2 p = at / 3100.0;
  float puff = texture(fluff, p + drift * vec2(0.011, 0.004)).r * 0.6 + texture(fluff, p * 2.9 - drift * vec2(0.005, 0.012)).r * 0.28 + texture(fluff, p * 7.7 + drift * 0.02).r * 0.12;
  float body = smoothstep(layer * 0.62 + 0.02, layer * 0.62 + 0.24, puff);
  /* as a model on a table the cloud spills over the edge; down among the hills it runs to the horizon */
  float rim = 1.0 - smoothstep(-40.0, 330.0, length(max(abs(at) - ${HALF}.0 + 60.0, 0.0)) + puff * 90.0 - 60.0);
  rim = mix(rim, 1.0, smoothstep(0.03, 0.2, haze));
  float a = body * smoothstep(0.0, soft, gap) * rim * mix(0.92, 0.42, layer);
  vec3 day = mix(vec3(0.72, 0.81, 0.90), vec3(1.0, 0.99, 0.96), clamp(layer * 0.75 + puff * 0.55 - 0.05, 0.0, 1.0));
  vec3 c = mix(day, day * vec3(0.26, 0.32, 0.45), dusk);
  vec3 air = mix(vec3(0.80, 0.87, 0.90), vec3(0.29, 0.34, 0.41), dusk);
  colour = vec4(mix(c, air, (1.0 - exp(-seen.w * haze / 5200.0)) * 0.85) * a, a);
}`,
];

// ---- shapes ----

function shape() {
  const data = [];
  const flat = (points, paint, glow = 0) => {
    const [a, b, c] = points;
    const [u, v] = [b.map((k, i) => k - a[i]), c.map((k, i) => k - a[i])];
    const n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]];
    const l = Math.hypot(...n) || 1;
    for (let i = 1; i < points.length - 1; i++) for (const p of [a, points[i], points[i + 1]]) data.push(...p, ...n.map((k) => k / l), ...paint, glow);
  };
  return { data, flat };
}

/** A block between two corners, seen from outside, without its underside. */
function block({ flat }, [x0, y0, z0], [x1, y1, z1], paint, glow) {
  flat([[x0, y1, z0], [x0, y1, z1], [x1, y1, z1], [x1, y1, z0]], paint, glow);
  flat([[x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]], paint, glow);
  flat([[x1, y0, z0], [x0, y0, z0], [x0, y1, z0], [x1, y1, z0]], paint, glow);
  flat([[x1, y0, z1], [x1, y0, z0], [x1, y1, z0], [x1, y1, z1]], paint, glow);
  flat([[x0, y0, z0], [x0, y0, z1], [x0, y1, z1], [x0, y1, z0]], paint, glow);
}

/** The house as it stands: x runs from the pool side to the hill side, z towards the valley. */
function villaShape() {
  const s = shape();
  const [stone, white, wood, slate, eave, lamp, water] = [[0.4, 0.41, 0.42], [0.95, 0.94, 0.91], [0.56, 0.36, 0.22], [0.31, 0.38, 0.5], [0.2, 0.22, 0.26], [1, 0.7, 0.33], [0.2, 0.8, 0.86]];
  const pane = (x0, x1, y0, y1, z, glow = 1) => s.flat([[x0, y0, z], [x1, y0, z], [x1, y1, z], [x0, y1, z]], lamp, glow);
  block(s, [-7, -14, -4], [9.4, -0.3, 3.4], stone);
  block(s, [-8.4, -0.3, -5], [9.6, 3, 2.4], white);
  block(s, [-7.4, -0.45, 2.4], [10.6, -0.05, 5], wood);
  block(s, [-7.4, 0.95, 4.85], [10.6, 1.08, 5], wood);
  for (const x of [-7.4, -4.4, -1.5, 1.4, 4.4, 7.4, 10.4]) block(s, [x, -0.05, 4.86], [x + 0.14, 1, 5], eave);
  // three rooms on each floor: bedroom, living room, bedroom
  for (const [a, b] of [[-6, -1.6], [5.2, 8.6]]) pane(a, b, -2.9, -0.8, 3.46, 0.8);
  pane(-0.6, 4.2, -3, -0.7, 3.46);
  for (const [a, b] of [[-7.4, -2], [5.4, 9]]) pane(a, b, 0.1, 2.6, 2.46, 0.8);
  pane(-0.8, 3.8, 0.1, 2.6, 2.46);
  s.flat([[-8.46, 0.4, -2], [-8.46, 0.4, 1.9], [-8.46, 2.7, 1.9], [-8.46, 2.7, -2]], lamp, 0.55);
  // the main roof with its two glass ends
  const [low, top, front, back, ridge] = [2.7, 9.8, 5.2, -7.4, -1.3];
  s.flat([[-9.8, low, front], [10.8, low, front], [10.8, top, ridge], [-9.8, top, ridge]], slate);
  s.flat([[10.8, low, back], [-9.8, low, back], [-9.8, top, ridge], [10.8, top, ridge]], slate);
  s.flat([[-9.8, low - 0.3, front], [10.8, low - 0.3, front], [10.8, low, front], [-9.8, low, front]], eave);
  s.flat([[-8.7, 3, back + 1.2], [-8.7, 3, front - 1.3], [-8.7, top - 1, ridge]], lamp, 0.9);
  s.flat([[9.8, 3, front - 1.3], [9.8, 3, back + 1.2], [9.8, top - 1, ridge]], lamp, 0.6);
  // the two big gables towards the valley, each with a balcony
  for (const x of [-2.4, 4.7]) {
    const [wide, peak, foot, face] = [3.3, 9.7, 4.5, 4];
    s.flat([[x - 2.4, 3.9, face], [x + 2.4, 3.9, face], [x + 2.4, 5.4, face], [x, peak - 0.9, face], [x - 2.4, 5.4, face]], lamp, 1);
    for (const side of [-1, 1]) {
      const run = [[x + side * wide, foot, face + 1.1], [x, peak, face + 1.1], [x, peak, ridge], [x + side * wide, foot, ridge + 1]];
      s.flat(side < 0 ? run : run.toReversed(), slate);
      s.flat([[x + side * wide, foot - 0.35, face + 1.12], [x + side * wide, foot, face + 1.12], [x, peak, face + 1.12], [x, peak - 0.45, face + 1.12]], eave);
    }
    block(s, [x - 2.4, 3.6, face], [x + 2.4, 4.6, face + 0.8], wood);
  }
  // the pool on its dark wall, the deck and the benches
  block(s, [-33, -14, -31], [-11, -0.2, -20.4], wood);
  block(s, [-31.4, -14, -26.6], [-16.4, 0, -19.6], [0.1, 0.11, 0.12]);
  s.flat([[-31.2, 0.06, -26.4], [-31.2, 0.06, -19.7], [-16.6, 0.06, -19.7], [-16.6, 0.06, -26.4]], water, -0.85);
  block(s, [-34, 0, -31.6], [-9, 1.3, -31.3], white);
  // turned to face the valley: the long side runs to bearing 118 degrees
  const [e, n] = [Math.sin(118 * RAD), -Math.cos(118 * RAD)];
  const out = new Float32Array(s.data);
  for (let i = 0; i < out.length; i += 10) for (const k of [i, i + 3]) [out[k], out[k + 2]] = [out[k] * e - out[k + 2] * n, out[k] * n + out[k + 2] * e];
  return out;
}

/** A plain house, one unit across, with a pitched roof. */
function houseShape() {
  const s = shape();
  block(s, [-0.5, -1.5, -0.5], [0.5, 0.75, 0.5], [0, 0, 0]);
  s.flat([[-0.56, 0.7, 0.6], [0.56, 0.7, 0.6], [0.56, 1.35, 0], [-0.56, 1.35, 0]], [0, 0, 0]);
  s.flat([[0.56, 0.7, -0.6], [-0.56, 0.7, -0.6], [-0.56, 1.35, 0], [0.56, 1.35, 0]], [0, 0, 0]);
  return s.data;
}

/** A tree crown: a ball with a few dents, rounder for trees that are seen from close by. */
function crownShape(round) {
  const data = [];
  const g = (1 + Math.sqrt(5)) / 2;
  const unit = (p) => p.map((k) => k / Math.hypot(...p));
  const v = [[-1, g, 0], [1, g, 0], [-1, -g, 0], [1, -g, 0], [0, -1, g], [0, 1, g], [0, -1, -g], [0, 1, -g], [g, 0, -1], [g, 0, 1], [-g, 0, -1], [-g, 0, 1]].map(unit);
  let faces = ['0 11 5', '0 5 1', '0 1 7', '0 7 10', '0 10 11', '1 5 9', '5 11 4', '11 10 2', '10 7 6', '7 1 8', '3 9 4', '3 4 2', '3 2 6', '3 6 8', '3 8 9', '4 9 5', '2 4 11', '6 2 10', '8 6 7', '9 8 1'].map((f) => f.split(' ').map((i) => v[i]));
  if (round) {
    faces = faces.flatMap(([a, b, c]) => {
      const [ab, bc, ca] = [[a, b], [b, c], [c, a]].map(([p, q]) => unit(p.map((k, i) => k + q[i])));
      return [[a, ab, ca], [b, bc, ab], [c, ca, bc], [ab, bc, ca]];
    });
  }
  for (const face of faces) for (const p of face) {
    const dent = 1 + 0.17 * Math.sin(p[0] * 5.1 + 1) * Math.sin(p[1] * 4.3 + 2) + 0.12 * Math.sin(p[2] * 6.7 + p[0] * 3);
    data.push(...p.map((k) => k * dent), ...p);
  }
  return data;
}

/** Soft noise that repeats without a seam, for the clouds. */
function fluffPixels(size) {
  let seed = 9;
  const random = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const sum = new Float32Array(size * size);
  for (const [cells, weight] of [[5, 0.5], [11, 0.27], [23, 0.15], [47, 0.08]]) {
    const dots = Float32Array.from({ length: cells * cells }, random);
    for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
      const [u, v] = [(x / size) * cells, (y / size) * cells];
      const [i, j] = [Math.floor(u), Math.floor(v)];
      const [f, g] = [u - i, v - j].map((k) => k * k * (3 - 2 * k));
      const dot = (a, b) => dots[((j + b) % cells) * cells + ((i + a) % cells)];
      sum[y * size + x] += weight * ((dot(0, 0) * (1 - f) + dot(1, 0) * f) * (1 - g) + (dot(0, 1) * (1 - f) + dot(1, 1) * f) * g);
    }
  }
  let [low, high] = [1, 0];
  for (const v of sum) [low, high] = [Math.min(low, v), Math.max(high, v)];
  return Uint8Array.from(sum, (v) => (255 * (v - low)) / (high - low));
}

// ---- camera ----

/**
 * `at` is the spot looked at (metres east, north and above the sea), `bearing` the compass
 * direction the camera faces, `tilt` how far it looks down, `shift` moves the picture aside.
 */
function cameraFor({ at: [east, north, height], bearing, tilt, distance, shift = [0, 0], lens = 2.7 }, aspect) {
  const [sb, cb, st, ct] = [Math.sin(bearing * RAD), Math.cos(bearing * RAD), Math.sin(tilt * RAD), Math.cos(tilt * RAD)];
  const ahead = [sb * ct, -st, -cb * ct];
  const right = [cb, 0, sb];
  const up = [right[1] * ahead[2] - right[2] * ahead[1], right[2] * ahead[0] - right[0] * ahead[2], right[0] * ahead[1] - right[1] * ahead[0]];
  const target = [east, (height - HOME) * STRETCH, -north];
  const eye = target.map((k, i) => k - ahead[i] * distance);
  const row = (v, scale) => [...v.map((k) => k * scale), -scale * v.reduce((sum, k, i) => sum + k * eye[i], 0)];
  const [near, far] = [Math.max(2, distance * 0.05), distance + 14000];
  const [x, y, z] = [row(right, lens / aspect), row(up, lens), row(ahead, 1)];
  const matrix = new Float32Array(16);
  for (let i = 0; i < 4; i++) {
    matrix[i * 4] = x[i] + shift[0] * z[i];
    matrix[i * 4 + 1] = y[i] + shift[1] * z[i];
    matrix[i * 4 + 2] = ((far + near) / (far - near)) * z[i] - (i === 3 ? (2 * far * near) / (far - near) : 0);
    matrix[i * 4 + 3] = z[i];
  }
  const seen = (d) => {
    const depth = d.reduce((sum, k, i) => sum + k * ahead[i], 0);
    const [sx, sy] = [right, up].map((axis) => d.reduce((sum, k, i) => sum + k * axis[i], 0) / depth);
    return [(sx * lens) / aspect + shift[0], sy * lens + shift[1], depth];
  };
  return { matrix, eye, seen, horizon: seen([sb, 0, -cb])[1], sun: seen([0.828, 0.423, 0.369]) };
}

// ---- the model ----

async function link(gl, [vertex, fragment]) {
  const id = gl.createProgram();
  for (const [type, source] of [[gl.VERTEX_SHADER, vertex], [gl.FRAGMENT_SHADER, fragment]]) {
    const shader = gl.createShader(type);
    gl.shaderSource(shader, source);
    gl.compileShader(shader);
    gl.attachShader(id, shader);
  }
  gl.linkProgram(id);
  return id;
}

/** Lets the browser answer a tap or a scroll between two pieces of work. */
const breathe = () => new Promise((go) => setTimeout(go));

async function pixels(url) {
  // Heights are packed into colours, so the browser must not adjust them.
  const image = await createImageBitmap(await (await fetch(url)).blob(), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' });
  const canvas = Object.assign(document.createElement('canvas'), { width: image.width, height: image.height });
  const paper = canvas.getContext('2d', { willReadFrequently: true });
  paper.drawImage(image, 0, 0);
  return paper.getImageData(0, 0, image.width, image.height).data;
}

/** Builds the model in `canvas`. Resolves to draw(view), which paints it, and place(), which finds spots on screen. */
export async function openLand(canvas, { picture, heights, farPicture, farHeights }) {
  const gl = canvas.getContext('webgl2', { antialias: true, alpha: true, powerPreference: 'high-performance' });
  if (!gl) throw new Error('This browser has no WebGL2');
  const lite = matchMedia('(max-width: 860px)').matches;
  const open = async (url) => createImageBitmap(await (await fetch(url)).blob());
  const [packed, packedFar, photo, photoFar] = await Promise.all([pixels(heights), pixels(farHeights), open(picture), open(farPicture)]);

  const step = (2 * HALF) / CELLS;
  const raw = Float32Array.from({ length: SIDE * SIDE }, (_, i) => packed[i * 4] * 256 + packed[i * 4 + 1] + 200);
  const height = raw.map((h, i) => {
    const [x, y] = [i % SIDE, Math.floor(i / SIDE)];
    if (x === 0 || y === 0 || x === CELLS || y === CELLS) return h;
    const soft = h * 0.5 + (raw[i - 1] + raw[i + 1] + raw[i - SIDE] + raw[i + SIDE]) * 0.125; // whole metres, smoothed
    const [east, south] = [x * step - HALF, y * step - HALF];
    // The yard is cut into the slope, so the ground eases down to it.
    const ease = Math.min(1, Math.max(0, (Math.hypot(east + 8, south + 12) - 32) / 44));
    return soft + (Math.min(soft, HOME - 1.6) - soft) * (1 - ease * ease * (3 - 2 * ease));
  });
  const heightAt = (east, north) => {
    const u = Math.min(CELLS - 1e-3, Math.max(0, ((east + HALF) / (2 * HALF)) * CELLS));
    const v = Math.min(CELLS - 1e-3, Math.max(0, ((HALF - north) / (2 * HALF)) * CELLS));
    const [i, j] = [Math.floor(u), Math.floor(v)];
    const [f, g] = [u - i, v - j];
    const h = (a, b) => height[(j + b) * SIDE + i + a];
    return (h(0, 0) * (1 - f) + h(1, 0) * f) * (1 - g) + (h(0, 1) * (1 - f) + h(1, 1) * f) * g;
  };

  // Every program is compiled before any is checked, so the browser can work on them side by side.
  const names = ['sky', 'land', 'beyond', 'trees', 'houses', 'villa', 'track', 'cloud'];
  const linked = await Promise.all([SKY, LAND, BEYOND, TREES, HOUSES, VILLA, TRACK, CLOUD].map((source) => link(gl, source)));
  const background = gl.getExtension('KHR_parallel_shader_compile');
  while (background && !linked.every((id) => gl.getProgramParameter(id, background.COMPLETION_STATUS_KHR))) await new Promise((go) => setTimeout(go, 16));
  const programs = Object.fromEntries(
    linked.map((id, i) => {
      if (!gl.getProgramParameter(id, gl.LINK_STATUS)) throw new Error(`This device could not draw the ${names[i]}`);
      const uniforms = {};
      for (let k = 0; k < gl.getProgramParameter(id, gl.ACTIVE_UNIFORMS); k++) {
        const { name } = gl.getActiveUniform(id, k);
        uniforms[name] = gl.getUniformLocation(id, name);
      }
      return [names[i], { id, uniforms }];
    }),
  );

  /** Uploads numbers and describes them: parts is [name, how many][], every is 1 for data per copy. */
  const attach = (program, data, parts, every = 0) => {
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, data, gl.STATIC_DRAW);
    const stride = parts.reduce((sum, [, size]) => sum + size, 0);
    let offset = 0;
    for (const [name, size] of parts) {
      const at = gl.getAttribLocation(program.id, name);
      if (at >= 0) {
        gl.enableVertexAttribArray(at);
        gl.vertexAttribPointer(at, size, gl.FLOAT, false, stride * 4, offset * 4);
        gl.vertexAttribDivisor(at, every);
      }
      offset += size;
    }
    return data.length / stride;
  };
  const vessel = (fill) => {
    const id = gl.createVertexArray();
    gl.bindVertexArray(id);
    return Object.assign({ id }, fill());
  };
  /** Two triangles for every square of a grid with `side` points along each edge. */
  const triangles = (side, skip = 1) => {
    const n = (side - 1) / skip;
    const index = new Uint32Array(n * n * 6);
    let k = 0;
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
      const a = (y * side + x) * skip;
      const [b, c, d] = [a + skip, a + side * skip, a + side * skip + skip];
      for (const corner of [a, c, b, b, c, d]) index[k++] = corner;
    }
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, index, gl.STATIC_DRAW);
    return index.length;
  };

  await breathe();
  const surface = new Float32Array(SIDE * SIDE * 4);
  for (let i = 0; i < SIDE * SIDE; i++) surface.set([(i % SIDE) * step - HALF, height[i], Math.floor(i / SIDE) * step - HALF, 0], i * 4);
  const land = vessel(() => (attach(programs.land, surface, [['spot', 3], ['below', 1]]), { count: triangles(SIDE, lite ? 2 : 1) }));
  const farSide = Math.sqrt(packedFar.length / 4);
  const farStep = (2 * FAR) / farSide;
  const farHeight = (i) => packedFar[i * 4] * 256 + packedFar[i * 4 + 1];
  const ring = new Float32Array(farSide * farSide * 3);
  for (let i = 0; i < farSide * farSide; i++) ring.set([((i % farSide) + 0.5) * farStep - FAR, farHeight(i), (Math.floor(i / farSide) + 0.5) * farStep - FAR], i * 3);
  const beyond = vessel(() => (attach(programs.beyond, ring, [['spot', 3]]), { count: triangles(farSide) }));
  const skirt = vessel(() => (attach(programs.cloud, ring, [['spot', 3]]), { count: triangles(farSide, 2) }));

  // Over the model itself the cloud needs a finer grid, so its shore follows the slopes.
  const [bays, reach] = [72, HALF + 420];
  const veil = new Float32Array((bays + 1) ** 2 * 3);
  for (let i = 0; i < veil.length / 3; i++) {
    const [east, south] = [i % (bays + 1), Math.floor(i / (bays + 1))].map((k) => (k / bays) * 2 * reach - reach);
    veil.set([east, heightAt(east, -south), south], i * 3);
  }
  const sheet = vessel(() => (attach(programs.cloud, veil, [['spot', 3]]), { count: triangles(bays + 1) }));

  const rim = [];
  for (const [from, by] of [[CELLS * SIDE, 1], [SIDE * SIDE - 1, -SIDE], [CELLS, -1], [0, SIDE]]) {
    for (let k = 0; k < CELLS; k++) {
      const [a, b] = [from + k * by, from + (k + 1) * by].map((i) => [...surface.subarray(i * 4, i * 4 + 3)]);
      const [c, d] = [a, b].map(([x, , z]) => [x, FLOOR, z]);
      for (const [p, top] of [[c, a], [d, b], [b, b], [c, a], [b, b], [a, a]]) rim.push(...p, top[1] - p[1]);
    }
  }
  const walls = vessel(() => ({ count: attach(programs.land, new Float32Array(rim), [['spot', 3], ['below', 1]]) }));

  await breathe();
  // Trees stand where the satellite sees forest, nearest first so a phone can stop early.
  const spacing = lite ? 24 : 17;
  const wood = [];
  for (let z = -HALF + 12; z < HALF - 12; z += spacing) for (let x = -HALF + 12; x < HALF - 12; x += spacing) {
    const chance = (k) => Math.abs(Math.sin(x * 12.9898 + z * 78.233 + k * 37.719) * 43758.5453) % 1;
    const [east, south] = [x + (chance(1) - 0.5) * spacing, z + (chance(2) - 0.5) * spacing];
    const cell = Math.round((south + HALF) / step) * SIDE + Math.round((east + HALF) / step);
    const far = Math.hypot(east, south);
    if (packed[cell * 4 + 2] / 255 < 0.22 + chance(3) * 0.5 || far < 34 || (lite && far > 1500)) continue;
    wood.push([east, heightAt(east, -south), south, (lite ? 15 : 11) + chance(4) * 8, far]);
  }
  // The big trees below the balconies and beside the hill-side bedrooms, seen in the photos of the house.
  for (const [x, z, size] of [[-22, 6, 8], [-17, 9, 9], [-12, 8, 8], [-14, 13, 9], [-9, 12, 8], [-20, 14, 9], [-5, 10, 6], [-3, 14, 7], [3, 12, 5], [8, 11, 5], [13, 9, 7], [17, 5, 10], [16, 12, 7], [21, 10, 9], [23, 1, 11], [27, 7, 11], [22, 17, 9], [-26, 11, 9], [9, 17, 6]]) {
    const [a, b] = [Math.sin(118 * RAD), -Math.cos(118 * RAD)];
    const [east, south] = [x * a - z * b, x * b + z * a];
    wood.push([east, heightAt(east, -south) - 1.5, south, size, 0]);
  }
  wood.sort((a, b) => a[4] - b[4]);
  const near = wood.findIndex((t) => t[4] > 520);
  const [grove, forest] = [wood.slice(0, near), wood.slice(near)].map((trees, i) =>
    vessel(() => ({
      corners: attach(programs.trees, new Float32Array(crownShape(!i)), [['corner', 3], ['face', 3]]),
      count: attach(programs.trees, new Float32Array(trees.flatMap((t) => t.slice(0, 4))), [['tree', 4]], 1),
    })),
  );

  await breathe();
  const homes = [];
  for (let i = 0; i < houses.length; i += 5) {
    const [east, north, long, wide, angle] = houses.slice(i, i + 5);
    homes.push(east, heightAt(east, north), -north, long * 1.2, wide * 1.2, angle * RAD);
  }
  const village = vessel(() => ({
    corners: attach(programs.houses, new Float32Array(houseShape()), [['corner', 3], ['face', 3], ['', 4]]),
    count: attach(programs.houses, new Float32Array(homes), [['place', 3], ['size', 3]], 1),
  }));
  const villa = vessel(() => ({ count: attach(programs.villa, villaShape(), [['corner', 3], ['face', 3], ['paint', 3], ['glow', 1]]) }));

  // the track as a ribbon that hugs the ground
  const path = [];
  for (let i = 0; i < track.length - 1; i++) for (let k = 0; k < 8; k++) {
    const [p0, p1, p2, p3] = [track[Math.max(0, i - 1)], track[i], track[i + 1], track[Math.min(track.length - 1, i + 2)]];
    const t = k / 8;
    path.push([0, 1].map((a) => 0.5 * (2 * p1[a] + (p2[a] - p0[a]) * t + (2 * p0[a] - 5 * p1[a] + 4 * p2[a] - p3[a]) * t * t + (3 * p1[a] - p0[a] - 3 * p2[a] + p3[a]) * t ** 3)));
  }
  path.push(track.at(-1));
  let along = 0;
  const ribbon = path.flatMap(([east, north], i) => {
    const [a, b] = [path[Math.max(0, i - 1)], path[Math.min(path.length - 1, i + 1)]];
    const [dx, dy] = [b[0] - a[0], b[1] - a[1]];
    const l = Math.hypot(dx, dy);
    if (i) along += Math.hypot(east - path[i - 1][0], north - path[i - 1][1]);
    const y = heightAt(east, north);
    return [1, -1].flatMap((side) => [east, y, -north, (dy / l) * side, (dx / l) * side, along]);
  });
  const trail = vessel(() => ({ count: attach(programs.track, new Float32Array(ribbon), [['spot', 3], ['side', 3]]) }));
  const air = vessel(() => ({}));
  gl.bindVertexArray(null);
  await breathe();

  const skin = (unit, upload, wrap) => {
    gl.activeTexture(gl.TEXTURE0 + unit);
    gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
    upload();
    gl.generateMipmap(gl.TEXTURE_2D);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, wrap);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, wrap);
    const sharp = gl.getExtension('EXT_texture_filter_anisotropic');
    if (sharp) gl.texParameterf(gl.TEXTURE_2D, sharp.TEXTURE_MAX_ANISOTROPY_EXT, Math.min(8, gl.getParameter(sharp.MAX_TEXTURE_MAX_ANISOTROPY_EXT)));
  };
  skin(0, () => gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, photo), gl.CLAMP_TO_EDGE);
  skin(2, () => gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, photoFar), gl.CLAMP_TO_EDGE);
  gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
  skin(1, () => gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8, 256, 256, 0, gl.RED, gl.UNSIGNED_BYTE, fluffPixels(256)), gl.REPEAT);

  await breathe();
  gl.enable(gl.DEPTH_TEST);
  gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
  let seen = null;
  let ratio = Math.min(devicePixelRatio, lite ? 2 : 1.75);
  let strain = 0;
  let tired = false;
  let settling = 2; // the first pictures are always slow, while everything reaches the graphics chip

  // How long until the browser is ready for another frame tells how hard this one was.
  // A struggling device first gets fewer pixels, then is asked to stop moving.
  function weigh(start) {
    requestAnimationFrame(() => {
      if (settling-- > 0) return;
      const cost = performance.now() - start;
      strain = Math.max(0, strain + (cost > 220 ? 12 : cost > 110 ? 4 : cost > 36 ? 1 : -2));
      if (strain < 12) return;
      strain = 0;
      if (ratio > 0.75) ratio = Math.max(0.75, ratio * 0.65);
      else tired = true;
    });
  }

  function draw(view) {
    weigh(performance.now());
    const [w, h] = [canvas.clientWidth, canvas.clientHeight].map((k) => Math.max(1, Math.round(k * ratio)));
    if (canvas.width !== w || canvas.height !== h) Object.assign(canvas, { width: w, height: h });
    const { cloud = 0, dusk = 0, haze = 0, drift = 0, lines = 0, drawn = 1, ink = [1, 0.32, 0.15] } = view;
    seen = cameraFor(view, w / h);
    gl.viewport(0, 0, w, h);
    gl.clearColor(0, 0, 0, 0);
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    const use = (name, thing) => {
      const { id, uniforms } = programs[name];
      gl.useProgram(id);
      gl.bindVertexArray(thing.id);
      gl.uniformMatrix4fv(uniforms.camera, false, seen.matrix);
      gl.uniform1f(uniforms.cloud ?? null, cloud);
      gl.uniform1f(uniforms.dusk ?? null, dusk);
      gl.uniform1f(uniforms.haze ?? null, haze);
      gl.uniform1i(uniforms.picture ?? null, 0);
      return uniforms;
    };

    let u;
    if (haze > 0.03) {
      gl.enable(gl.BLEND);
      gl.depthMask(false);
      u = use('sky', air);
      gl.uniform1f(u.horizon, seen.horizon);
      gl.uniform1f(u.wide, w / h);
      gl.uniform3fv(u.sun, seen.sun);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
      gl.depthMask(true);
      u = use('beyond', beyond);
      gl.uniform1i(u.picture, 2);
      gl.drawElements(gl.TRIANGLES, beyond.count, gl.UNSIGNED_INT, 0);
      gl.disable(gl.BLEND);
    }
    u = use('land', land);
    gl.uniform1f(u.lines, lines);
    gl.uniform1i(u.wall, 0);
    gl.drawElements(gl.TRIANGLES, land.count, gl.UNSIGNED_INT, 0);
    u = use('land', walls);
    gl.uniform1i(u.wall, 1);
    gl.drawArrays(gl.TRIANGLES, 0, walls.count);
    for (const trees of [grove, forest]) {
      use('trees', trees);
      gl.drawArraysInstanced(gl.TRIANGLES, 0, trees.corners, trees.count);
    }
    use('houses', village);
    gl.drawArraysInstanced(gl.TRIANGLES, 0, village.corners, village.count);
    u = use('villa', villa);
    gl.uniform1f(u.scale, Math.min(3.4, Math.max(1, view.distance / 1500))); // stays findable from far away
    gl.drawArrays(gl.TRIANGLES, 0, villa.count);
    if (drawn > 0) {
      u = use('track', trail);
      gl.uniform1f(u.wide, Math.min(9, Math.max(1.1, view.distance / 700)));
      gl.uniform1f(u.drawn, drawn * along);
      gl.uniform3fv(u.ink, ink);
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, trail.count);
    }
    if (cloud > 330) {
      gl.enable(gl.BLEND);
      gl.depthMask(false);
      const layers = lite ? 7 : 11;
      for (const part of haze > 0.03 ? [skirt, sheet] : [sheet]) {
        u = use('cloud', part);
        gl.uniform1i(u.fluff, 1);
        gl.uniform1i(u.outer, part === skirt);
        gl.uniform1f(u.drift, drift);
        gl.uniform1f(u.soft, part === skirt ? 90 : 40);
        for (let i = 0; i < layers; i++) {
          gl.uniform1f(u.layer, i / (layers - 1));
          gl.drawElements(gl.TRIANGLES, part.count, gl.UNSIGNED_INT, 0);
        }
      }
      gl.depthMask(true);
      gl.disable(gl.BLEND);
    }
  }

  /** Where a spot lands on the canvas, in fractions of its size, and whether a hill stands in the way. */
  function place([east, north], lift = 0) {
    const y = (heightAt(east, north) + lift - HOME) * STRETCH;
    const m = seen.matrix;
    const [x, up, , w] = [0, 1, 2, 3].map((k) => m[k] * east + m[k + 4] * y - m[k + 8] * north + m[k + 12]);
    let hidden = w <= 0;
    const [ex, ey, ez] = seen.eye;
    for (let i = 1; i < 60 && !hidden; i++) {
      const t = 1 - (i / 60) ** 2;
      const [px, py, pz] = [ex + (east - ex) * t, ey + (y - ey) * t, ez + (-north - ez) * t];
      if (Math.abs(px) > HALF || Math.abs(pz) > HALF) break;
      hidden = (heightAt(px, -pz) - HOME) * STRETCH > py + 6;
    }
    return { x: (x / w + 1) / 2, y: (1 - up / w) / 2, hidden };
  }

  /** Where a compass direction meets the horizon. */
  function toward(bearing) {
    const [x, y, depth] = seen.seen([Math.sin(bearing * RAD), -0.03, -Math.cos(bearing * RAD)]);
    return { x: (x + 1) / 2, y: (1 - y) / 2, hidden: depth <= 0 };
  }

  /** How high the camera is, in metres above the sea. */
  const altitude = () => seen.eye[1] / STRETCH + HOME;

  return { draw, place, toward, heightAt, altitude, get tired() { return tired; } };
}

/** Everything a view needs to blend smoothly into another one, `k` of the way from a to b. */
export function between(a, b, k) {
  const mix = (p, q) => p + (q - p) * k;
  const turn = ((((b.bearing - a.bearing) % 360) + 540) % 360) - 180;
  return {
    ...a,
    ...b,
    at: a.at.map((v, i) => mix(v, b.at[i])),
    bearing: a.bearing + turn * k,
    tilt: mix(a.tilt, b.tilt),
    distance: a.distance * (b.distance / a.distance) ** k,
    lens: mix(a.lens ?? 2.7, b.lens ?? 2.7),
    shift: a.shift.map((v, i) => mix(v, b.shift[i])),
    haze: mix(a.haze, b.haze),
    cloud: mix(a.cloud, b.cloud),
    dusk: mix(a.dusk ?? 0, b.dusk ?? 0),
    drawn: mix(a.drawn ?? 1, b.drawn ?? 1),
  };
}
