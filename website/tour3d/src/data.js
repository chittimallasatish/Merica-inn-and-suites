// Everything the tour says about the hotel lives here: rooms, booking links, scenes and tour stops.
// No prices, availability or room sizes: Cloudbeds shows the live price and takes the payment.

const CLOUDBEDS = 'https://us2.cloudbeds.com/reservation/iDyq65';
export const PHONE = { href: 'tel:+19038737500', text: '(903) 873-7500' };
export const EMAIL = 'contact@mericainnandsuites.com';

const EVERY = ['Microwave and mini fridge', 'Smart TV', 'Free Wi-Fi', 'Free hot breakfast'];
const img = n => `/img/${n}-800.webp`;

// rid = the room type's own Cloudbeds link. scene = the 3D room that shows it (none yet = list and photo only).
export const ROOMS = [
  { id: 'king', rid: '173363917291722', name: 'Standard King', beds: '1 king bed', sleeps: 2, scene: 'king', photo: img('king-size-bed'),
    text: 'For one guest or a couple. A king bed, a desk with a chair, and an armchair by the window.', has: EVERY },
  { id: 'king-shower', rid: '173638737842402', name: 'Standard King, walk-in shower', access: true, beds: '1 king bed', sleeps: 2, photo: img('king-size-bed'), like: 'Standard King',
    text: 'An accessible king room with a walk-in shower and grab bars.', has: ['Walk-in shower with grab bars', ...EVERY] },
  { id: 'queens', rid: '173671383400659', name: 'Double Queen', beds: '2 queen beds', sleeps: 4, scene: 'queens', photo: img('double-bed'),
    text: 'Two queen beds, with space for a family or a group of friends.', has: EVERY },
  { id: 'queens-access', rid: '173659916816605', name: 'Double Queen, accessible', access: true, beds: '2 queen beds', sleeps: 4, photo: img('double-bed'), like: 'Double Queen',
    text: 'An accessible room with two queen beds.', has: EVERY },
  { id: 'queens-shower', rid: '173669109579960', name: 'Double Queen, walk-in shower', access: true, beds: '2 queen beds', sleeps: 4, photo: img('double-bed'), like: 'Double Queen',
    text: 'An accessible room with two queen beds and a walk-in shower.', has: ['Walk-in shower', ...EVERY] },
  { id: 'suite', rid: '173659767664769', name: 'King Suite with sofa bed', beds: '1 king bed and a sofa bed', sleeps: 3, photo: img('king-suite'),
    text: 'For families and business stays. A king bed and a pull-out couch.', has: ['Sofa bed', ...EVERY] },
  { id: 'suite-access', rid: '173669060075668', name: 'King Suite, accessible', access: true, beds: '1 king bed and a sofa bed', sleeps: 3, photo: img('king-suite'), like: 'King Suite',
    text: 'An accessible suite with a sofa bed, a walk-in shower and grab bars.', has: ['Walk-in shower with grab bars', 'Sofa bed', ...EVERY] },
  { id: 'suite-wheelchair', rid: '173670731128980', name: 'King Suite, wheelchair accessible', access: true, beds: '1 king bed and a sofa bed', sleeps: 3, photo: img('king-suite'), like: 'King Suite',
    text: 'A wheelchair-accessible suite with a sofa bed and a tub with shower.', has: ['Tub with shower', 'Sofa bed', ...EVERY] }
];
export const HALL = { id: 'hall', rid: '173668289118428', name: 'Conference hall', photo: img('conference-hall'),
  text: 'An events space for up to 50 guests, with round tables and a food and coffee area.', has: ['HD projector', 'Large smart TV', 'Round tables', 'Coffee and food-service area'] };
export const roomById = id => ROOMS.find(r => r.id === id);

// Cloudbeds link for a room (or for all rooms). Dates and guests are carried over when the guest picked them.
export function bookingUrl(room, stay = {}) {
  const q = new URLSearchParams();
  if (room) q.set('rid', room.rid);
  if (stay.checkin && stay.checkout) {
    q.set('checkin', stay.checkin); q.set('checkout', stay.checkout);
    q.set('adults', stay.adults); q.set('kids', stay.children);
  }
  const s = q.toString(); return CLOUDBEDS + (s && '?' + s);
}

