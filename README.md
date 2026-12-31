# Sierra Trails

The new website for Sierra Trails, a private pool villa at Parunthumpara, Kerala.

The project is at the prototype stage. There are four different home pages to choose from. All four use the same calendar, prices and facts.

| Page | Idea |
| --- | --- |
| `prototypes/fly.html` | Scrolling flies down through the cloud over the real hills to the house, where the 3D model turns into the photograph. |
| `prototypes/film.html` | Scrolling plays the drone film of the last kilometre while a milestone counts down to zero. |
| `prototypes/day.html` | One day at the villa. Drag the sun to change the time in the valley. |
| `prototypes/map.html` | Fly around the real hills in 3D, a bed planner for groups and a board of coming weekends. |

## See the prototypes

They are plain HTML, CSS and JavaScript, with nothing to install. From this folder, start any static file server:

```bash
python3 -m http.server 8000
```

Then open <http://localhost:8000/prototypes/fly.html>.

`npm run stage` copies each prototype to `dist/prototypes/`, with only the files it needs, ready to upload.

## Change facts and prices

- `prototypes/shared/villa.js` holds the group size, WhatsApp number and the direct price per night, one figure for Friday, Saturday and Sunday nights and one for the rest. **Both figures are samples** until the real rates are set.
- `prototypes/shared/rooms.js` holds the rooms, their photos and descriptions for the house tour.
- `prototypes/shared/enquiry.js` writes the WhatsApp message people send, from their name, dates, adults and kids.
- `prototypes/shared/snapshot.js` holds the booked dates the prototypes show. They are a copy of the Airbnb calendar on 1 January 2027 and don't update.

## The 3D hills

`prototypes/shared/land.js` draws the land around the villa from five small files, `media/land-*.webp`, and the building list in `shared/houses.js`. They were made once from open data and only need remaking if the area should change:

- heights: Copernicus DEM GLO-30, 30 m apart
- colours: seven clear Sentinel-2 satellite photos from 2022 to 2026, blended, with the light added afterwards
- buildings and place names: Overture Maps, which includes OpenStreetMap

The line of the last kilometre is traced from the satellite photos. It lives at the top of `land.js`, in metres from the house. The pages credit these sources in their footers, which the licences ask for.

## Live availability

`api/availability.js` reads the Airbnb calendar and returns booked dates only. It is ready but not connected yet:

1. In Airbnb, open the listing's calendar, then **Availability**, then **Connect calendars**, and copy the export link.
2. Save the link as `CALENDAR_FEED_URLS` in the hosting provider's private settings. To add calendars from other sites, separate the links with a space.

**Never put that link in this repository or in a web page.** The calendar behind it contains reservation links and parts of guests' phone numbers.

If a calendar can't be read, the endpoint answers with an error and no dates, so a booked night can never look free. The function is written for Vercel. Another host may need a small wrapper around `GET`.

## Tests

```bash
npm test
```

Needs Node 20 or later.
