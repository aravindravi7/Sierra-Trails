// Everything on the painted road, drawn as SVG in the enamel colours of a Kerala lorry.
// Each function returns the inside of an <svg>, with its size in `box`.

export const INK = '#1b1036';
export const PAINT = {
  cream: '#fff3d6', canary: '#ffcb1f', orange: '#ff8a1e', vermilion: '#e8391d', magenta: '#d81b67',
  peacock: '#00758f', sea: '#12a5a0', leaf: '#2c9a3f', fern: '#0f6b45', bottle: '#0a4a3a', violet: '#4b2a86', earth: '#c46a34', soil: '#7c2430',
};

/** Repeatable random numbers, so the same tree grows the same way every time. */
export function dice(seed) {
  let n = seed * 7919 + 13;
  return () => ((n = (n * 16807) % 2147483647) & 0xfffff) / 0xfffff;
}
const f = (n) => Math.round(n * 10) / 10;
const line = `stroke="${INK}" stroke-width="3.5" stroke-linejoin="round" stroke-linecap="round"`;

/** A leafy edge: a circle made of small bulges, the way sign painters draw treetops. */
function puff(x, y, r, bumps, roll, squash = 1) {
  const at = (a, k) => `${f(x + Math.cos(a) * r * k)} ${f(y + Math.sin(a) * r * k * squash)}`;
  const start = roll() * 6.28;
  let d = `M${at(start, 1)}`;
  for (let i = 1; i <= bumps; i++) {
    const a = start + (i / bumps) * Math.PI * 2;
    d += `Q${at(a - Math.PI / bumps, 1.26 + roll() * 0.12)} ${at(a, 1)}`;
  }
  return `${d}Z`;
}

// ---- the Pajero ----

export const jeepBox = { w: 480, h: 250, wheels: [{ x: 116, y: 200 }, { x: 368, y: 200 }], r: 47 };

export function wheel() {
  const petals = Array.from({ length: 8 }, (_, i) => `<ellipse cx="0" cy="-17" rx="5.4" ry="9.5" transform="rotate(${i * 45})" fill="${i % 2 ? PAINT.magenta : PAINT.canary}"/>`).join('');
  const treads = Array.from({ length: 22 }, (_, i) => `<path d="M-3-47v5h6v-5z" transform="rotate(${(i * 360) / 22})" fill="#43376a"/>`).join('');
  return `<g><circle r="47" fill="${INK}"/>${treads}<circle r="32" fill="#e9e2f2" stroke="${INK}" stroke-width="3"/>${petals}<circle r="8" fill="${PAINT.vermilion}" stroke="${INK}" stroke-width="2.5"/><circle r="38.5" fill="none" stroke="#5b4d86" stroke-width="2"/></g>`;
}

const head = (x, y, skin, hair, shirt, turn = 0) => `<g transform="translate(${x} ${y}) rotate(${turn})"><path d="M-15 40q0-19 15-19t15 19z" fill="${shirt}"/><circle r="12" cy="6" fill="${skin}"/><path d="M-12.6 5q-1-15 12.6-15t12.6 15q-5-7-12-7t-13.200 7z" fill="${hair}"/></g>`;

