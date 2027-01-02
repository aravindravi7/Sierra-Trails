// Every space in the villa with photos from the December 2026 shoot, in the order the photo row walks through them.
// Two photos in one [ ] stand side by side. The names are put together below, so the files are listed here for the
// staging script: media/hall-*.webp media/court-*.webp media/bed1-*.webp media/bed2-*.webp media/bunk-beds-*.webp
// media/bunk-window-*.webp media/bunk-bed-*.webp media/bunk-bath-*.webp media/sunken-wall-*.webp media/sunken-sofa-*.webp
// media/sunken-doors-*.webp media/sunken-open-*.webp media/bed3-*.webp media/bed4-*.webp media/loft-inside-*.webp
// media/loft-roof-*.webp media/loft-gable-*.webp media/loft-dormers-*.webp media/pool-hills-*.webp media/pool-benches-*.webp
// media/pool-jaali-*.webp media/pool-dusk-*.webp media/pool-ladder-*.webp
const wide = (name, caption, alt, from) => ({ small: `media/${name}-800.webp`, large: `media/${name}-1400.webp`, caption, alt, from });
const tall = (name, caption, alt, from) => ({ small: `media/${name}-640.webp`, large: `media/${name}-960.webp`, caption, alt, from });

export const spaces = [
  {
    id: 'living',
    name: 'Living and dining',
    where: 'First floor, in the middle',
    text: 'One long room under timber beams. Sofas and a TV at the front, where glass doors fold back to the hills, the dining table at the back, and a full kitchen on the same floor.',
    photos: [
      wide('hall-day', 'The doors fold right back to the balcony', 'A long living room with two sofas under timber beams, folding doors open to green hills'),
      wide('hall-table', 'Dining at one end, sofas at the other', 'A timber dining table with a bench, and the sofas by the balcony doors beyond it'),
      [tall('hall-wood', 'The dining table', 'Dining table and chairs below a round paper-cut lamp and timber beams'), tall('hall-sofa', 'Sofas by the doors', 'Two sofas around a low table beside the folding doors and the TV')],
      wide('hall-back', 'Looking back to the courtyard doors', 'The living room in the evening with the dining table and glazed courtyard doors at the far end'),
    ],
  },
  {
    id: 'court',
    name: 'The courtyard',
    where: 'Behind the dining room',
    text: 'A table under hanging bulbs with the barbecue beside it, just outside the dining room. It has a roof of its own, so dinner outdoors goes ahead in the rain.',
    photos: [
      wide('court-table', 'Dinner outdoors, under cover', 'A timber table with folding chairs under rows of hanging bulbs, glazed doors to the house on the left'),
      wide('court-grill', 'Where the barbecue happens', 'A round barbecue and a long table in a walled courtyard lit by bulbs'),
    ],
  },
  {
    id: 'bed1',
    name: 'Bedroom one',
    where: 'First floor, hill side',
    text: 'Glass on two sides, so the hills are the first thing you see in the morning. Step straight out to your own chairs on the balcony.',
    has: 'King bed and a floor mattress, green marble bathroom',
    photos: [
      wide('bed1-corner', 'The view from bed', 'Tall windows on two sides of a bedroom corner, golden hills outside and a chair on the balcony'),
      wide('bed1-room', 'King bed', 'King bed on a timber platform with a grey headboard, two brown chairs by the curtains'),
      [tall('bed1-balcony', 'Its end of the balcony', 'Two timber chairs on a balcony looking at a grassy hill'), tall('bed1-bath', 'Its bathroom', 'Bathroom with green marble walls, a black basin and a ribbed timber vanity')],
      wide('bed1-evening', 'In the evening', 'The bedroom lit by ceiling spots, dark hills behind the glass'),
    ],
  },
  {
    id: 'bed2',
    name: 'Bedroom two',
    where: 'First floor, pool side',
    text: 'A sitting corner with patterned chairs, tall windows on two sides and doors onto the balcony. After dark the pool glows right outside.',
    has: 'King bed and a floor mattress, black marble bathroom',
    photos: [
      wide('bed2-evening', 'The pool lights, from your chair', 'Two patterned chairs and footstools by tall windows at night, the lit pool wall and the loft stairs outside'),
      wide('bed2-room', 'King bed', 'King bed below a coffered timber ceiling, with a wardrobe and patterned chairs'),
      [tall('bed2-corner', 'A corner of glass', 'Patterned chair in a corner of windows, trees and the balcony outside'), tall('bed2-bath', 'Its bathroom', 'Bathroom with black marble walls and a round mirror cabinet')],
      wide('bed2-balcony', 'Doors to the balcony', 'Sliding doors onto the balcony at dusk, a timber chair outside'),
    ],
  },
  {
    id: 'bunk',
    name: 'Bunk room',
    where: 'First floor, at the back',
    text: 'Just off the dining space, with a deep window seat over the garden. Perfect for the kids, or for whoever loses the coin toss.',
    has: 'One bunk bed, blue marble bathroom. This is bedroom five',
    photos: [
      wide('bunk-beds', 'The dining table is just outside', 'Timber bunk bed with lattice ends, the dining table seen through the open door'),
      wide('bunk-window', 'Window seat over the garden', 'A window seat with curtains drawn back, the bunk bed on the right'),
      [tall('bunk-bed', 'Lower bunk', 'Two pillows against a lattice headboard under the upper bunk'), tall('bunk-bath', 'Its bathroom', 'Bathroom with blue marble, a glass shower screen and a black basin')],
    ],
  },
  {
    id: 'sunken',
    name: 'Sunken living room',
    where: 'Ground floor, in the middle',
    text: 'Step down into leather sofas beside a glowing copper-coloured wall, then fold the doors right back and walk out onto the deck.',
    photos: [
      wide('sunken-wall', 'Leather sofas and a glowing wall', 'Two brown leather sofas in a sunken floor, facing a copper wall crossed by lines of light'),
      [tall('sunken-sofa', 'The wall is its own lamp', 'The sunken seating seen from above its timber edge, copper wall at the back'), tall('sunken-open', 'Seen from the deck', 'Folding timber doors half open at night, the lit room behind them')],
      wide('sunken-doors', 'Doors onto the deck', 'Timber doors folded open to a deck above the trees'),
    ],
  },
  {
    id: 'bed3',
    name: 'Bedroom three',
    where: 'Ground floor, pool side',
    text: 'Garden on two sides and timber slats that climb the wall and cross the ceiling. The bed stands on a timber platform that runs to the window.',
    has: 'Queen bed and a floor mattress, stone bathroom',
    photos: [
      wide('bed3-room', 'Garden on two sides', 'Queen bed on a timber platform beside floor-to-ceiling windows, two chairs at the far window'),
      wide('bed3-garden', 'What you wake up to', 'Trees and hills through a wall of sliding glass, a chair and table on the right'),
      [tall('bed3-bed', 'Slats up the wall', 'The bed below dark timber slats that rise and cross the ceiling'), tall('bed3-bath', 'Its bathroom', 'Bathroom in ochre stone with a black basin')],
      wide('bed3-slats', 'The other side of the room', 'White wall with timber slats above the headboard and a slanted shelf by the door'),
    ],
  },
  {
    id: 'bed4',
    name: 'Bedroom four',
    where: 'Ground floor, hill side',
    text: 'The same climbing timber slats as next door, with a table by the window and a wall of glass towards the valley.',
    has: 'Queen bed and a floor mattress, stone bathroom',
    photos: [
      wide('bed4-room', 'A wall of glass', 'Queen bed with timber slats on the left and sliding glass on the right, in the evening'),
      wide('bed4-slats', 'Slats, desk and garden', 'The bed below timber slats, a small table by the window'),
      [tall('bed4-bed', 'Queen bed', 'The bed on its timber platform below the slats'), tall('bed4-bath', 'Its bathroom', 'Black basin and toilet against olive stone')],
    ],
  },
  {
    id: 'loft',
    name: 'The loft',
    where: 'Under the roof',
    text: 'The whole top floor is one room with glass at both ends and two gables to the front. Three balconies, its own washroom, and space for everyone to dance, sing or lie on the floor.',
    photos: [
      wide('loft-inside', 'Lights along every rafter', 'A huge loft under a steel-framed roof, lines of light running along the rafters'),
      wide('loft-dormers', 'Two gables face the valley', 'The villa’s two front gables from the air, both open to balconies with glass rails'),
      [tall('loft-roof', 'Looking up', 'Steel trusses and lines of light meeting at the ridge of the loft'), tall('loft-gable', 'The glass end, from the pool', 'The glazed gable of the loft behind the pool deck')],
    ],
  },
  {
    id: 'pool',
    name: 'The pool',
    where: 'Beside the house',
    text: 'The far edge drops away to the valley. There is a timber deck, a sunken seat with the water at shoulder height, benches for the whole group, an outdoor shower and a second, smaller pool.',
    photos: [
      wide('pool-hills', 'Nothing past the edge but hills', 'A still infinity pool with trees and hills reflected in it'),
      wide('pool-benches', 'Benches along the terracotta screen', 'The pool, its sunken seat and the lit terracotta benches at night'),
      wide('pool-jaali', 'A quiet corner', 'Timber corner bench against a terracotta screen, pool ladder in front'),
      wide('pool-ladder', 'The same corner at night', 'Lit terracotta screen and bench beside the pool at night'),
      wide('pool-dusk', 'Deck and second pool', 'Evening light over the pool and deck, steps up to a smaller pool on the right'),
    ],
  },
];
