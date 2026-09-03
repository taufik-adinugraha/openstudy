# ops — running pipelines here, publishing data there

The server serves static files. Pipelines run on your laptop. Nothing on the server
fetches or computes any more; it rebuilds pages only when new data arrives.

Why the split: pipelines need 13 GB of raw parquet and up to ~3.1 GB of memory each,
while the site needs 43 MB of JSON and none of the raw data. Keeping the two apart
means the server can be small, and a pipeline that misbehaves cannot take the demo
down with it.

## The loop

```sh
ops/pipeline run --plan air-quality fire-haze     # what would run, in what order
ops/pipeline run air-quality fire-haze            # one after another, never together
ops/data status air-quality fire-haze             # what the server would receive
ops/data push  air-quality fire-haze --yes        # send it, and rebuild what reads it
```

That last step matters more than it looks. Every page imports its JSON **at build
time**, so landing a file next to the source changes nothing a visitor can see. A push
therefore rebuilds and republishes the affected apps on the server, and reports it. A
push that said "success" while the site kept showing yesterday would be the worst
possible outcome, so `--no-rebuild` exists but says plainly what it is skipping.

`run` ends by printing the two `ops/data` commands for the cases that succeeded — a
case that failed is never offered for publishing, because half-written output is
worse than yesterday's.

## ops/pipeline

One pipeline at a time, enforced by a lock directory rather than a convention. A
second `start` is refused and names what is running; `--wait` queues behind it.

| command | |
|---|---|
| `start <name> [--wait] [--fg] [--mem 3G] -- <cmd...>` | run one thing |
| `run [--plan] [--keep-going] <case...>` | each case's own `make` target, in order |
| `status` · `history [n]` · `logs <name> [-f]` · `stop [name]` | |

Targets are detected per case, not assumed: `refresh` where the Makefile has one,
then `rebuild`, `rebuild-all`, `all`. All ten cases resolve today. Every target is
resolved before the first one runs, so a missing target is found in a second rather
than an hour into the batch.

Two backends. On Linux with systemd it uses a transient unit with a real cgroup
memory cap and systemd's own accounting. On macOS, which has neither cgroups nor
`flock`, it runs under `/usr/bin/time -l` and cannot cap memory — so it measures the
peak instead, which is the number a cap should come from anyway.

Every run appends to `ops/state/runs.tsv`: start, end, exit code, peak MB, cap MB.
That ledger is the point. Three pipelines were OOM-killed on the old server-side
setup, and every kill in the syslog read `constraint=CONSTRAINT_MEMCG` with
`oom_memcg` pointing at the unit itself — ~10 GB free while the unit died at a
`MemoryMax` typed in by hand. Two of them died at 3,129 MB and 3,128 MB, one MB
apart, which is a ceiling and not a leak. So a cap is now proposed from a measured
peak plus 25%, and a run whose known peak exceeds what the machine can spare says so
before starting rather than hours later.

The server carries `server` in `ops/state/ROLE` and refuses `start` outright.

## ops/data

Only two directories per case ever cross, and no source code:

- `web/src/data/` — imported at build time (`article.json` and friends)
- `web/public/data/` — served as files and fetched by the page

| command | |
|---|---|
| `status [case...]` | per-file sha256 comparison both ways |
| `push [case...] [--yes]` | plan unless `--yes`; backs up, transfers, verifies |
| `pull [case...]` | the server's JSON (43 MB) |
| `pull --raw [case...]` | the raw pipeline inputs (13 GB) |
| `restore <timestamp>` | put a backed-up set back |

`push` copies what it is about to overwrite into `ops/backups/<timestamp>` on the
server first, then verifies every file by sha256 after transfer — rsync exiting 0 is
not proof, and a partial write would otherwise be found by a visitor. `pull` backs up
what it replaces here, because this tree is not under version control and there is no
other undo.

`rsync --inplace` is not optional anywhere in here. Without it rsync writes a temp
file and renames, Astro's dev watcher fires on a path that no longer exists, throws
ENOENT, and serves an error overlay where the page should be.

## ops/gates

The site makes two promises about its numbers, and this counts both.

The first is pre-registration: every finding is gated by a check written down before the
analysis ran. The ten cases express a verdict six different ways, so this reader is
explicit about shape and **refuses to guess** — anything it cannot classify raises,
because a counter that silently skips what it does not understand is how the site came
to understate its own failure count.

The second is that **no figure is typed where the record already holds it**, so a number
in a chart and the same number in a sentence cannot drift. Nothing enforced that until
one had already drifted in public: trade-complexity's hero paired a 2023 dollar figure
with the 2024 partner count and labelled it 2023, because only one of the two was ever
updated by hand. The eleventh check compares page prose against each case's own records
and reports any figure that is a hand-typed rounding of a value already on disk.

