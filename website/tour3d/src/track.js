// Analytics hooks. Every tour event goes through here. Nothing personal is sent: no dates, names or contact details.
//   tour_start       { mode: walk | guided | pictures }
//   tour_room_view   { room }                      once per room per visit, in 3D, pictures or guided
//   tour_book_open   { room, source }              the booking panel was opened
//   tour_book_click  { room, source, has_dates }   the guest continued to Cloudbeds
//   tour_call_click  { source }
//   tour_hall_click  { action: book | enquire }
//   tour_spot_open   { spot }
//   tour_guided_done {}
//   tour_exit        { seconds, rooms_seen }
// Google Analytics (gtag) and Tag Manager (dataLayer) pick these up as soon as either is on the site.
export function track(name, data = {}) {
  try {
    if (typeof window.gtag === 'function') window.gtag('event', name, { ...data, transport_type: 'beacon' });
    else (window.dataLayer = window.dataLayer || []).push({ event: name, ...data });
    dispatchEvent(new CustomEvent('merica-tour', { detail: { event: name, ...data } }));
  } catch (e) { /* tracking must never get in the way of a booking */ }
}