/** The body only. The wheels turn on their own and are drawn on top. */
export function jeep() {
  const flowers = [150, 196, 242, 288, 334].map((x, i) => `<g transform="translate(${x} 185)">${[0, 72, 144, 216, 288].map((a) => `<circle cx="0" cy="-5.4" r="3.8" transform="rotate(${a})" fill="${i % 2 ? PAINT.canary : PAINT.cream}"/>`).join('')}<circle r="3" fill="${PAINT.vermilion}"/></g><path d="M${x + 14} 187q9-9 18 0" fill="none" stroke="${PAINT.cream}" stroke-width="2.6" stroke-linecap="round"/>`).join('');
  return `
  <g ${line}>
    <path d="M10 104h20v66H10q-7-3-7-33t7-33z" fill="${PAINT.vermilion}"/>
    <path d="M58 44h226q17 0 27 12l44 55 82 8q24 4 28 24l4 42q0 14-14 14H40q-13 0-14-14l-6-60q-1-15 5-24l9-43q4-14 24-14z" fill="#fdfaf2"/>
  </g>
  <path d="M22 150h442l4 36q0 13-14 13H40q-13 0-14-14z" fill="${PAINT.peacock}"/>
  <path d="M21.500 143h441.500l1.200 11H22.500z" fill="${PAINT.canary}"/>
  <path d="M22.500 154h442l.5 5H23z" fill="${PAINT.vermilion}"/>
  <path d="M60 50h222q14 0 23 11l3 4H46l2-7q3-8 12-8z" fill="#fff" opacity=".9"/>
  <path d="M362 118l72 7q17 3 21 14H352z" fill="#d9d3ea" opacity=".75"/>
  ${flowers}
  <g ${line}>
    <path d="M51 66h74v46H39z" fill="#26476e"/>
    <path d="M136 66h78v46h-78z" fill="#26476e"/>
    <path d="M225 66h67l41 46h-108z" fill="#26476e"/>
  </g>
  <g clip-path="url(#glass)">
    ${head(83, 78, '#a8683c', '#241436', PAINT.magenta)}${head(108, 82, '#c98a57', '#3a1c12', PAINT.canary, 5)}
    ${head(160, 76, '#8d5432', '#160c22', PAINT.sea)}${head(192, 80, '#c68350', '#2c1420', PAINT.orange, -4)}
    ${head(262, 77, '#9a5c36', '#1c1028', PAINT.cream, 3)}
  </g>
  <path d="M56 70h20L60 108H45zM142 70h16l-16 34zM231 70h22l-22 34z" fill="#fff" opacity=".22"/>
  <g fill="none" stroke="${INK}" stroke-width="2.600" stroke-linecap="round">
    <path d="M130.500 62v128M219.500 62v128M339 114v40M146 126h14M234 126h14"/>
    <path d="M44 204v-6q0-22 18-36M344 199"/>
  </g>
  <g ${line}>
    <path d="M326 92q14-5 15 9l-2 11h-14z" fill="${PAINT.peacock}"/>
    <path d="M437 128h20q7 5 8 17h-28z" fill="${PAINT.canary}"/>
    <path d="M428 176h44q6 2 6 12t-6 12h-44z" fill="#efeaf7"/>
    <path d="M18 178h26v22H18q-7-2-7-11t7-11z" fill="#efeaf7"/>
    <path d="M166 200h152v11H166z" fill="#c8c0dc"/>
    <path d="M68 200a49 49 0 0 1 96 0" fill="${INK}"/>
    <path d="M320 200a49 49 0 0 1 96 0" fill="${INK}"/>
  </g>
  <g ${line}>
    <path d="M74 32h206" fill="none"/>
    <path d="M84 32v12M150 32v12M216 32v12M274 32v12" fill="none"/>
    <path d="M86 6h54v25H86z" fill="${PAINT.vermilion}"/>
    <path d="M144 12h40v19h-40z" fill="${PAINT.canary}"/>
    <path d="M188 3h44v28h-44z" fill="${PAINT.leaf}"/>
    <rect x="236" y="14" width="38" height="17" rx="8.500" fill="${PAINT.magenta}"/>
  </g>
  <path d="M92 6v25M134 6v25M196 3v28M224 3v28M164 12v19M247 14v17M262 14v17" stroke="${PAINT.cream}" stroke-width="3" opacity=".9"/>
  <text x="-137" y="22" transform="rotate(-90)" text-anchor="middle" font-family="Shrikhand" font-size="16" fill="${PAINT.canary}">OK</text>
  <text x="176" y="140" font-family="Shrikhand" font-size="17" fill="${PAINT.vermilion}">Sierra Trails</text>`;
}
export const glassClip = '<clipPath id="glass"><path d="M53 68h70v42H42zM138 68h74v42h-74zM227 68h64l37 42h-101z"/></clipPath>';

// ---- the villa, traced from the photograph taken at dusk ----

export const villaBox = { x: 640, y: 120, w: 1010, h: 740 };

const pane = (points, bars = 3, glow = '#ffcf5c') => {
  const [a, b, c, d] = points;
  const mix = (p, q, k) => [p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k];
  const rails = Array.from({ length: bars }, (_, i) => {
    const k = (i + 1) / (bars + 1);
    return `M${mix(a, b, k).map(f).join(' ')}L${mix(d, c, k).map(f).join(' ')}`;
  }).join('');
  const shape = `M${points.map((p) => p.map(f).join(' ')).join('L')}Z`;
  const low = [mix(d, a, 0.42), mix(c, b, 0.42), c, d];
  return `<path d="${shape}" fill="${glow}"/><path d="M${low.map((p) => p.map(f).join(' ')).join('L')}Z" fill="#ff9a2e" opacity=".55"/><path d="${rails}" stroke="#5c1f2e" stroke-width="5"/><path d="${shape}" fill="none" stroke="#5c1f2e" stroke-width="6" stroke-linejoin="round"/>`;
};
const flat = (d, fill, more = '') => `<path d="M${d}Z" fill="${fill}" ${more}/>`;