// Information points. at = position in the 3D scene (metres). zone = where it can be seen from.
export const SPOTS = [
  { id: 'desk', zone: 'lobby', at: [0, 1.7, -6.6], label: 'Front desk', title: 'Front desk',
    text: 'Check-in starts at 3 PM and check-out is 12 PM. Late check-out until 2:30 PM is $25, subject to availability.', call: true },
  { id: 'lounge', zone: 'lobby', at: [-9.3, 1.0, 1.6], label: 'Lobby lounge', title: 'Lobby lounge', photo: img('img_0917'),
    text: 'Sit by the fireplace, or wait here for the rest of your group.' },
  { id: 'breakfast', zone: 'lobby', at: [5.8, 1.6, 2], label: 'Breakfast room', title: 'Breakfast room', photo: img('img_0911'),
    text: 'Free hot breakfast every morning, 6 AM to 9 AM.' },
  { id: 'to-hall', zone: 'lobby', at: [6.4, 1.6, -3.5], label: 'To the rooms', go: 'hall' },
  { id: 'door-king', zone: 'hall', at: [15.1, 1.85, -4.3], label: 'Open Standard King', go: 'king' },
  { id: 'door-queens', zone: 'hall', at: [17.2, 1.2, -2.7], label: 'Open Double Queen', go: 'queens' },
  { id: 'door-suite', zone: 'hall', at: [11, 1.5, -2.7], label: 'King Suite', title: 'King Suite with sofa bed', photo: img('king-suite'), room: 'suite',
    text: 'A king bed and a pull-out couch. Sleeps 3. The 3D version of this room is on its way, and you can already book it.' },
  { id: 'to-lobby', zone: 'hall', at: [6.3, 1.5, -3.5], label: 'Back to the lobby', go: 'lobby' },

  { id: 'k-bed', zone: 'king', at: [13.2, 0.95, -8.75], label: 'King bed', title: 'King bed', photo: img('king-size-bed'),
    text: 'One king bed with plush bedding, and a nightstand and lamp on each side. This room sleeps 2.' },
  { id: 'k-tv', zone: 'king', at: [15.7, 1.55, -8.25], label: 'TV', title: 'Smart TV', photo: img('img_0894'), text: 'A flat-screen smart TV across from the bed.' },
  { id: 'k-fridge', zone: 'king', at: [15.4, 0.62, -7.68], label: 'Microwave and fridge', title: 'Microwave and mini fridge', text: 'Both are in the cabinet under the TV, next to the drawers.' },
  { id: 'k-desk', zone: 'king', at: [15.45, 1.1, -10.35], label: 'Desk', title: 'Desk and chair', text: 'A place to work, with a lamp and free Wi-Fi.' },
  { id: 'k-bath', zone: 'king', at: [13, 1.5, -6.1], label: 'Bathroom', title: 'Bathroom', photo: img('rest-room'), text: 'A lighted mirror, a wide counter and fresh towels.' },
  { id: 'k-exit', zone: 'king', at: [15.1, 1.5, -4.5], label: 'Back to the hallway', go: 'hall' },

  { id: 'q-beds', zone: 'queens', at: [15.4, 0.95, 2.2], label: 'Two queen beds', title: 'Two queen beds', photo: img('double-bed'),
    text: 'Two queen beds with plush bedding and a nightstand between them. This room sleeps 4.' },
  { id: 'q-tv', zone: 'queens', at: [17.8, 1.55, 1.25], label: 'TV', title: 'Smart TV', text: 'A flat-screen smart TV across from the beds.' },
  { id: 'q-fridge', zone: 'queens', at: [17.5, 0.62, .7], label: 'Microwave and fridge', title: 'Microwave and mini fridge', text: 'Both are in the cabinet under the TV, next to the drawers.' },
  { id: 'q-desk', zone: 'queens', at: [17.55, 1.1, 3.8], label: 'Desk', title: 'Desk and chair', text: 'A place to work, with a lamp and free Wi-Fi.' },
  { id: 'q-bath', zone: 'queens', at: [15.1, 1.5, -.9], label: 'Bathroom', title: 'Bathroom', photo: img('rest-room'), text: 'A lighted mirror, a wide counter and fresh towels.' },
  { id: 'q-exit', zone: 'queens', at: [17.2, 1.5, -2.5], label: 'Back to the hallway', go: 'hall' }
];

// Places on the map. look = direction in degrees (0 = away from the entrance, 90 = left, -90 = right).
export const PLACES = [
  { id: 'lobby', name: 'Lobby', pos: [0, 4.4], look: 0 },
  { id: 'hall', name: 'Hallway', pos: [11.9, -3.5], look: -90 },
  { id: 'king', name: 'Standard King', pos: [15.05, -7.2], look: 40, room: 'king' },
  { id: 'queens', name: 'Double Queen', pos: [17.1, .3], look: 140, room: 'queens' }
];
// Shown on the map as not open yet. Each one moves into PLACES when its scene is built.
export const COMING = ['King Suite', 'Breakfast', 'Conference hall', 'Pool', 'Fitness center', 'Parking and charging', 'Floors 2 and 3'];

// Guided tour. path = floor points to pass through on the way there.
export const STOPS = [
  { place: 'lobby', path: [[0, 4.6], [0, 1.4]], look: 0, tilt: -3, text: 'Welcome to Merica Inn & Suites in Wills Point, Texas. The front desk is straight ahead.' },
  { place: 'lobby', path: [[-2.4, 1.5], [-5.2, 1.5]], look: 90, tilt: -8, text: 'The lobby lounge has a fireplace, a TV and plenty of seats.' },
  { place: 'lobby', path: [[-2, 1], [1.9, 1.5]], look: -96, tilt: -2, text: 'The breakfast room is on this side. Hot breakfast is free, 6 AM to 9 AM.' },
  { place: 'hall', path: [[3.4, -2.2], [5.8, -3.5], [8.6, -3.5]], look: -90, tilt: -2, text: 'This hallway leads to the guest rooms.' },
  { place: 'king', path: [[13.4, -3.5], [15.1, -3.6], [15.1, -5.4], [15.05, -7.2]], look: 40, tilt: -13, text: 'This is the Standard King. It sleeps 2 and has an armchair by the window.' },
  { place: 'king', path: [[14.7, -8.4], [14.5, -10.6]], look: -145, tilt: -9, text: 'Across from the bed are a smart TV, a microwave, a mini fridge and a desk.' },
  { place: 'queens', path: [[14.75, -8.4], [15.05, -6], [15.1, -3.6], [17.1, -3.4], [17.2, -1.6], [17.1, .3]], look: 140, tilt: -13, text: 'Across the hall is the Double Queen. Two queen beds, and it sleeps 4.' },
  { place: 'queens', path: [[16.9, 1.6], [16.6, 4.6]], look: 28, tilt: -9, text: 'Same smart TV, microwave, mini fridge and desk. Found your room? Book it right here.' }
];
