// Every space in the villa with its photos, in the order the photo row walks through them.
// Two photos in one [ ] stand side by side. The names are put together below, so the files are listed here for the
// staging script: media/living-open-*.webp media/dining-set-*.webp media/table-glass-*.webp media/paper-lamp-*.webp
// media/living-evening-*.webp media/court-*.webp media/dinner-evening-*.webp media/bed1-*.webp media/bed2-*.webp
// media/bunk-*.webp media/sunken-*.webp media/bed3-*.webp media/bed4-*.webp media/loft-*.webp media/pool-*.webp
const wide = (name, caption, alt, from) => ({ small: `media/${name}-800.webp`, large: `media/${name}-1400.webp`, caption, alt, from });
const tall = (name, caption, alt, from) => ({ small: `media/${name}-640.webp`, large: `media/${name}-960.webp`, caption, alt, from });

export const spaces = [
  {
    id: 'living',
    name: 'Living and dining',
    where: 'First floor, in the middle',
    text: 'One long room under timber beams. Sofas and a TV at the front, where glass doors fold back to the hills, the dining table at the back, and a full kitchen on the same floor.',
    photos: [
      wide('living-open', 'The doors fold right back to the balcony', 'A long living room with two sofas under timber beams, folding doors open to green hills'),
      wide('dining-set', 'Dining at one end, sofas at the other', 'A timber dining table against a pale blue wall, a round paper-cut lamp above it and a sofa beyond'),
      [tall('table-glass', 'Water on the table', 'Two glass bottles and green tumblers on a timber table'), tall('paper-lamp', 'The lamp over dinner', 'A round lamp of white petals, glowing orange from inside')],
      wide('living-evening', 'In the evening', 'Two pale sofas with bolsters around a low timber table, lamps reflected in the dark glass doors'),
    ],
  },
  {
    id: 'court',
    name: 'The courtyard',
    where: 'Behind the dining room',
    text: 'A table under hanging bulbs with the barbecue beside it, just outside the dining room. It has a roof of its own, so dinner outdoors goes ahead in the rain.',
    photos: [
      wide('court-bulbs', 'Dinner outdoors, under cover', 'A timber table with folding chairs under rows of hanging bulbs, glazed doors to the house on the left'),
      [tall('court-lantern', 'One of the wall lanterns', 'A glass lantern glowing amber on a dark wall'), tall('dinner-evening', 'The bulbs, seen from the dining table', 'The dining table at night below the paper-cut lamp, courtyard bulbs behind the glass doors')],
    ],
  },
  {
    id: 'bed1',
    name: 'Bedroom one',
    where: 'First floor, hill side',
    text: 'Glass on two sides, so the hills are the first thing you see in the morning. Step straight out to your own chairs on the balcony.',
    has: 'King bed and a floor mattress, green marble bathroom',
    photos: [
      wide('bed1-hills', 'Hills on two sides', 'A bedroom corner of tall windows, green hills outside and a chair on the balcony'),
      wide('bed1-linen', 'King bed', 'King bed with white linen and a grey headboard on a timber platform, a leather chair by the window'),
      [tall('bed1-chair', 'A chair at the window', 'A brown leather chair against a bright window'), tall('bed1-basin', 'Its bathroom', 'A black stone basin and a brushed brass tap against green marble')],
      wide('bed1-terrace', 'Your end of the balcony', 'Two timber chairs on a balcony facing a grassy hill'),
    ],
  },
  {
    id: 'bed2',
    name: 'Bedroom two',
    where: 'First floor, pool side',
    text: 'A sitting corner with patterned chairs, tall windows on two sides and doors onto the balcony. After dark the pool glows right outside.',
    has: 'King bed and a floor mattress, black marble bathroom',
    photos: [
      wide('bed2-light', 'King bed, doors to the balcony', 'King bed in a white room with a coffered timber ceiling and glass doors to the balcony'),
      [tall('bed2-pattern', 'The sitting corner', 'A blue patterned chair and footstool beside a glass table'), tall('bed2-marble', 'Its bathroom', 'Brushed brass shower fittings on black marble with copper veins')],
      [tall('bed2-plant', 'By the bed', 'A rosewood bedside table with a small fern in a clay pot'), tall('bed2-basin', 'Black marble, warm timber', 'A black basin on a ribbed timber vanity')],
    ],
  },
  {
    id: 'bunk',
    name: 'Bunk room',
    where: 'First floor, at the back',
    text: 'Just off the dining space, with a deep window seat over the garden. Perfect for the kids, or for whoever loses the coin toss.',
    has: 'One bunk bed, blue marble bathroom. This is bedroom five',
    photos: [
      wide('bunk-lattice', 'The dining table is just outside', 'Timber bunk bed with lattice sides, the dining table seen through the open door'),
      [tall('bunk-curtain', 'Window seat over the garden', 'Dark curtains drawn back from a bright garden window'), tall('bunk-tap', 'Its bathroom', 'A brass tap over a black basin, pale blue marble behind it')],
      wide('bunk-upper', 'The upper bunk', 'A white pillow on the upper bunk behind its timber rail'),
    ],
  },
  {
    id: 'sunken',
    name: 'Sunken living room',
    where: 'Ground floor, in the middle',
    text: 'Step down into leather sofas beside a glowing copper-coloured wall, then fold the doors right back and walk out onto the deck.',
    photos: [
      wide('sunken-glow', 'Leather sofas and a glowing wall', 'Two brown leather sofas in a sunken floor, facing a copper wall crossed by lines of light'),
      [tall('sunken-table', 'The little table', 'A low table of polished wood catching the light of the wall'), tall('sunken-leather', 'Soft leather', 'A tan leather sofa in warm lamplight')],
      wide('sunken-fold', 'Doors onto the deck', 'Timber doors folded open to a deck above the trees'),
    ],
  },
  {
    id: 'bed3',
    name: 'Bedroom three',
    where: 'Ground floor, pool side',
    text: 'Garden on two sides and timber slats that climb the wall and cross the ceiling. The bed stands on a timber platform that runs to the window.',
    has: 'Queen bed and a floor mattress, stone bathroom',
    photos: [
      wide('bed3-green', 'Garden on two sides', 'Queen bed on a timber platform beside floor-to-ceiling windows, two chairs at the far window'),
      [tall('bed3-front', 'Slats up the wall', 'The bed from its foot, dark timber slats rising behind it and crossing the ceiling'), tall('bed3-basin', 'Its bathroom', 'A black basin on a ribbed timber vanity in ochre stone')],
      wide('bed3-wake', 'What you wake up to', 'Trees and hills through a wall of sliding glass, a chair and table on the right'),
    ],
  },
  {
    id: 'bed4',
    name: 'Bedroom four',
    where: 'Ground floor, hill side',
    text: 'The same climbing timber slats as next door, with a table by the window and a wall of glass towards the valley.',
    has: 'Queen bed and a floor mattress, stone bathroom',
    photos: [
      wide('bed4-warm', 'In the evening', 'Queen bed below timber slats, curtains and a small table by the window'),
      [tall('bed4-front', 'Queen bed', 'White pillows below a grey headboard and dark timber slats'), tall('bed4-basin', 'Its bathroom', 'A glossy black basin against olive stone')],
    ],
  },
  {
    id: 'loft',
    name: 'The loft',
    where: 'Under the roof',
    text: 'The whole top floor is one room with glass at both ends and two gables to the front. Three balconies, its own washroom, and space for everyone to dance, sing or lie on the floor.',
    photos: [
      wide('loft-rafters', 'Lights along every rafter', 'A huge loft under a steel-framed roof, lines of light running along the rafters'),
      wide('loft-mirror', 'The glass end, twice', 'The lit glass gable of the loft at night, mirrored in the pool'),
      wide('loft-hill', 'The other glass end faces the hills', 'The villa from the side, its tall glass gable between trees and bare hills'),
    ],
  },
  {
    id: 'pool',
    name: 'The pool',
    where: 'Beside the house',
    text: 'The far edge drops away to the valley. There is a timber deck, a sunken seat with the water at shoulder height, benches for the whole group, an outdoor shower and a second, smaller pool.',
    photos: [
      wide('pool-still', 'Nothing past the edge but hills', 'A still infinity pool with trees and sky reflected in it, hills beyond'),
      wide('pool-deck-air', 'Deck, pool and sunken seat', 'The pool from above at an angle, a timber deck along one side and a sunken seat in the corner'),
      [tall('pool-line', 'Water to the brim', 'Trees mirrored in the pool beside the edge of the sunken seat'), tall('pool-rim', 'The sunken seat, at water level', 'The pool’s far edge against a valley of green hills')],
      wide('pool-rail', 'After dark', 'The pool ladder and glowing blue water at night'),
    ],
  },
];
