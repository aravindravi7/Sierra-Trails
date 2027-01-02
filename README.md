# Sierra Trails

The new website for Sierra Trails, a private pool villa at Parunthumpara, Kerala.

The project is at the prototype stage. The website so far has three pages:

| Page | What it does |
| --- | --- |
| `prototypes/index.html` | Home. The name stands behind the house and hills, and night falls over the pool as you scroll. Then the villa from above, a tour room by room, evenings, food, guests' words, the way there and free weekends. |
| `prototypes/book.html` | Booking. One giant sentence to finish, which prints as a ticket and goes to WhatsApp. The full calendar is below it. |
| `prototypes/kit.html` | The Weekend Kit. A real drone photo of the villa comes apart floor by floor, rooms light up beside their photos, and people arrive. |

Links can carry a choice from one page to the next: `book.html?in=2027-01-22&out=2027-01-24&adults=14&kids=2` opens the booking page with those dates and that group. Dates that are taken are ignored.

Six earlier designs are kept for reference. All pages use the same calendar, prices and facts.

| Page | Idea |
| --- | --- |
| `prototypes/drive.html` | A playable road painted like a Kerala lorry. Hold the pedal, blow the horn at the goats and arrive at the lit villa. |
| `prototypes/wall.html` | The whole site as one endless painted wall of photos to drag in any direction. |
| `prototypes/fly.html` | Scrolling flies down through the cloud over the real hills to the house, where the 3D model turns into the photograph. |
| `prototypes/film.html` | Scrolling plays the drone film of the last kilometre while a milestone counts down to zero. |
| `prototypes/day.html` | One day at the villa. Drag the sun to change the time in the valley. |
| `prototypes/map.html` | Fly around the real hills in 3D, a bed planner for groups and a board of coming weekends. |

The last four (`fly`, `film`, `day` and `map`) are frozen: they only get corrections to facts and prices.

## See the pages

They are plain HTML, CSS and JavaScript, with nothing to install. From this folder, start any static file server:

```bash
python3 -m http.server 8000
```

Then open <http://localhost:8000/prototypes/>.

`npm run stage` copies the website to `dist/site/` and each earlier design to `dist/prototypes/`, with only the files they need, ready to upload.

## Change facts and prices

- `prototypes/shared/villa.js` holds the group size, WhatsApp number and the direct price per night, one figure for Friday, Saturday and Sunday nights and one for the rest, with how many guests it covers and what each extra one adds.
- `prototypes/shared/spaces.js` holds the rooms, their photos and descriptions for the house tour and the Weekend Kit. The earlier designs use `rooms.js`.
- `prototypes/shared/enquiry.js` writes the WhatsApp message people send, from their name, dates, adults and kids.
- `prototypes/shared/snapshot.js` holds the booked dates the prototypes show. They are a copy of the Airbnb calendar on 2 January 2027 and don't update. Online, the live calendar takes their place.

## The menu

Every page shows dish names with a vegetarian, egg or meat mark, and no prices. The prototypes read them from `prototypes/shared/menu.csv`.

The finished site is meant to read a Google Sheet, so that changing a dish or a price needs no developer. `api/menu.js` is ready for that:

1. Make a Google Sheet with the columns `group`, `dish`, `details`, `kind` (veg, egg or meat), `price` and `show`. Type `no` under `show` to hide a dish for a while.
2. In the sheet, choose **File**, **Share**, **Publish to web**, pick the menu tab and **Comma-separated values**, and save the link as `MENU_SHEET_URL` in the hosting provider's settings.
3. To show prices, also set `MENU_SHOW_PRICES` to `yes`. Until then prices never leave the server.

The site picks up a change within a few minutes. If the sheet can't be read, guests see the saved copy instead of an empty menu.

## The pictures

Every picture on the three pages was chosen and finished as one set. [`photos/`](photos/README.md) has the list, with how each one is cropped, cleaned and coloured, and the tools to make them again. The originals stay outside this repository.

## The painted road

`prototypes/shared/road.js` runs the drive and `prototypes/shared/lorry.js` draws everything on it. The road rises and falls like the real track and the horizon is the real skyline, both from Copernicus DEM GLO-30. The villa is traced from the dusk photograph.

## The Weekend Kit's pictures

The pictures named `media/kit-*` belong to one drone photo from December 2026. Wherever that photo shows a surface, the kit uses the photo. Everything it can't show, such as the rooms, comes from a 3D model that was measured from 80 of the drone photos. `prototypes/shared/kit.js` lists the pictures and where each one sits. The model's source, how to make the pictures again and what is guesswork are in [`model/`](model/README.md).

## The 3D hills

`prototypes/shared/land.js` draws the land around the villa from five small files, `media/land-*.webp`, and the building list in `shared/houses.js`. They were made once from open data and only need remaking if the area should change:

- heights: Copernicus DEM GLO-30, 30 m apart
- colours: seven clear Sentinel-2 satellite photos from 2022 to 2026, blended, with the light added afterwards
- buildings and place names: Overture Maps, which includes OpenStreetMap

The line of the last kilometre is traced from the satellite photos. It lives at the top of `land.js`, in metres from the house. The pages credit these sources in their footers, which the licences ask for.

## Put it online with the live calendar

The site is ready for [Cloudflare Workers](https://developers.cloudflare.com/workers/), whose free plan is enough for it. `wrangler.jsonc` holds the settings and `worker/index.js` is the server.

1. **Put the site online.** In the Cloudflare dashboard open **Workers & Pages**, create an application from a Git repository and choose this one. Keep the suggested deploy command, `npx wrangler deploy`. From then on every push to the chosen branch updates the site.
2. **Copy the calendar link from Airbnb.** Open the listing's calendar, then **Availability**, then **Connect calendars**, and copy the export link.
3. **Save the link as a secret.** In Cloudflare open the new Worker, then **Settings**, then **Variables and Secrets**. Add one of the type **Secret**, called `CALENDAR_FEED_URLS`, paste the link and press **Deploy**. To add calendars from other sites, separate the links with a space.

**Never put that link in this repository, in a web page or in a chat.** The calendar behind it contains reservation links and parts of guests' phone numbers. The server passes on booked dates and nothing else.

### How it works

- Every ten minutes the server reads the calendar and keeps the newest copy.
- It writes that copy into each page on the way out, so the right dates are there from the first moment. `prototypes/shared/calendar.js` reads it. `/api/availability` gives the same answer on its own.
- If Airbnb can't be reached, the last copy serves for up to a day. After that the pages promise nothing: people pick the dates they would like, and their message asks whether those are free. A booked night can never look free.
- A tab that was left open starts again when someone returns to it and dates have changed.
- A direct booking has to be blocked in the Airbnb calendar by hand. The site then shows it too.

### Try it on your computer

Write a line `CALENDAR_FEED_URLS="…"` into a file called `.dev.vars`, which Git ignores, and run:

```bash
npx wrangler dev
```

`api/availability.js` does the same job for hosts that run functions in the style of Vercel, without keeping a copy.

## Tests

```bash
npm test
```

Needs Node 20 or later.
