// The /tour page. The room list is plain HTML with working Cloudbeds links, so it needs no JavaScript and no 3D.
import { readFileSync } from 'node:fs';
import { ROOMS, HALL, PHONE, EMAIL, bookingUrl } from './data.js';
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;');
const set = p => `${p.replace('-800', '-480')} 480w, ${p} 800w`;

const roomCard = r => `<article class="tr-card" id="room-${r.id}">
<img src="${r.photo}" srcset="${set(r.photo)}" sizes="(max-width:760px) 100vw, 380px" width="800" height="513" loading="lazy" decoding="async" alt="${esc(r.like || r.name)} at Merica Inn &amp; Suites">
<div class="tr-body"><h3>${esc(r.name)}</h3>
<p class="tr-facts">${esc(r.beds)}, sleeps ${r.sleeps}</p>
<p>${esc(r.text)}${r.like ? ` <span class="tr-note">Photo shows the ${esc(r.like)}.</span>` : ''}</p>
<ul>${r.has.map(x => `<li>${esc(x)}</li>`).join('')}</ul>
<div class="tr-actions"><a class="btn-red" href="${esc(bookingUrl(r))}" data-book="${r.id}" target="_blank" rel="noopener">Book This Room<span class="sr-only">: ${esc(r.name)}</span></a>${r.scene ? `<button type="button" class="tr-link" data-tour="${r.scene}">See it in 3D<span class="sr-only">: ${esc(r.name)}</span></button>` : ''}</div></div>
</article>`;

export function page({ js, css, stills, dev }) {
  const main = `<section class="tr-top"><div class="container">
<div class="tr-lead"><h1>Walk through the hotel, then book your room</h1>
<p>Step into the lobby, open the door to a Standard King or a Double Queen, and book from inside the room.</p>
<div class="tr-actions"><button type="button" class="btn-red" data-tour="walk">Start the 3D tour</button><button type="button" class="btn-navy" data-tour="guided">Show me around</button><a class="tr-link" href="#rooms">Go to the room list</a></div>
<p class="tr-save"><strong>Book Direct &amp; Save.</strong> Prefer to call? <a href="${PHONE.href}" data-call="page">${PHONE.text}</a></p>
<noscript><p>The 3D tour needs JavaScript. Every room can be booked from the list below.</p></noscript></div>
<img class="tr-pic" src="/img/tour-stop-4.webp?v=${stills}" width="960" height="540" alt="A drawing of the Standard King room from the 3D tour: a king bed, an armchair and a window" fetchpriority="high">
</div></section>
<section id="rooms" tabindex="-1"><div class="container"><h2 class="section-title">All rooms</h2>
<p class="tr-intro">Every room type we have, including the ones that are not in the 3D tour yet. The booking page shows the live price and availability, and it opens in a new tab.</p>
<div class="tr-grid">${ROOMS.map(roomCard).join('\n')}</div></div></section>
<section id="conference-hall"><div class="container"><article class="tr-card tr-wide"><img src="${HALL.photo}" srcset="${set(HALL.photo)}" sizes="(max-width:760px) 100vw, 560px" width="800" height="513" loading="lazy" decoding="async" alt="Conference hall at Merica Inn &amp; Suites">
<div class="tr-body"><h2>${esc(HALL.name)}</h2><p class="tr-facts">Up to 50 guests</p><p>${esc(HALL.text)}</p><ul>${HALL.has.map(x => `<li>${esc(x)}</li>`).join('')}</ul>
<div class="tr-actions"><a class="btn-red" href="${esc(bookingUrl(HALL))}" data-hall="book" target="_blank" rel="noopener">Book the Hall</a><a class="tr-link" href="mailto:${EMAIL}?subject=Conference%20hall%20enquiry" data-hall="enquire">Enquire by email</a><a class="tr-link" href="${PHONE.href}" data-call="hall">Call ${PHONE.text}</a></div></div></article></div></section>`;
  const parts = {
    HEAD: `<link rel="stylesheet" href="/assets/tour.css?v=${css}">`, MAIN: main,
    END: `<script type="module" src="/assets/tour.js?v=${js}"></script>\n`,
    DEV: dev ? '<div id="env-bar" style="position:fixed;left:0;right:0;bottom:0;z-index:9999;background:#111;color:#fff;font:600 13px/1.4 system-ui,sans-serif;text-align:center;padding:6px 10px">Development site: work in progress, not the real hotel website</div>' : ''
  };
  return readFileSync(new URL('./shell.html', import.meta.url), 'utf8').replace(/\{\{(\w+)\}\}/g, (m, k) => parts[k]);
}
