// The facts and prices every prototype shows, so each is changed in one place.

export const villa = {
  timeZone: 'Asia/Kolkata',
  guests: { included: 12, max: 16 },
  whatsapp: '919353310139',
  airbnb: 'https://www.airbnb.com/rooms/1313214434808703005',
};

// Airbnb's own totals for this listing with every fee in, read on 31 December 2026.
// The owner's direct rate replaces these before anything goes live.
const RATE = { night: 35110, extraGuest: 2440, perStay: 1500, weekly: 0.89 };

export function quote(nights, guests) {
  const extraGuests = Math.max(0, guests - villa.guests.included);
  const nightly = RATE.night + extraGuests * RATE.extraGuest;
  const total = Math.ceil(nights * nightly * (nights >= 7 ? RATE.weekly : 1)) + RATE.perStay;
  return {
    total,
    perPerson: Math.round(total / guests),
    perPersonNight: Math.round(total / guests / nights),
  };
}

export const rupees = (amount) => `₹${amount.toLocaleString('en-IN')}`;
