# Transport: is public transport winning in Greater Jakarta?

**Status:** pre-registered on 20 October 2026; every check run. The time and cost models ran four times (the fourth on 4 December 2026) and failed T-5 and T-6 each time.

**Where things are:**
- **Plan:** `docs/proposal-transport.md`.
- **Research behind it:** `docs/transport/research/`.
- **Decisions, measurements and checks:** `spec/plan-2026-10.md`, fixed before any data was fetched. A change after
  that is a dated amendment at the end of that file.

**What carries over:** the access study at `cases/transit-equity` (/transit/) becomes this case's access chapter, and
/transit/ forwards here. Its routing model and hand-encoded rail timetable are reused, updated to September 2026.

**Data rules:**
- Raw data lives in `data/` and is never in git.
- Files published without a licence (the TransJakarta GTFS, Satu Data Jakarta) are computed from and credited, never
  republished.