export function villaDrawing() {
  const blue = '#3b52b4';
  const light = '#5b77dc';
  const dark = '#2a3585';
  const wall = '#e9dcf6';
  const shade = '#b7a6dd';
  const stone = '#5d5a9c';
  const seams = (from, to, count, a, b) => Array.from({ length: count }, (_, i) => {
    const k = (i + 0.5) / count;
    return `M${f(from[0] + (to[0] - from[0]) * k)} ${f(from[1] + (to[1] - from[1]) * k)}l${a} ${b}`;
  }).join('');
  const posts = (from, to, count, up) => Array.from({ length: count }, (_, i) => {
    const k = i / (count - 1);
    return `M${f(from[0] + (to[0] - from[0]) * k)} ${f(from[1] + (to[1] - from[1]) * k)}v${-up}`;
  }).join('');
  const roll = dice(9);
  const shrubs = [[800, 830, 56], [880, 800, 64], [964, 842, 56], [1280, 852, 48], [1620, 772, 66], [1704, 806, 60]].map(([x, y, r]) => `<path d="${puff(x, y, r, 10, roll, 0.8)}"/>`).join('');
  return `
  <path d="M700 1100Q720 850 880 792L1240 812 1560 742Q1760 730 1980 1100Z" fill="#17544a" stroke="${INK}" stroke-width="5"/>
  <path d="M740 1100Q770 900 920 860L1250 876 1580 816Q1720 830 1900 1100Z" fill="#124239"/>
  <g stroke="${INK}" stroke-width="5" stroke-linejoin="round">
    ${flat('1003 672L1535 584 1640 640 1640 742 1535 760 1003 858', stone)}
    ${flat('764 500L816 479 1016 508 1260 505 1540 470 1540 592 1016 676 764 572', wall)}
  </g>
  ${flat('885 690L978 676 978 784 900 748', '#2b1c55')}
  ${flat('980 660L1004 674 1004 830 980 806', wall)}
  <g fill="#7c79bd">${[[1540, 612, 40, 14], [1590, 632, 34, 12], [1552, 648, 30, 14], [1596, 668, 34, 14], [1546, 690, 34, 14], [1590, 706, 36, 14], [1222, 700, 30, 12], [1232, 730, 34, 12], [1220, 760, 40, 12], [1008, 700, 9, 20], [1008, 740, 9, 20], [1008, 780, 9, 20]].map(([x, y, w, h]) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="5"/>`).join('')}</g>
  ${flat('1535 584L1640 640 1640 652 1535 598', wall)}

  ${pane([[879, 505], [982, 513], [982, 642], [879, 610]], 3)}
  ${pane([[1020, 512], [1200, 520], [1200, 618], [1020, 660]], 4)}
  ${pane([[1268, 511], [1370, 499], [1370, 584], [1268, 602]], 3)}
  ${pane([[1430, 493], [1514, 481], [1514, 557], [1430, 572]], 3)}
  ${pane([[776, 498], [812, 492], [812, 572], [776, 556]], 1, '#f7a94a')}
  ${pane([[1020, 717], [1211, 680], [1211, 799], [1020, 847]], 4)}
  ${pane([[1290, 672], [1384, 656], [1384, 764], [1290, 780]], 3)}
  ${pane([[1398, 660], [1514, 612], [1514, 716], [1398, 747]], 4)}
  ${flat('1032 849L1224 801 1232 808 1036 860', wall)}
  ${flat('1392 748L1516 716 1522 722 1396 758', wall)}
  <g stroke="${INK}" stroke-width="4" stroke-linejoin="round">
    ${flat('1256 503L1265 502 1265 632 1256 636', '#fff')}
    ${flat('1420 489L1428 488 1428 598 1420 600', '#fff')}
    ${flat('1518 476L1528 475 1528 560 1518 562', '#fff')}
    ${flat('985 506L1015 506 1015 668 985 658', '#fff')}
    ${flat('810 476L858 452 1024 471 978 510', dark)}
    ${flat('812 646L866 618 984 660 928 700', dark)}
    ${flat('866 606L986 648 1028 674 1572 562 1574 575 1030 690 984 664 866 620', '#fff')}
  </g>

  <g stroke="${INK}" stroke-width="5" stroke-linejoin="round">
    ${flat('804 145L1026 470 858 446 800 450 727 437 716 353', '#5c1f2e')}
  </g>
  ${flat('838 214L1006 456 870 440 822 440 822 300', '#ffcf5c')}
  ${flat('838 330L922 338 1006 456 870 440 822 440 822 330', '#ff9a2e', 'opacity=".5"')}
  ${flat('796 200L816 200 816 440 758 430 752 372', '#c8622c')}
  <path d="M846 226v216M872 262v180M900 302v144M930 346v106M960 388v70M984 424v34M822 300h64M822 342h104M822 386h134" stroke="#5c1f2e" stroke-width="5" fill="none"/>
  <g stroke="${INK}" stroke-width="4" stroke-linejoin="round">${flat('746 277L834 277 873 357 806 357', '#8f8ad0')}</g>
  <path d="M768 279l56 76M790 279l50 76M812 279l44 76" stroke="${INK}" stroke-width="2.500" opacity=".5"/>

  <g stroke="${INK}" stroke-width="5" stroke-linejoin="round">
    ${flat('804 145L1200 177 1300 192 1506 182 1524 336 1607 461 1078 531', blue)}
  </g>
  <path d="${seams([830, 160], [1190, 184], 14, 0, 0).replace(/l0 0/g, 'l220 330')}" stroke="${dark}" stroke-width="3" opacity=".0"/>
  <path d="M842 200l224 316M880 204l214 304M920 208l202 292M960 212l186 280M1000 216l70 106M1040 220l8 14M1180 446l24 40M1240 442l26 40M1330 436l22 34M1390 432l22 34M1450 428l24 34M1530 372l46 84M1500 424l24 34" stroke="${dark}" stroke-width="4" stroke-linecap="round" fill="none"/>
  <path d="M812 152L1198 183l-2-7L804 145z" fill="${light}"/>
  <path d="M1078 531L1607 461l-6-10L1072 520z" fill="${light}"/>

  <g stroke="${INK}" stroke-width="5" stroke-linejoin="round">
    ${flat('1283 161L1104 342 1133 342 1133 453 1315 437 1315 336 1338 335', '#5c1f2e')}
    ${flat('1506 182L1360 337 1378 337 1378 431 1515 420 1515 336 1541 335', '#5c1f2e')}
  </g>
  ${flat('1270 206L1146 326 1146 440 1304 426 1304 318', '#ffcf5c')}
  ${flat('1146 372L1304 360 1304 426 1146 440', '#ff9a2e', 'opacity=".5"')}
  ${flat('1494 224L1392 330 1392 420 1504 411 1504 318', '#ffcf5c')}
  ${flat('1392 366L1504 356 1504 411 1392 420', '#ff9a2e', 'opacity=".5"')}
  <path d="M1146 330l158-10M1186 290v148M1226 250v184M1266 212v218M1392 332l112-12M1428 294v124M1464 258v156" stroke="#5c1f2e" stroke-width="5" fill="none"/>
  <g stroke="${INK}" stroke-width="5" stroke-linejoin="round">
    ${flat('1071 184L1283 161 1104 342 1034 338', light)}
    ${flat('1298 196L1506 182 1360 337 1338 334', light)}
  </g>
  <path d="M1104 186l-44 146M1144 181l-58 152M1184 177l-72 148M1224 172l-84 124M1326 198l12 118M1366 194l-10 124M1406 190l-26 106M1446 187l-38 78" stroke="${blue}" stroke-width="4" stroke-linecap="round" fill="none"/>
  <g stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round">
    <path d="M1133 400L1315 386M1378 383L1515 373"/>
    <path d="${posts([1140, 446], [1308, 432], 5, 44)}${posts([1384, 426], [1508, 416], 4, 42)}" stroke-width="4"/>
  </g>
  <g stroke="${INK}" fill="none" stroke-linecap="round">
    <path d="M986 602L1016 614 1570 516" stroke-width="5"/>
    <path d="M1016 636L1570 536" stroke-width="2.500"/>
    <path d="${posts([1016, 676], [1562, 566], 12, 58)}" stroke-width="4"/>
  </g>
  <g fill="#1d6a4a" stroke="${INK}" stroke-width="5">${shrubs}</g>`;
}

/** The pool on its timber deck, glowing from below. */
export function pool() {
  const planks = Array.from({ length: 21 }, (_, i) => `M${14 + i * 30} 100v88`).join('');
  const falls = Array.from({ length: 28 }, (_, i) => `M${34 + i * 20} ${80 + (i % 3) * 3}v${10 + (i % 4) * 3}`).join('');
  const swimmer = (x, y, skin, hair, arm) => `<g transform="translate(${x} ${y})" ${line}><path d="M-22 4q8-15 22-13 14-2 22 13z" fill="${skin}"/><path d="${arm}" fill="none" stroke="${INK}" stroke-width="12"/><path d="${arm}" fill="none" stroke="${skin}" stroke-width="6.500"/><circle cy="-19" r="11" fill="${skin}"/><path d="M-12-18q-1-15 12-15t12 15q-5-7-12-7t-12 7z" fill="${hair}"/></g>`;
  return `<g ${line}><path d="M4 92h612v96H4z" fill="#8a4a3a"/></g><path d="${planks}" stroke="#5c2a2c" stroke-width="4"/><path d="M4 92h612v10H4z" fill="#c67a4e"/>
  <g ${line}><path d="M78 44h470l58 34H16z" fill="#25d0cf"/><path d="M16 78h590v20H16z" fill="#12a5a0"/></g>
  <g fill="#b9fff2" opacity=".75"><ellipse cx="150" cy="62" rx="62" ry="10"/><ellipse cx="318" cy="62" rx="68" ry="10"/><ellipse cx="482" cy="62" rx="60" ry="10"/></g>
  <path d="M96 56h34M200 70h44M356 56h40M430 71h40M520 58h28" stroke="#fff" stroke-width="3.500" stroke-linecap="round"/><path d="${falls}" stroke="#b9fff2" stroke-width="4" stroke-linecap="round"/>
  ${swimmer(176, 60, '#a8683c', '#160c22', 'M-16 0q-16-10-14-28M16 0q16-10 14-28')}
  ${swimmer(438, 60, '#c98a57', '#3a1c12', 'M-16 2q-14 6-26 0M16 0q18-6 20-26')}
  <g transform="translate(306 60)" ${line}><ellipse rx="44" ry="14" fill="${PAINT.vermilion}"/><path d="M-30-10q8 6 6 20M0-14v28M30-10q-8 6-6 20" stroke="${PAINT.cream}" stroke-width="9"/><ellipse rx="19" ry="5" fill="#12a5a0"/></g>
  ${swimmer(306, 54, '#8d5432', '#2c1420', 'M-16 2q-12 8-24 4M16 2q12 8 24 4')}
  <g ${line} fill="none"><path d="M548 82V34q0-14 12-14t12 14v50M568 84V38q0-14 12-14t12 14v46"/></g>`;
}
export const poolBox = { w: 620, h: 192 };

// ---- what grows by the road ----

/** Silver oak, the tall shade tree of the cardamom hills. */
export function oak(seed) {
  const roll = dice(seed);
  let far = '';
  let near = '';
  for (let i = 0; i < 9; i++) {
    const y = 66 + i * 30;
    const w = 17 + i * 6.200;
    const x = 80 + (roll() - 0.5) * 16;
    far += `<path d="${puff(x, y, w, 8, roll, 0.62)}"/>`;
    near += `<path d="${puff(x - w * 0.28, y - 6, w * 0.56, 7, roll, 0.5)}"/>`;
  }
  return `<path d="M76 60h8l5 340H71z" fill="#8a4a3a" ${line}/><g fill="${PAINT.fern}" ${line}>${far}</g><g fill="${PAINT.leaf}">${near}</g><path d="M74 100l-22-14M86 150l26-15M74 210l-32-17M88 262l38-20" stroke="#8a4a3a" stroke-width="5" stroke-linecap="round" fill="none"/>`;
}
export const oakBox = { w: 160, h: 400 };

/** Jackfruit, with its fruit hanging from the trunk. */
export function jack(seed) {
  const roll = dice(seed);
  const crown = [[110, 96, 66], [62, 128, 52], [160, 126, 54], [112, 142, 58]].map(([x, y, r]) => `<path d="${puff(x, y, r, 11, roll, 0.86)}"/>`).join('');
  const lights = [[92, 74, 34], [48, 112, 24], [146, 106, 26], [116, 122, 20]].map(([x, y, r]) => `<path d="${puff(x, y, r, 8, roll, 0.7)}"/>`).join('');
  const leaves = Array.from({ length: 34 }, () => `<ellipse cx="${f(30 + roll() * 160)}" cy="${f(56 + roll() * 112)}" rx="7" ry="3.400" transform="rotate(${f(roll() * 60 - 30)} 110 110)"/>`).join('');
  return `<path d="M98 150q6 60-6 130h38q-12-62-4-130z" fill="#7a3f35" ${line}/><path d="M106 180q3 50-3 98" stroke="#a7654c" stroke-width="6" fill="none" stroke-linecap="round"/><g fill="${PAINT.bottle}" ${line}>${crown}</g><g fill="${PAINT.leaf}">${lights}</g><g fill="#7ccb4a" opacity=".85">${leaves}</g>
  <g fill="#c9b62c" ${line}><ellipse cx="84" cy="196" rx="14" ry="21"/><ellipse cx="136" cy="206" rx="13" ry="19"/></g><g fill="#8f8a1c"><circle cx="80" cy="190" r="2"/><circle cx="88" cy="198" r="2"/><circle cx="81" cy="204" r="2"/><circle cx="133" cy="201" r="2"/><circle cx="140" cy="209" r="2"/></g>`;
}
export const jackBox = { w: 220, h: 280 };

const leaf = (x, y, angle, long, wide, fill, rib) => `<g transform="translate(${f(x)} ${f(y)}) rotate(${f(angle)})"><path d="M0 0Q${f(long * 0.4)} ${-wide} ${f(long)} 0Q${f(long * 0.4)} ${wide} 0 0z" fill="${fill}" ${line}/><path d="M4 0H${f(long - 8)}" stroke="${rib}" stroke-width="3" stroke-linecap="round"/></g>`;

export function banana(seed) {
  const roll = dice(seed);
  const angles = [-168, -142, -112, -84, -58, -32, -8];
  return `<path d="M88 250q-2-70 4-122h18q4 54 2 122z" fill="#8fbf4a" ${line}/><path d="M98 246q-2-60 2-110" stroke="#5a8f2c" stroke-width="5" fill="none"/>${angles.map((a, i) => leaf(100, 130, a + (roll() - 0.5) * 12, 78 + roll() * 22, 20, i % 2 ? PAINT.leaf : '#5cb83f', '#d8f08a')).join('')}<path d="M104 140q24 10 26 40" fill="none" ${line}/><path d="M130 176q14 12 0 34-14-20 0-34z" fill="${PAINT.magenta}" ${line}/>`;
}
export const bananaBox = { w: 200, h: 250 };

/** Cardamom: long arching stems with leaves on both sides, pods at the foot. */
export function cardamom(seed) {
  const roll = dice(seed);
  let out = '';
  for (const [i, lean] of [-58, 56, -36, 35, -14, 13].entries()) {
    const long = 150 + roll() * 26 - Math.abs(lean) * 0.7;
    const pairs = Array.from({ length: 5 }, (_, k) => {
      const at = 62 + (k * (long - 62)) / 5;
      const wide = 46 - k * 4;
      return `<g transform="translate(0 ${f(-at)})"><path d="M0 0Q${-wide * 0.5}-24 ${-wide}-15Q${-wide * 0.5} 3 0 0zM0-9Q${wide * 0.5}-33 ${wide}-24Q${wide * 0.5}-6 0-9z"/></g>`;
    }).join('');
    out += `<g transform="translate(${120 + lean * 0.35} 178) rotate(${f(lean + (roll() - 0.5) * 5)})"><path d="M0 0Q${f(-lean * 0.12)} ${f(-long / 2)} 0 ${f(-long)}" stroke="${PAINT.bottle}" stroke-width="8" fill="none" stroke-linecap="round"/><path d="M0 0Q${f(-lean * 0.12)} ${f(-long / 2)} 0 ${f(-long)}" stroke="#a5cf4c" stroke-width="4" fill="none" stroke-linecap="round"/><g fill="${i % 2 ? PAINT.leaf : '#5cb83f'}" stroke="${PAINT.bottle}" stroke-width="2.500" stroke-linejoin="round">${pairs}<path d="M0 ${f(-long)}q-10-22 2-40q10 20-2 40z"/></g></g>`;
  }
  const pods = Array.from({ length: 9 }, () => `<ellipse cx="${f(70 + roll() * 100)}" cy="${f(166 + roll() * 10)}" rx="5.500" ry="8"/>`).join('');
  return `${out}<g fill="#d8ec74" stroke="${PAINT.bottle}" stroke-width="2.500">${pods}</g>`;
}
export const cardamomBox = { w: 240, h: 184 };

export function grass(seed) {
  const roll = dice(seed);
  return Array.from({ length: 15 }, (_, i) => {
    const x = 60 + (i - 7) * 2.600;
    const tip = 60 + (i - 7) * 8.500;
    return `<path d="M${f(x - 2.500)} 60Q${f((x + tip) / 2)} ${f(26 + roll() * 12)} ${f(tip)} ${f(12 + Math.abs(i - 7) * 4 + roll() * 8)}Q${f((x + tip) / 2 + 6)} 36 ${f(x + 2.500)} 60z" fill="${i % 3 ? '#a6c93c' : '#e0d24a'}"/>`;
  }).join('');
}
export const grassBox = { w: 120, h: 60 };

export function bush(seed) {
  const roll = dice(seed);
  const [a, b] = seed % 2 ? [PAINT.magenta, PAINT.canary] : [PAINT.orange, PAINT.cream];
  const flowers = Array.from({ length: 9 }, () => {
    const x = f(18 + roll() * 104);
    const y = f(22 + roll() * 42);
    return `<g transform="translate(${x} ${y})" fill="${a}"><circle cx="-4" r="4"/><circle cx="4" r="4"/><circle cy="-4" r="4"/><circle cy="4" r="4"/><circle r="3" fill="${b}"/></g>`;
  }).join('');
  return `<g fill="${PAINT.fern}" ${line}><path d="${puff(44, 56, 32, 9, roll, 0.8)}"/><path d="${puff(94, 54, 34, 9, roll, 0.8)}"/><path d="${puff(68, 44, 34, 10, roll, 0.8)}"/></g><path d="${puff(56, 38, 18, 7, roll, 0.7)}" fill="${PAINT.leaf}"/>${flowers}`;
}
export const bushBox = { w: 140, h: 86 };

export function rock() {
  return `<path d="M4 60q2-26 24-38 22-14 44 2 24 12 24 36z" fill="#7d6f9e" ${line}/><path d="M18 40q14-22 36-16-22 6-26 22z" fill="#b3a6d0"/>`;
}
export const rockBox = { w: 100, h: 62 };

// ---- who else is on the road ----

export function goat(coat = PAINT.cream, patch = '#8a4a3a') {
  return `<g ${line}>
    <path d="M38 72l-4 42h9l5-38M54 76l2 38h9l1-38M98 74l-2 40h9l5-38M112 70l5 44h9l-2-48" fill="${coat}"/>
    <path d="M26 48q-10-12-15-2 6 2 10 14z" fill="${coat}"/>
    <path d="M24 60q0-20 26-20h54q22 0 24 18 0 24-26 24H44q-20 0-20-22z" fill="${coat}"/>
    <path d="M58 41q26-6 36 3 0 22-18 24-18-4-18-27z" fill="${patch}" stroke="none"/>
    <path d="M108 52q0-26 18-34l22 8q14 6 12 16-4 8-20 7-6 14-20 16z" fill="${coat}"/>
    <path d="M128 20q-8-18 4-20 2 10 8 20M138 22q0-16 11-15-2 9-1 17" fill="#d9c08a"/>
    <path d="M124 26q-16-2-20 9 12 4 22-1z" fill="${patch}"/>
    <path d="M148 50l-3 14-6-12z" fill="${coat}"/>
  </g><circle cx="140" cy="32" r="3.400" fill="${INK}"/><path d="M155 40q3 1 5-1" stroke="${INK}" stroke-width="2.500" fill="none"/>
  <path d="M110 58q8 10 20 6" stroke="${PAINT.vermilion}" stroke-width="6" fill="none" stroke-linecap="round"/><circle cx="122" cy="69" r="5.500" fill="${PAINT.canary}" stroke="${INK}" stroke-width="2.500"/>`;
}
export const goatBox = { w: 166, h: 116 };

export function hen() {
  return `<g ${line}><path d="M8 34q-8-18 4-26 4 12 18 14 24 0 32-16 6-10 16-2 6 6-2 14 4 34-30 36-28 0-38-20z" fill="${PAINT.vermilion}"/><path d="M30 34q14-8 26 2-8 14-22 10z" fill="${PAINT.orange}"/><path d="M68 6q2-8 6-4 4-6 6 1 5 0 1 8" fill="${PAINT.magenta}"/><path d="M79 12l11 4-11 4z" fill="${PAINT.canary}"/><path d="M36 54v14M46 54v14M31 68h8M41 68h9" fill="none" stroke="${PAINT.orange}"/></g><circle cx="73" cy="12" r="2.600" fill="${INK}"/>`;
}
export const henBox = { w: 92, h: 72 };

export function chick() {
  return `<g ${line}><path d="M4 18q0-14 14-14 6-6 13 0 6 6-1 11 0 13-13 13T4 18z" fill="${PAINT.canary}"/><path d="M33 7l7 2-6 4z" fill="${PAINT.orange}"/><path d="M14 28v7M21 28v7" stroke="${PAINT.orange}"/></g><circle cx="28" cy="7" r="2" fill="${INK}"/>`;
}
export const chickBox = { w: 42, h: 38 };

/** The bus that brought everyone, left where the tar ends. */
export function bus() {
  const windows = Array.from({ length: 6 }, (_, i) => `<path d="M${34 + i * 58} 44h48v42h-48z" fill="#26476e" ${line}/><path d="M${40 + i * 58} 48h14l-14 26z" fill="#fff" opacity=".25"/>`).join('');
  const lotus = Array.from({ length: 8 }, (_, i) => `<g transform="translate(${44 + i * 50} 122)" fill="${i % 2 ? PAINT.canary : PAINT.cream}"><path d="M0-10q7 8 0 16-7-8 0-16zM-12-5q10 1 12 11-11 0-12-11zM12-5q-10 1-12 11 11 0 12-11z"/></g>`).join('');
  return `<g ${line}><path d="M22 14h388q26 0 30 26l10 62v50q0 8-8 8H18q-8 0-8-8V26q0-12 12-12z" fill="${PAINT.vermilion}"/></g>
  <path d="M12 96h436l2 14H12z" fill="${PAINT.canary}"/><path d="M12 110h438v26H12z" fill="${PAINT.peacock}"/>${lotus}<path d="M12 136h438v7H12z" fill="${PAINT.canary}"/>
  ${windows}<path d="M386 40h34q12 2 14 16l5 34h-53z" fill="#26476e" ${line}/><path d="M24 20h380v8H24z" fill="${PAINT.cream}"/>

  <g transform="translate(96 160) scale(.72)">${wheel()}</g><g transform="translate(352 160) scale(.72)">${wheel()}</g>`;
}
export const busBox = { w: 456, h: 196 };

export function car(paint, stripe) {
  return `<g ${line}><path d="M12 70q-2-22 18-26l18-3q22-29 52-29h32q24 0 42 30l26 6q20 5 20 26 0 8-10 8H22q-10 0-10-12z" fill="${paint}"/><path d="M58 42q14-20 38-21v21zM106 21h24q17 0 30 21h-54z" fill="#26476e"/></g><path d="M14 62h204v6H13z" fill="${stripe}"/><g transform="translate(58 82) scale(.5)">${wheel()}</g><g transform="translate(174 82) scale(.5)">${wheel()}</g>`;
}
export const carBox = { w: 232, h: 108 };

// ---- ornaments ----

/** A row of lotuses between two lines, for the edges of painted boards. Repeats every 96. */
export function lotusBand(a = PAINT.canary, b = PAINT.magenta, ground = PAINT.peacock) {
  const flower = (x, up) => `<g transform="translate(${x} ${up ? 24 : 16}) scale(1 ${up ? 1 : -1})"><path d="M0-17q9 10 0 21-9-11 0-21z" fill="${b}"/><path d="M-18-9q14 0 18 14-17 1-18-14zM18-9Q4-9 0 5q17 1 18-14z" fill="${a}"/><path d="M-11-14q10 5 11 18-13-5-11-18zM11-14Q1-9 0 4q13-5 11-18z" fill="${PAINT.cream}"/></g>`;
  return `<rect width="96" height="40" fill="${ground}"/><path d="M0 3h96M0 37h96" stroke="${a}" stroke-width="3"/>${flower(24, true)}${flower(72, false)}<circle cx="48" cy="20" r="3.500" fill="${PAINT.cream}"/><circle cy="20" r="3.500" fill="${PAINT.cream}"/><circle cx="96" cy="20" r="3.500" fill="${PAINT.cream}"/>`;
}

/** A round flower with rays, like the medallions on a tailboard. */
export function medallion(a = PAINT.canary, b = PAINT.vermilion, c = PAINT.sea) {
  const ring = (count, r, rx, ry, fill, turn = 0) => Array.from({ length: count }, (_, i) => `<ellipse cy="${-r}" rx="${rx}" ry="${ry}" transform="rotate(${(i * 360) / count + turn})" fill="${fill}"/>`).join('');
  return `<circle r="58" fill="${c}"/><circle r="58" fill="none" stroke="${PAINT.cream}" stroke-width="3"/>${ring(16, 45, 5.500, 11, a)}${ring(16, 32, 5, 10, PAINT.cream, 11.250)}${ring(8, 19, 7, 13, b)}<circle r="10" fill="${a}"/><circle r="4.500" fill="${b}"/>`;
}

export function peacock() {
  const feathers = Array.from({ length: 13 }, (_, i) => {
    const a = -84 + i * 14;
    return `<g transform="rotate(${a})"><path d="M0-30V-150" stroke="${PAINT.leaf}" stroke-width="5"/><path d="M0-196q26 26 0 62-26-36 0-62z" fill="${i % 2 ? PAINT.sea : PAINT.leaf}" stroke="${INK}" stroke-width="3"/><path d="M0-184q15 17 0 40-15-23 0-40z" fill="${PAINT.canary}"/><circle cy="-160" r="8" fill="${PAINT.violet}"/><circle cy="-162" r="3" fill="#fff"/></g>`;
  }).join('');
  return `<g transform="translate(200 214)">${feathers}<g ${line}><path d="M-26 20q-10-58 14-84 4-22-4-38 2-20 18-20 15 1 15 17-2 12-1 32 24 36 12 93z" fill="${PAINT.peacock}"/><path d="M-6-112l-20 6 18 5z" fill="${PAINT.canary}"/></g><circle cx="0" cy="-108" r="4" fill="#fff"/><circle cx="-1" cy="-108" r="2" fill="${INK}"/><path d="M4-122l-6-16M9-122v-18M14-120l7-14" stroke="${PAINT.sea}" stroke-width="3.500" stroke-linecap="round"/><path d="M-14-30q12 8 26 0M-18-10q17 9 34 0M-18 8q18 8 36 0" stroke="${PAINT.sea}" stroke-width="5" fill="none" stroke-linecap="round"/></g>`;
}
export const peacockBox = { w: 400, h: 240 };
