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
  { id: 'desk', zone: 'lobby', at: [-3.3, 1.5, 4.8], label: 'Front desk', title: 'Front desk',
    text: 'Check-in starts at 3 PM and check-out is 12 PM. Late check-out until 2:30 PM is $25, subject to availability.', call: true },
  { id: 'lounge', zone: 'lobby', at: [5.9, 1.0, 6.2], label: 'Lobby lounge', title: 'Lobby lounge', photo: img('img_0917'),
    text: 'Sit by the fireplace, or wait here for the rest of your group.' },
  { id: 'to-breakfast', zone: 'lobby', at: [0, 1.6, -2.2], label: 'Breakfast room', go: 'breakfast' },
  { id: 'to-hall', zone: 'lobby', at: [3.7, 1.7, -1], label: 'To the rooms', go: 'hall' },
  { id: 'breakfast', zone: 'breakfast', at: [-3.5, 1.3, -5.1], label: 'Hot breakfast', title: 'Breakfast room', photo: img('img_0911'),
    text: 'Free hot breakfast every morning, 6 AM to 9 AM.' },
  { id: 'b-lobby', zone: 'breakfast', at: [0, 1.6, -2], label: 'Back to the lobby', go: 'lobby' },
  { id: 'door-queens', zone: 'hall', at: [8.33, 1.7, -.1], label: 'Open Double Queen', go: 'queens' },
  { id: 'door-suite', zone: 'hall', at: [14.7, 1.4, -.1], label: 'King Suite', title: 'King Suite with sofa bed', photo: img('king-suite'), room: 'suite',
    text: 'A king bed and a pull-out couch. Sleeps 3. The 3D version of this room is on its way, and you can already book it.' },
  { id: 'door-king', zone: 'hall', at: [19.9, 1.85, -.1], label: 'Open Standard King', go: 'king' },
  { id: 'to-lobby', zone: 'hall', at: [3.7, 1.5, -.9], label: 'Back to the lobby', go: 'lobby' },
  { id: 'elevator', zone: 'hall', at: [-10.1, 1.5, -3.4], label: 'Elevator', title: 'Elevator', text: 'The elevator goes up to the guest rooms on floors 2 and 3.' },

  { id: 'k-bed', zone: 'king', at: [22, 0.95, 4.9], label: 'King bed', title: 'King bed', photo: img('king-size-bed'),
    text: 'One king bed with plush bedding, and a nightstand and lamp on each side. This room sleeps 2.' },
  { id: 'k-tv', zone: 'king', at: [19.6, 1.55, 4.9], label: 'TV', title: 'Smart TV', photo: img('img_0894'), text: 'A flat-screen smart TV across from the bed.' },
  { id: 'k-fridge', zone: 'king', at: [19.9, 0.62, 4.33], label: 'Microwave and fridge', title: 'Microwave and mini fridge', text: 'Both are in the cabinet under the TV, next to the drawers.' },
  { id: 'k-desk', zone: 'king', at: [19.8, 1.1, 6.8], label: 'Desk', title: 'Desk and chair', text: 'A place to work, with a lamp and free Wi-Fi.' },
  { id: 'k-bath', zone: 'king', at: [20.95, 1.5, 1.4], label: 'Bathroom', title: 'Bathroom', photo: img('rest-room'), text: 'A lighted mirror, a wide counter and fresh towels.' },
  { id: 'k-exit', zone: 'king', at: [19.9, 1.5, .1], label: 'Back to the hallway', go: 'hall' },

  { id: 'q-beds', zone: 'queens', at: [10.3, 0.95, 4.9], label: 'Two queen beds', title: 'Two queen beds', photo: img('double-bed'),
    text: 'Two queen beds with plush bedding and a nightstand between them. This room sleeps 4.' },
  { id: 'q-tv', zone: 'queens', at: [8.05, 1.55, 5.05], label: 'TV', title: 'Smart TV', text: 'A flat-screen smart TV across from the beds.' },
  { id: 'q-fridge', zone: 'queens', at: [8.3, 0.62, 4.48], label: 'Microwave and fridge', title: 'Microwave and mini fridge', text: 'Both are in the cabinet under the TV, next to the drawers.' },
  { id: 'q-desk', zone: 'queens', at: [8.2, 1.1, 6.85], label: 'Desk', title: 'Desk and chair', text: 'A place to work, with a lamp and free Wi-Fi.' },
  { id: 'q-bath', zone: 'queens', at: [9.35, 1.5, 1.4], label: 'Bathroom', title: 'Bathroom', photo: img('rest-room'), text: 'A lighted mirror, a wide counter and fresh towels.' },
  { id: 'q-exit', zone: 'queens', at: [8.33, 1.5, .1], label: 'Back to the hallway', go: 'hall' }
];

