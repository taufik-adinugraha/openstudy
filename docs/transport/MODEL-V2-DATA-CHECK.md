# Transport: can the model reach stations by ojek and use the buses outside Jakarta? A data check (brief, 1 December 2026)

## Why

The transport study's time and cost model failed both its checks against BPS's commuter survey. Its two main limits:
- **No ride to the station.** A commuter reaches a stop only on foot (within 1.5 km). There is no ojek, motorbike or
  angkot ride to the station, so for 61% of trips the model finds no bus or train.
- **TransJakarta is the only bus.** The only bus timetable is TransJakarta's, so the cities' and regencies' own buses
  around Jakarta and angkot are missing.

The owner asked whether the model can include an ojek ride to the station and the buses and angkot of Bodetabek. On
1 December 2026 the owner chose to check the data first, before any change.

This is a check of what exists and how good it is. It changes nothing in the model, the records, the pages or the
video.

## Read first

Paths are relative to `~/Documents/MyWork/Demo/demo-lab`.
- **The plan:** `cases/transport/spec/plan-2026-10.md`. Read T-5, T-6, W-4 and W-5, the model's rules, and what is fixed.
- **The model's code and inputs:** `cases/transport/pipeline/` (find the time and cost model and its access rule) and
  `cases/transport/data/`.
- **The page's statements of the limits:** `cases/transport/web/src/pages/index.astro` and `article.astro`, under
  "limits" and the time and cost chapters.
- **The research notes:** `docs/transport/research/*.md`. Follow their format and quoting style.

## Find

1. **Buses outside Jakarta.** For each service:
   - whether its routes and stops exist as data (GTFS, an operator's own list, OpenStreetMap route relations), with
     dates and licences;
   - whether frequencies or timetables are published.

   Cover the cities' and regencies' own bus services in Bogor, Depok, Tangerang, South Tangerang and Bekasi (the
   transport ministry's buy-the-service buses such as Biskita Trans Pakuan, and the cities' own), and
   TransJabodetabek or JR Connexion if relevant.
2. **Angkot.** How completely OpenStreetMap maps angkot routes in each of the 13 cities and regencies: count the route
   relations (route=share_taxi, minibus or bus, with angkot naming), their tagging, and their dates. Is any official
   route list published, by a Dishub or the ministry? Are frequencies or headways known anywhere, or would they be
   assumptions?
3. **Ojek to the station.** The regulated online-ojek fare for Jabodetabek (the transport ministry's decree in force,
   with its number, date and per-km and minimum fares). Any published wait or pickup times. Any record of how far
   riders take an ojek to a station. JICA's JUTPI 2 figures, already in the records, are one.
4. **What the model would need.** In plain words, for each addition: the inputs, the assumptions that would have to
   be chosen (an angkot wait, the longest ojek ride, the ojek wait), and the effort. Say which additions the data
   supports well, poorly, or not at all.

## Rules

- Every fact is quoted exactly from a saved copy. Save sources under
  `cases/transport/data/research-2026-12-01/model-v2/` with a `manifest.json` (URL, fetch time, sha256, size).
- Check every quote against its saved copy by script.
- For OpenStreetMap counts, save the Overpass query and its result file. Use the public Overpass API politely: one
  query at a time, small areas, with a timeout.
- Never use antaranews.com or Antara wire copy republished elsewhere.
- No logins or forms. Download nothing large. Mark anything unverified as UNVERIFIED.
- Do not edit the model, the records, the pages or the video. No commits.

## Write

Write `docs/transport/research/model-v2-data-2026-12-01.md`:
- (a) a plain verdict in 3–5 sentences: can the model include an ojek ride to the station and the buses and angkot of
  Bodetabek, on data that exists, and how much would rest on assumptions?
- (b) the findings, each with its quote, source and date;
- (c) a sketch of the amendment the owner would approve: what changes, what stays fixed, and which choices must be
  made before any rerun.

Reply with (a), the key counts, and (c).