| command | |
|---|---|
| `ops/gates` | the audit, per case and in total, typed figures included |
| `ops/gates typed` | just the typed-figure check, with file, line and record path |
| `ops/gates write` | write `openstudy/src/data/gates.json` for the pages to import |
| `ops/gates check` | exit non-zero on an unreadable record, a disagreeing tally, a typed figure, or a stale allowance |

It is tuned for **precision over recall**, deliberately: a gate that cries wolf gets
switched off, which is worse than no gate. Figures must carry three significant figures
before a match counts — trailing zeros do not count, which is what separates a real
measurement from a `100 m` grid or `1,000-odd` mills. Grid resolutions, coordinates,
DOIs, statutes, product names, citation page numbers and axis labels are excluded by
context. The handful of values quoted from other people's papers that still collide with
an unrelated record entry are listed one by one in `ALLOWED`, with the reason and a
nearby phrase rather than a line number; an allowance that stops matching is reported as
stale, so the list cannot quietly rot.

A figure the pipeline does not emit cannot be flagged, which makes this a to-do list as
well as a gate: when a pipeline starts recording something a page had to state by hand,
the check begins flagging that literal, which is exactly the reminder to delete it.

## ops/backup-gcs

Two things here are not recoverable from anywhere else, in this order:

**The repository history.** As of 2026-09-03 it lived on exactly two disks — the laptop
and the server — with no git remote on either, and the two histories had diverged. So
this uploads a `git bundle --all`: one file, ~31 MB, containing every commit and branch,
from which `git clone <file>` reconstructs the repo. It is verified with
`git bundle verify` before upload, because a corrupt bundle is worse than none — it looks
like a backup. `--repo-only` does just this part, in seconds, and is the single
highest-value thing in `ops/`.

**The fetched inputs**, about 14 GB under `cases/*/data/`, which `.gitignore` excludes.
Losing them costs days of re-fetching rather than any finding, with one exception:
`/standards/` records that EOG's VIIRS product went behind a subscriber wall in June
2026, so some of it may not be obtainable again on the same terms.

| command | |
|---|---|
| `--dry-run` | show what would transfer, move nothing — start here |
| *(no flag)* | bundle the repo, then copy repo + inputs + deposits |
| `--repo-only` | just the git bundle |
| `--verify` | compare local and remote without transferring |
| `--prune` | mirror deletions too, with a typed confirmation |

**Copy, not sync.** `rclone sync` deletes remote files whose local copy is gone, which
turns a backup script into an amplifier for the most likely accident: delete locally, run
the backup, lose the backup. Storage is pennies per GB and this is 14 GB; a deleted
backup is not recoverable at any price.

The bucket must be **private**. `.env` and `knowledge.db` are excluded, but the database
is still present in the git *history*, so the bundle contains it — fine for a private
bucket, not acceptable anywhere public. Rewrite the history before pushing this repo to a
public remote. Credentials are passed on the command line rather than written to
`rclone.conf`, so the key never lands in a second file on disk.

`ops/backup-r2` does the same job against Cloudflare R2 and has never run, its
credentials still being empty. If GCS is the one that gets credentials, delete the R2
script rather than maintaining two paths that both claim to be the backup.

## ops/stack

Generates `openstudy/src/data/stack.json` from the repository, so `/stack/` cannot claim
a library the code does not install or a data source no pipeline reads.

It checks **both directions**, which it did not always. Declared-but-no-source-found was
reported from the start. Used-but-undeclared was not, and that is the direction that
breaks a reader: **torch** was imported by four files across two cases and declared in no
`pyproject.toml` and no lockfile, so `uv sync` produced an environment that could not run
`pipeline/dl` at all — and `/stack/` left out the framework behind two of the ten
instruments. Four more followed once the check existed: numpy in two cases, shapely, and
pyproj, each imported while relying on another package to pull it in.

Two implementation notes, both learned the hard way:

- The source scan is **recursive**. A one-level `cases/*/pipeline/*.py` glob missed
  `pipeline/dl/` entirely, which is also why torch had no clickable file once declared —
  and the same one-level mistake once had this repo reporting that no pipeline used a GPU.
- Imports are read with **`ast`, not a regex**. A regex over source lines reported
  `equity`, `ingest`, `network` and `matrix` — sibling modules in the same directory — and
  once reported a package called `the`, having matched "from the record" inside a
  docstring. Sibling names are derived from the files present rather than kept in a
  hand-written exclusion list.

Several packages are declared **unpinned**, and the page says so rather than inventing a
floor: the versions actually in use are not recorded anywhere. `rice-security`'s DL run
now stamps `torch.__version__` into its own record, so the next run makes torch pinnable
from evidence instead of a guess.

## ops/readiness

"Could this run in daily operations?" is the question a ministry or an NGO actually asks,
and the site answered it nowhere — the gate tallies were on the page, but a reader had to
work out for themselves what four failed checks meant for deployment.

