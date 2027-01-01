# Dyip

A free 3D jeepney driving game that runs in the browser on Android, iPhone, tablets and laptops.

## Run it

The game is plain files with no build step. It needs a web server, because browsers block modules opened from disk.

    cd dyip-jeepney-driving-simulator-game
    python3 -m http.server 8000

Open http://localhost:8000.

## Put it online for free

The easiest way is GitHub Pages: **Settings > Pages > Deploy from a branch > main, / (root) > Save**. Full steps are in `SETUP-ONLINE-SAVES.md`. Any other static host works too.
You can leave out `tools/` and `models/*.glb`. They are only used to build the assets.

For accounts and online saves, follow `SETUP-ONLINE-SAVES.md`.

## How it works

| Part | File |
| --- | --- |
| Start-up, loading, saves, quality tiers | `js/main.js` |
| Main menu (the driver's seat) | `js/cab.js`, images in `img/` |
| Story scenes (going home, sleep, meals, side jobs) | `js/scenes.js` |
| Intro film | `js/film.js` |
| Driving, traffic, passengers, fares, events | `js/game.js` |
| Time of day and weather | `js/weather.js` |
| City: roads, buildings, terrain, sky | `js/world.js`, `js/facade.js` |
| Traffic, eateries, gas stations, LRT stations, signs | `js/street.js`, `models/street.json` (`street_lo.json` on phones) |
| Jeepney paint | `js/livery.js` |
| People | `js/people.js`, `models/people.json` |
| Garage scene | `js/hub.js` |
| Buttons, cards, shop, tutorial | `js/ui.js` |
| Routes, prices, characters, events, shop items | `js/data.js` |
| English translation | `js/lang.js` |
| Accounts and online saves | `js/cloud.js`, `js/config.js`, `supabase.sql` |
| Sound effects, radio, voices | `js/audio.js`, `audio/` |

The engine is three.js. Models were built in Blender with the scripts in `tools/`.

## The routes

`tools/build_map.py` takes the streets each jeepney line uses, traces them on OpenStreetMap, and saves the roads,
building outlines, stops, rail lines, water and hills around them at real scale.

| Route | Main streets | Checked against |
| --- | --- | --- |
| UP Ikot | Osmeña, Guerrero, Laurel, A. Roces, Magsaysay, C.P. Garcia, Quirino | LTFRB/Sakay stop list |
| Cubao - Quiapo | Aurora, E. Rodriguez, España, Quezon Blvd | LTFRB/Sakay stop list |
| Baclaran - Divisoria | F.B. Harrison, A. Mabini, Kalaw, Padre Burgos, Binondo | LTFRB/Sakay stop list |
| Cebu 04L | Lahug, Gorordo, Ayala, SM City, IT Park, Salinas | Commuter guides |
| Baguio Plaza - Mines View | Session, Leonard Wood, Wright Park, Mines View | Commuter guides |
| Davao Matina - Agdao | MacArthur Hwy, Bankerohan, C.M. Recto, J.P. Laurel | Commuter guides |

Known differences from real life:

- Baclaran to Divisoria crosses the Binondo-Intramuros Bridge. The official line uses Jones Bridge.
- Shopfronts fill gaps where OpenStreetMap has no building. Shops, traffic and people are made up.

## On the road

- Traffic thins and thickens with the hour and the street. Some stretches are empty.
- People wave you down between stops. Pull over beside them to pick them up.
- Gas stations sell diesel. Karinderya, fast food and street carts restore energy.
- Press the brake again while stopped to reverse.
- LRT-1, LRT-2 and MRT-3 lines, bridges and skyways come from OpenStreetMap. Station buildings are simplified.
- Enforcers stand at some crossings. Police checkpoints, usually at night, want 20 km/h or less.
- The clock runs while you drive: dawn, day, dusk, night, midnight. Weather changes by itself, or pick one in the Drive menu.
- The radio is off until the player picks a station.

## Prices

All in `js/data.js`. Fare is P14 for the first 4 km and P2 per km after, with 20% off for students, seniors and PWD
(national rate since September 28, 2026). Diesel is P76 a liter (Metro Manila, late December 2026).
Change `DIESEL` and the fare rule there when prices move.

## Licences

- Roads and buildings: © OpenStreetMap contributors, ODbL. Keep this credit visible.
- Terrain: AWS Terrain Tiles.
- Stops: LTFRB data through sakayph/gtfs.
- Street materials and skies: Poly Haven, CC0.
- People: MakeHuman base mesh, CC0.
- Tagalog voices: Meta MMS-TTS, **CC BY-NC 4.0. You may not sell the game or run ads while these voices are in it.**
- Sound effects: FSD50K / Freesound recordings, all CC0. Full list in `audio/CREDITS.txt`.
- Lettering: Barlow, OFL. Engine: three.js, MIT.

## Install and offline play

The game can be installed from the browser and then works offline (`manifest.webmanifest`, `sw.js`). After changing anything in `audio`, `data`, `img`, `lib`, `models` or `tex`, run `python3 tools/build_sw.py` so installed copies get the new files.
