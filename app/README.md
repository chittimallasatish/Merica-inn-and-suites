# Merica Inn app (iPhone and Android)

One app for guests and hotel staff. Guests book, look up rooms, use their Merica Rewards card and codes, and read the stay guide. Staff open **More, Staff sign-in** for reward codes, members, stays, room status and repairs.

Built with [Capacitor](https://capacitorjs.com): the screens are in `src/` (plain JavaScript, Vite) and run inside a native iPhone (`ios/`) and Android (`android/`) app.

No guest data, passwords or server addresses other than the public website belong in this folder. The repository is public.

## What it needs on the website

The app talks to the hotel's own website. Two files must be added there. They change nothing that already exists:

| File here | Goes to |
| --- | --- |
| `server/api/app.php` | `public_html/api/app.php` |
| `server/pms-api/app.php` | `public_html/pms/api/app.php` |

Booking opens the Cloudbeds page, which shows the price and takes payment. Room status is kept in our PMS and is not sent to Cloudbeds.

## Build

Needs Node 24. Android: JDK 21 and the Android SDK. iPhone: a Mac with Xcode 27 or newer.

```
npm ci
npm test                 # dates, offers, booking links
npm run sync             # build the screens and copy them into both apps
cd android && ./gradlew assembleDebug
npx cap open ios         # then Run in Xcode
```

- `.env` sets the website address. To try a test copy, put `VITE_API_BASE=https://...` in `.env.local` (not committed).
- Browser preview, served from the website's own address: `npx vite build --mode web --outDir dist-web`, then put `dist-web` at `/app/`.
- Icons: change the images in `resources/`, then run `npx @capacitor/assets generate`.

## Test

`test/serve.sh <backend copy>` starts a throwaway copy of the website code (the backend is not in this repository). `node test/e2e.cjs <folder printed by serve.sh> <screenshot folder>` then walks through every guest and staff screen at phone size. GitHub runs the unit tests and compiles both apps on every pull request.

## Before the stores

1. The new website with rewards must be live, with both files above on it, and `api/dev-outbox.php` must not be there.
2. Apple Developer and Google Play Console accounts in the hotel's name.
3. A privacy page and a web page that explains how to delete an account.
4. Signing keys. Keep them out of this repository.