The answer is a **judgement, not a derived number**, and that is why it is not computed
from the gate counts: fire-haze's next-day ignition forecast is deployable while its
attribution is not, and both sit behind the same five gates. So it is written once in
`openstudy/src/data/cases.js`, beside the rest of the register, and distributed from
there — because each case is its own Astro app with its own root and cannot import the
register. Trying that broke all ten builds once. This follows `ops/glossary`: one source,
ten generated copies, `verify` failing on drift.

| command | |
|---|---|
| *(no flag)* | write `cases/<dir>/web/src/data/operational.json` for every case |
| `verify` | exit non-zero if a copy is missing or has drifted from the register |
| `show` | print the verdicts as a table, writing nothing |

The verdicts are a **closed set** — `deployable`, `deployable with limits`,
`feasibility only`, `blocked by inputs`, `unproven` — and an unrecognised one is a hard
error rather than a new category, so the vocabulary cannot quietly expand case by case.
Every segment also carries one shared sentence: all ten pipelines are batch backfills
today, so anything operational means rebuilding the ingest whatever the verdict says.

It renders in two places from the same field: a section on each plain page above "If you
want the detail", and a one-line verdict per case on `/work/`, so a buyer comparing ten
cases need not open ten pages.

## ops/serve-static

Twelve Astro dev servers cost 4,579 MB between them — a file watcher, a Vite graph and
a module cache each, for pages that are already fully static (`output: "static"`, no
adapter, every route prerendered). One nginx serving the built output costs **17 MB**.
That is the difference between needing a 16 GB box and a 4 GB one.

| command | |
|---|---|
| `manifest` | derive port, base path and directory for every app |
| `build [app...]` | `astro build`, one app at a time |
| `publish [app...]` | copy built output into the served tree |
| `install` | nginx, the generated config, and the first publish |
| `cutover` | stop the dev servers, start nginx |
| `verify` | fetch every port and base, and check the titles |
| `rollback` | dev servers back, nginx off |

Ports and base paths are preserved exactly — one nginx `server` block per original
port. A cheaper server that breaks every link people have already been sent is not
cheaper.

The built output is **copied** to `/srv/demo/<port>/<base>`, not symlinked. `/home/ubuntu`
is `drwxr-x---`, so nginx cannot traverse into a dist that lives there, and opening the
home directory to every local user is a worse trade than copying 54 MB. The copy also
means a rebuild cannot half-serve: the live site changes when the new output is
complete, not while Vite is still writing it.

`verify` checks the page title, not just the status code — Astro serves its own compile
errors as a 200 with an error page, so "it responded" is not "it works".

Rebuilding needs `node_modules` on the server, which is why they are still there. If
the box gets smaller than that is comfortable, build on the laptop and extend
`ops/data push` to ship `dist` instead of rebuilding remotely.

## ops/tls — domain, https, and a record that follows the IP

Run on the server. No Elastic IP is held, so the address changes on every stop and
start; a dynamic-DNS record is what makes that a non-event rather than a re-share.

```sh
ops/tls ddns fmv-demo <duckdns-token>   # free subdomain + a timer that keeps it current
ops/tls cert                            # certificate, then https on
ops/tls status                           # domain, record, expiry, both timers
```

`ddns` writes the token to `/etc/duckdns.env` at 0600, root-owned, and never passes it
in an argument list where `ps` would show it. A systemd timer updates the record 45s
after boot — the moment the address has just changed — and every five minutes after.

`cert` uses `certbot certonly --webroot`, **never the nginx plugin**: `ops/serve-static`
rewrites the site config and would erase anything the plugin added. The generator emits
the TLS block itself from the standard certificate paths, so regenerating the config is
safe and repeatable. Before asking Let's Encrypt for anything, `cert` writes a probe
file and fetches it over the public name — a failure there is a DNS or firewall problem,
and finding that out in one second beats finding it out in a rate-limited failure.

Ports: 80 and 443 only. 80 stays open because the ACME challenge needs it and because
everything on it redirects to https once a certificate exists.

## Slugs and one origin

Everything is served from a single origin, one slug per case — `/nightlights`,
`/forest`, `/haze` — which is what each app's Astro `base` already was. That is what
makes https possible: a certificate cannot be issued for a bare IP, and a page served
over https cannot call an API over http on another port.

So Provenance's API is proxied at `/knowledge/api`, same origin, and the pages address it
relatively. Nothing reaches for port 4330 any more, which is what made closing every
port except 22, 80 and 443 safe.

## Environment

`DEMO_HOST`, `DEMO_KEY`, `DEMO_REMOTE_ROOT` override the server coordinates.
`PIPELINE_CPU` (default `200%`) and `--mem` bound a run on the systemd backend.
