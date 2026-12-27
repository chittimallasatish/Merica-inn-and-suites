// What the app says about the hotel. No prices: Cloudbeds shows the live price and takes the payment.
export const PHONE = { href: 'tel:+19038737500', text: '(903) 873-7500' };
export const EMAIL = 'contact@mericainnandsuites.com';
export const ADDRESS = '3135 Goodnight Blvd, Wills Point, TX 75169';
export const SITE = 'https://mericainnandsuites.com';
const CLOUDBEDS = 'https://us2.cloudbeds.com/reservation/iDyq65';
export const maps = q => 'https://www.google.com/maps/dir/?api=1&destination=' + encodeURIComponent(q);

const EVERY = ['Microwave and mini fridge', 'Smart TV', 'Free Wi-Fi', 'Free hot breakfast'];
export const ROOMS = [
  { id: 'king', rid: '173363917291722', name: 'Standard King', beds: '1 king bed', sleeps: 2, photo: 'king', text: 'For one guest or a couple. A king bed, a desk with a chair, and an armchair by the window.', has: EVERY },
  { id: 'queens', rid: '173671383400659', name: 'Double Queen', beds: '2 queen beds', sleeps: 4, photo: 'queens', text: 'Two queen beds, with space for a family or a group of friends.', has: EVERY },
  { id: 'suite', rid: '173659767664769', name: 'King Suite with sofa bed', beds: '1 king bed and a sofa bed', sleeps: 3, photo: 'suite', text: 'For families and business stays. A king bed and a pull-out couch.', has: ['Sofa bed', ...EVERY] },
  { id: 'king-shower', rid: '173638737842402', access: true, name: 'Standard King, walk-in shower', beds: '1 king bed', sleeps: 2, photo: 'king', like: 'Standard King', text: 'An accessible king room with a walk-in shower and grab bars.', has: ['Walk-in shower with grab bars', ...EVERY] },
  { id: 'queens-access', rid: '173659916816605', access: true, name: 'Double Queen, accessible', beds: '2 queen beds', sleeps: 4, photo: 'queens', like: 'Double Queen', text: 'An accessible room with two queen beds.', has: EVERY },
  { id: 'queens-shower', rid: '173669109579960', access: true, name: 'Double Queen, walk-in shower', beds: '2 queen beds', sleeps: 4, photo: 'queens', like: 'Double Queen', text: 'An accessible room with two queen beds and a walk-in shower.', has: ['Walk-in shower', ...EVERY] },
  { id: 'suite-access', rid: '173669060075668', access: true, name: 'King Suite, accessible', beds: '1 king bed and a sofa bed', sleeps: 3, photo: 'suite', like: 'King Suite', text: 'An accessible suite with a sofa bed, a walk-in shower and grab bars.', has: ['Walk-in shower with grab bars', 'Sofa bed', ...EVERY] },
  { id: 'suite-wheelchair', rid: '173670731128980', access: true, name: 'King Suite, wheelchair accessible', beds: '1 king bed and a sofa bed', sleeps: 3, photo: 'suite', like: 'King Suite', text: 'A wheelchair-accessible suite with a sofa bed and a tub with shower.', has: ['Tub with shower', 'Sofa bed', ...EVERY] }
];
export function bookingUrl(room, trip = {}) {
  const q = new URLSearchParams();
  if (room) q.set('rid', room.rid);
  if (trip.checkin && trip.checkout) { q.set('checkin', trip.checkin); q.set('checkout', trip.checkout); q.set('adults', trip.adults || 2); q.set('kids', trip.kids || 0); }
  const s = q.toString();
  return CLOUDBEDS + (s && '?' + s);
}

export const GUIDE = [
  ['Breakfast', d => `Free hot breakfast, ${d.breakfast}. Leaving before 6 AM? Ask the front desk for a grab-and-go breakfast.`],
  ['Check-in and check-out', () => 'Check-in is from 3 PM and check-out is at 12 PM. Late check-out until 2:30 PM is $25, when available. Rewards members who book direct can stay until 1 PM free, when available.'],
  ['Wi-Fi', () => 'Free in every room. Choose the network named “Merica inn & suites”.'],
  ['Shower', () => 'To turn the shower on, pull down on the end of the tub faucet.'],
  ['Pool and fitness center', () => 'The outdoor pool is open 9 AM to 10 PM. The fitness center is open 24 hours.'],
  ['Parking and charging', () => 'Free parking, with room for trucks and boat trailers. EV and boat charging are free. Ask the front desk where to plug in.'],
  ['Laundry', () => 'There is a guest laundry in the hotel.'],
  ['Pets', () => 'Up to 2 dogs, 80 lb each at most, for $25 per pet per night. Ask us first about cats and other pets.'],
  ['Smoke-free hotel', () => 'No smoking or vaping indoors. There is a $250 cleaning fee.'],
  ['Meetings', () => 'The conference hall holds up to 50 guests, with a projector and a large smart TV. Call us to book it.']
];
export const EAT = [
  ["Roth's Seafood & Steakhouse", 'Seafood and steak', '1309 W South Commerce St, Wills Point, TX 75169', '(903) 873-8110'],
  ['Enlaces Restaurant Tex Mex', 'Mexican', '21891 Goodnight Blvd, Ste 100, Wills Point, TX 75169', '(903) 460-4300'],
  ['The Ball Joint', 'Burgers and American', '505 N 4th St, Wills Point, TX 75169', '(903) 560-8214'],
  ["Milano's Pizza", 'Italian and pizza', '578 N 4th St, Wills Point, TX 75169', '(903) 873-8005'],
  ['Four Winds Steakhouse', 'Steak', '21191 FM 47, Wills Point, TX 75169', ''],
  ["Nana & Papa's Bluebird Café", 'Homestyle diner', '204 W North Commerce St, Wills Point, TX 75169', '']
];
export const SEE = [
  ['Canton First Monday Trade Days', 'Thursday to Sunday before the first Monday of the month, about 17 minutes away', 'First Monday Trade Days, Canton, TX'],
  ['Lake Tawakoni State Park', 'Fishing, hiking and swimming, about 16 minutes away', 'Lake Tawakoni State Park, Wills Point, TX'],
  ['Heritage Park Museum of East Texas', 'Restored historic buildings in Edgewood', '103 Elm St, Edgewood, TX'],
  ['East Texas Zoo & Gator Park', 'Alligators and exotic animals in Grand Saline', '9515 FM 1255, Grand Saline, TX']
];
