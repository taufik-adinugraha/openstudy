"""After the VM steps: the kept tables to the backup bucket, checked, then the restored archive deleted (spec
"Operations: data, once", "What goes where").

    python3 -I pipeline/revamp_upload.py [--model] [--delete-restored-archive]

To gs://<GCS_BUCKET>/cases/global-narrative/data/revamp-2026-10/: the kept tables (articles, country counts, totals,
the file record and the day records), the extended event record and its daily totals, the country-file tables, the
timing record, the pull's state, the master-list table, and data/revamp/unread/ as it is (the bucket is private; no
one reads it there either). With --model: the model's records and scores. The service account can create objects but
not replace them, so a file that changed after an earlier upload fails loudly instead of being overwritten. Every
uploaded file is then checked against the bucket by size and MD5 (rclone check --one-way). Only after a clean check,
--delete-restored-archive removes data/old_archive/ (the bucket keeps the original).
"""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import revamp_common as rc  # noqa: E402
import revamp_archive as ra  # noqa: E402

RUN_PATHS = ("gkg/articles", "gkg/counts", "gkg/totals", "gkg/files", "gkg/days", "gkg/pull_state.json",
             "gkg/unpulled_days.json", "events", "wikifiles", "unread", "timing.json", "timing_structure.json",
             "pull_list.json", "gdelt/masterlists.parquet", "gdelt/masterlists.json", "gdelt/manifest.json",
             "inputs")
MODEL_PATHS = ("model/part_a.json", "model/part_b.json", "unread")


def main() -> int:
    rc.setup_log("upload")
    rcl, bucket = ra.rclone_args()
    dest = f":gcs:{bucket}/{rc.BUCKET_NEW}"
    paths = MODEL_PATHS if "--model" in sys.argv else RUN_PATHS
    failed = []
    for rel in paths:
        src = rc.OUT / rel
        if not src.exists():
            continue
        if src.is_dir():
            cmd = rcl + ["copy", str(src), f"{dest}/{rel}", "--checksum", "--transfers", "4"]
            chk = rcl + ["check", str(src), f"{dest}/{rel}", "--one-way"]
        else:
            cmd = rcl + ["copyto", str(src), f"{dest}/{rel}", "--checksum"]
            chk = rcl + ["check", str(src.parent), f"{dest}/{Path(rel).parent}", "--one-way", "--include",
                         src.name]
        r1 = subprocess.run(cmd)
        r2 = subprocess.run(chk)
        ok = r1.returncode == 0 and r2.returncode == 0
        rc.log(f"  {rel}: {'uploaded and checked' if ok else 'FAILED'}")
        if not ok:
            failed.append(rel)
    if failed:
        rc.log(f"upload failed for {failed}; nothing deleted")
        return rc.ERROR
    if "--delete-restored-archive" in sys.argv and rc.OLD_ARCHIVE.exists():
        if (rc.read_json(ra.EV / "restore.json") or {}).get("outcome") != "restored and checked":
            rc.log("the restore record is not clean; the restored archive is kept")
            return rc.ERROR
        shutil.rmtree(rc.OLD_ARCHIVE)
        rc.log(f"  deleted the VM's copy of the restored archive ({rc.OLD_ARCHIVE}); the bucket keeps it")
    rc.write_json(rc.OUT / ("upload_model.json" if "--model" in sys.argv else "upload.json"),
                  {"uploaded_utc": rc.utc_now(), "to": f"gs://{bucket}/{rc.BUCKET_NEW}/", "paths": list(paths)})
    return rc.OK


if __name__ == "__main__":
    rc.main_guard(main)
