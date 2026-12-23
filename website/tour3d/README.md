# 3D tour and booking page (`/tour`)

Plain Three.js page for the hotel website. Guests walk the lobby and rooms, then continue to Cloudbeds to book. No payment, prices or availability here.

- `src/data.js`: rooms, Cloudbeds links, information points, guided-tour stops. Start here to change text.
- `src/world.js`: the 3D lobby, hallway and rooms. Walls, doors, windows and ceiling heights follow the architectural drawings; furniture follows the photos.
- `src/engine.js`: walking, looking, doors, guided flight. Loaded only when a guest starts the tour.
- `src/tour.js`: menus, map, booking panel, picture version for slow phones.
- `src/track.js`: every analytics event, listed at the top of the file.
- `src/shell.html`: header, footer and styles copied from the website's rooms page.

`npm install`, then `npm run build` writes `dist/` (add `-- --dev` for the development banner). `npm run stills` remakes the pictures after a scene change; build again afterwards. `npm test` runs the checks (needs Playwright). Upload the contents of `dist/` to the site's `public_html`.
