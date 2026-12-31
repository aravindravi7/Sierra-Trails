// The rooms, in the order the photo row walks through them. Two photos in one [ ] stand side by side.
export const rooms = [
  {
    id: 'living',
    name: 'Living and dining',
    where: 'First floor, in the middle',
    text: 'Sofas and a TV by folding glass doors that open to the hills, with the dining table at the other end and a full kitchen on the same floor.',
    photos: [
      { small: 'media/living-800.webp', large: 'media/living-1400.webp', caption: 'Sofas and TV, doors open to the hills', alt: 'Living room with two sofas, a TV and folding glass doors open to the hills' },
      [
        { small: 'media/long-room-640.webp', large: 'media/long-room-960.webp', caption: 'One long room', alt: 'Sofas in front, with the dining table at the far end of the same room' },
        { small: 'media/sofa-tv-640.webp', large: 'media/sofa-tv-960.webp', caption: 'Looking out to the balcony', alt: 'Sofa by the folding glass doors and a TV on the panelled wall' },
      ],
      { small: 'media/dining-800.webp', large: 'media/dining-1400.webp', caption: 'Dining space', alt: 'Wooden dining table with chairs and a bench beside a glass wall' },
    ],
  },
  {
    id: 'bed1',
    name: 'Bedroom one',
    where: 'First floor, hill side',
    text: 'Glass on two sides, so the hills are the first thing you see in the morning. Step out to chairs on the balcony.',
    has: 'King bed and a floor mattress, attached bathroom',
    photos: [
      [
        { small: 'media/corner-room-640.webp', large: 'media/corner-room-960.webp', caption: 'King bed, glass on two sides', alt: 'King bed facing tall windows on two sides' },
        { small: 'media/king-room-640.webp', large: 'media/king-room-960.webp', caption: 'Chairs by the window', alt: 'Two brown chairs and a low table by the window, a green hill outside' },
      ],
      { small: 'media/balcony-room-800.webp', large: 'media/balcony-room-1400.webp', caption: 'Doors to the balcony', alt: 'Sliding glass doors from the bedroom to the balcony, hills beyond' },
      { small: 'media/balcony-800.webp', large: 'media/balcony-1400.webp', caption: 'Its balcony', alt: 'Timber balcony with a chair facing a grassy hill', from: '8%' },
      [
        { small: 'media/bathroom-640.webp', large: 'media/bathroom-960.webp', caption: 'One of the five bathrooms', alt: 'Bathroom with stone walls, a glass screen and a black basin' },
        { small: 'media/shower-640.webp', large: 'media/shower-960.webp', caption: 'Shower with a window', alt: 'Steel shower panel beside a patterned glass window' },
      ],
    ],
  },
  {
    id: 'bed2',
    name: 'Bedroom two',
    where: 'First floor, pool side',
    text: 'Tall windows on two sides, a sitting corner with patterned blue chairs, and doors onto the balcony.',
    has: 'King bed and a floor mattress, attached bathroom',
    photos: [
      [
        { small: 'media/blue-room-640.webp', large: 'media/blue-room-960.webp', caption: 'King bed, doors to the balcony', alt: 'King bed with the balcony on one side and trees on the other' },
        { small: 'media/blue-corner-640.webp', large: 'media/blue-corner-960.webp', caption: 'Sitting corner', alt: 'Two blue chairs and a low table in a corner of glass' },
      ],
      { small: 'media/blue-chairs-800.webp', large: 'media/blue-chairs-1400.webp', caption: 'Blue chairs, loft stairs outside', alt: 'Two patterned blue chairs and footstools by the window, garden and stairs outside', from: '14%' },
    ],
  },
  {
    id: 'bunk',
    name: 'Bunk room',
    where: 'First floor, at the back',
    text: 'Just off the dining space. Perfect for the kids, or for whoever loses the coin toss.',
    has: 'One bunk bed, attached bathroom. This is bedroom five',
    photos: [
      { small: 'media/bunks-800.webp', large: 'media/bunks-1400.webp', caption: 'The dining table is just outside', alt: 'Bunk bed with a side table, and the dining table seen through the open door', from: '0' },
      { small: 'media/entry-800.webp', large: 'media/entry-1400.webp', caption: 'Its door is on the left here', alt: 'Dining space with the bunk room door on the left and the main door beside it', from: '0' },
    ],
  },
  {
    id: 'sunken',
    name: 'Sunken living room',
    where: 'Ground floor, in the middle',
    text: 'Step down into leather sofas beside a glowing wall, then fold the doors right back and walk out onto the deck.',
    photos: [
      { small: 'media/sunken-800.webp', large: 'media/sunken-1400.webp', caption: 'Step down to the sofas', alt: 'Leather sofas in a sunken floor beside a backlit timber wall, glass doors on the right' },
      { small: 'media/doors-900.webp', large: 'media/doors-1600.webp', caption: 'Doors onto the deck', alt: 'Folding doors opened onto a timber deck in the trees' },
      { small: 'media/deck-800.webp', large: 'media/deck-1400.webp', caption: 'The deck outside', alt: 'Deck under a glass canopy beside the stone-clad house, hills beyond', from: '10%' },
      { small: 'media/sunken-night-800.webp', large: 'media/sunken-night-1400.webp', caption: 'At night, with bedroom four next door', alt: 'The sunken living room lit up at night, with bedroom four’s windows beside it', from: '0' },
    ],
  },
  {
    id: 'bed3',
    name: 'Bedroom three',
    where: 'Ground floor, pool side',
    text: 'Garden on two sides, timber slats that climb the wall and cross the ceiling, and a desk by the door.',
    has: 'Queen bed and a floor mattress, attached bathroom',
    photos: [
      [
        { small: 'media/queen-room-640.webp', large: 'media/queen-room-960.webp', caption: 'Queen bed under the slats', alt: 'Queen bed with a slatted timber wall behind it and a blue rug' },
        { small: 'media/queen-view-640.webp', large: 'media/queen-view-960.webp', caption: 'Garden on two sides', alt: 'The bed beside tall windows looking onto the garden' },
      ],
      { small: 'media/desk-800.webp', large: 'media/desk-1400.webp', caption: 'Desk, sunken living room next door', alt: 'Writing desk with a kettle, and the sunken living room through the door', from: '20%' },
      [
        { small: 'media/queen-table-640.webp', large: 'media/queen-table-960.webp', caption: 'Table by the window', alt: 'Two wooden chairs and a glass table by the window' },
        { small: 'media/queen-garden-640.webp', large: 'media/queen-garden-960.webp', caption: 'The view from bed', alt: 'Garden, trees and green hills through the bedroom windows' },
      ],
    ],
  },
  {
    id: 'bed4',
    name: 'Bedroom four',
    where: 'Ground floor, hill side',
    text: 'Wake up facing a wall of glass, with hills around both sides of the corner.',
    has: 'Queen bed and a floor mattress, attached bathroom',
    photos: [
      { small: 'media/glass-room-800.webp', large: 'media/glass-room-1400.webp', caption: 'Queen bed in a corner of glass', alt: 'Queen bed facing corner windows that look onto the hills', from: '30%' },
      { small: 'media/glass-bed-800.webp', large: 'media/glass-bed-1400.webp', caption: 'Blue rug, table by the window', alt: 'Queen bed with a grey headboard and a blue rug, hills through the window', from: '20%' },
    ],
  },
  {
    id: 'loft',
    name: 'The loft',
    where: 'Under the roof',
    text: 'A glass-walled lounge with three balconies and its own washroom, for card games, karaoke or doing nothing at all.',
    photos: [
      { small: 'media/loft-night-800.webp', large: 'media/loft-night-1080.webp', caption: 'Glowing above the pool at night', alt: 'The loft’s glass gable glowing above the pool at night' },
      { small: 'media/gable-800.webp', large: 'media/gable-1400.webp', caption: 'Its own stairs, from the garden', alt: 'Glazed gable of the loft with an outside staircase', from: '5%' },
      { small: 'media/loft-800.webp', large: 'media/loft-1400.webp', caption: 'Sunrise behind the loft', alt: 'The house from the yard at sunrise, loft windows above', from: '80%' },
    ],
  },
  {
    id: 'pool',
    name: 'The pool',
    where: 'Beside the house',
    text: 'An infinity pool on the edge of the slope, with a timber deck, a sunken seat beside the water and benches for the whole group. There is an outdoor shower too.',
    photos: [
      { small: 'media/pool-edge-900.webp', large: 'media/pool-edge-1600.webp', caption: 'The infinity edge', alt: 'The infinity edge at night with trees beyond' },
      { small: 'media/pool-lounge-900.webp', large: 'media/pool-lounge-1600.webp', caption: 'Sunken seat and benches', alt: 'Sunken seat and benches beside the pool' },
      { small: 'media/pool-deck-900.webp', large: 'media/pool-deck-1600.webp', caption: 'Deck, pool and house', alt: 'The deck and pool lit at night, house behind' },
    ],
  },
];
