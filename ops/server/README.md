# The parts of this deployment that were only ever on the box

Everything here was live configuration on the AWS instance and existed nowhere else. A
`git clone` plus `ops/serve-static` reproduced the *sites* and none of this, so a rebuilt
or migrated host came up missing the settings several fixes depend on — silently, because
nginx serves fine without a cache header and systemd starts fine without a memory cap.

Captured 2026-09-05, ahead of a planned move to IDcloudhost. These are copies for
reference and for rebuilding; the live files remain the ones under `/etc`. If you change
one on the box, copy it back here in the same session or this drifts and becomes a lie.

## What is here, and what each one carries that matters

**`nginx-demo-lab.conf`** → `/etc/nginx/sites-available/demo-lab`

- TLS for `openstudy.id`, `www` and `provenance.openstudy.id`
- the reverse proxies for all twelve apps
- `Cache-Control: no-cache` on `/assistant.js` and on the HTML location. Without it the
  browser falls back to heuristic freshness and never re-fetches: three published changes
  to the assistant's type looked identical in the author's browser and cost most of an
  afternoon before anyone checked the response header.
- `proxy_read_timeout 180s` / `proxy_send_timeout 180s` on `/assistant/api/`, because a
  Claude answer over a long article prompt takes about thirty seconds and the default
  sixty is not comfortably above that.
- `access_log off` for the same location, which is why an unlock URL carrying the author
  key never reaches the log.
- `allow 127.0.0.1; deny all;` on the provenance `/api/` block, added 2026-09-05. That
  API is unauthenticated and includes source deletion, SQL and embedding spend. **A host
  rebuilt without this line reopens it to the internet**, and scanners were already
  enumerating `/api/.env` and `/api/.git/config` against this host.

**`demo-assistant.service`** → `/etc/systemd/system/demo-assistant.service`
**`demo-assistant.service.d-claude.conf`** → `/etc/systemd/system/demo-assistant.service.d/claude.conf`

- `MemoryMax=1200M`. Sized from a recorded peak, not guessed: three earlier OOM kills on
  this box were all `CONSTRAINT_MEMCG`, units hitting hand-typed caps below their real
  working set while ~10 GB was free.
- a `PATH` including `~/.npm-global/bin`, **without which the spawned `claude` binary is
  not found by the service** and every answer silently falls back to the free tier.

- `--no-access-log`. Without it uvicorn writes every caller's address and the time into the
  system log, where a question in the question log could be matched to it.

**`journald-two-weeks.conf`** → `/etc/systemd/journald.conf.d/two-weeks.conf`
**`journal-tmpfiles.conf`** → `/etc/tmpfiles.d/journal-two-weeks.conf`
**`logrotate-syslog`** → `/etc/logrotate.d/syslog-two-weeks`

- The system log and its text copy are kept two weeks. `/rights/` tells readers how long
  addresses are kept, so a new host needs these before it serves the site.

**`demo-knowledge-api.service`** → `/etc/systemd/system/demo-knowledge-api.service`

- uvicorn on 127.0.0.1:4330 behind the nginx block above. Note it binds `0.0.0.0` in
  practice, so the only thing keeping port 4330 off the internet is the cloud firewall —
  which is a provider-specific setting and does **not** travel with these files.

## Moving to a new host

The files are portable; four things in them are not.

1. **Paths.** Everything assumes `/home/ubuntu/demo-lab` and `/srv/demo/web`. `ops/serve-static`
   hardcodes the first, so either keep the layout or change both together.
2. **Certificates.** `ssl_certificate` points into `/etc/letsencrypt/live/openstudy.id/`.
   Re-run certbot on the new host *after* DNS moves, not before, or the challenge fails.
3. **The firewall.** The AWS security group closes port 4330 and everything except 80/443.
   IDcloudhost's equivalent has to be set up deliberately; nothing in these files does it.
4. **DNS.** `provenance.openstudy.id` is an A record pointing at the same box as
   `openstudy.id`, which is a known deferral rather than a mistake — provenance is meant to
   get its own host eventually and `ops/serve-static` already has a branch for that.

After copying: `sudo nginx -t` before reloading, and `systemctl daemon-reload` before
restarting the units. Then check the two things that fail quietly — that `/assistant.js`
comes back with `Cache-Control: no-cache`, and that `provenance.openstudy.id/api/library`
returns **403** from outside and 200 from the box.