// Places on the map. look = direction in degrees (0 = away from the entrance, 90 = left, -90 = right).
// gate = the floor points between the place and the middle of the hallway, used to walk from one place to another.
export const PLACES = [
  { id: 'lobby', name: 'Lobby', pos: [1.5, 6.2], look: 38, gate: [[1, 2]] },
  { id: 'breakfast', name: 'Breakfast', pos: [-.15, -2.7], look: 4, gate: [] },
  { id: 'hall', name: 'Hallway', pos: [6, -.98], look: -90, gate: [] },
  { id: 'queens', name: 'Double Queen', pos: [8.75, 3], look: 212, room: 'queens', gate: [[8.35, 1.6], [8.33, .3]] },
  { id: 'king', name: 'Standard King', pos: [20.3, 3], look: 212, room: 'king', gate: [[19.95, 1.6], [19.91, .3]] }
];
// Shown on the map as not open yet. Each one moves into PLACES when its scene is built.
export const COMING = ['King Suite', 'Conference hall', 'Pool', 'Fitness center', 'Parking and charging', 'Floors 2 and 3'];

// Guided tour. path = floor points to pass through on the way there.
export const STOPS = [
  { place: 'lobby', path: [[1.5, 6.2], [1.5, 5.4]], look: 62, tilt: -5, text: 'Welcome to Merica Inn & Suites in Wills Point, Texas. The front desk is on your left as you come in.' },
  { place: 'lobby', path: [[2.4, 4.6], [4.4, 4.1]], look: 213, tilt: -9, text: 'The lobby lounge has a fireplace, a TV and plenty of seats.' },
  { place: 'breakfast', path: [[1.6, 2.4], [0, -.6], [-.15, -2.7]], look: 4, tilt: -4, text: 'The breakfast room is straight ahead from the entrance. Hot breakfast is free, 6 AM to 9 AM.' },
  { place: 'hall', path: [[1, -.98], [6, -.98]], look: -90, tilt: -2, text: 'This hallway leads to the guest rooms. The elevator is at the other end.' },
  { place: 'queens', path: [[8.33, -.7], [8.33, .4], [8.35, 1.6], [8.75, 3]], look: 212, tilt: -12, text: 'This is the Double Queen. Two queen beds, and it sleeps 4.' },
  { place: 'queens', path: [[8.85, 4], [8.9, 5.1], [9.4, 7.6]], look: 42, tilt: -10, text: 'Across from the beds are a smart TV, a microwave, a mini fridge and a desk.' },
  { place: 'king', path: [[18, -.98], [19.8, -.8], [19.91, .4], [19.95, 1.6], [20.3, 3]], look: 212, tilt: -12, text: 'This is the Standard King. It sleeps 2 and has an armchair by the window.' },
  { place: 'king', path: [[20.45, 4.2], [20.5, 5.6], [21.2, 7.4]], look: 42, tilt: -10, text: 'Same smart TV, microwave, mini fridge and desk. Found your room? Book it right here.' }
];
