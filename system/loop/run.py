#!/usr/bin/env python3
"""VisionWeaver autonomous loop v1.

One story in -> finished master out, no hand-carrying between steps.

Usage:
    run.py jobs/<job>.json [--dry-run | --reuse-only] [--work-dir PATH]

Stages: cast -> voice -> animate -> assemble -> publish

Gates (hard stops, Steve's standing rules):
    1. characters-approved: every character in the job must carry approved:true
       (look + voice locked) before anything renders.
    2. approved-for-publish: the publish stage runs only when the job carries
       approved_for_publish:true. Without it, the loop stages everything and stops.

Each run writes a manifest to runs/<job>-<timestamp>.json recording every
stage, artifact, task id and spend.
"""
import argparse
import json
import sys
import time
from pathlib import Path
from uuid import uuid4

LOOP = Path(__file__).resolve().parent
RUNS = LOOP / "runs"

STAGES = ["cast", "voice", "animate", "assemble", "publish"]


class GateStop(Exception):
    pass


def fail(msg):
    raise GateStop(msg)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("job", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true")
    mode.add_argument("--reuse-only", action="store_true",
                      help="Require existing media, perform real assembly, and hold publication.")
    parser.add_argument("--work-dir", type=Path, help="Directory for cached shots and run receipts.")
    args = parser.parse_args()
    job_path = args.job
    dry_run = args.dry_run
    job = json.loads(job_path.read_text())
    work_dir = args.work_dir.expanduser().resolve() if args.work_dir else None
    receipts = work_dir / "receipts" if work_dir else RUNS
    receipts.mkdir(parents=True, exist_ok=True)
    ts = time.strftime("%Y%m%d-%H%M%S", time.gmtime())
    manifest = {
        "job": job.get("name", job_path.stem),
        "job_file": str(job_path),
        "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "dry_run": dry_run,
        "reuse_only": args.reuse_only,
        "stages": {},
    }

    if work_dir:
        manifest["run_dir"] = str(work_dir)

    import stages  # noqa: E402

    try:
        # Gate 1: characters approved (look + voice locked)
        chars = job.get("characters", [])
        unapproved = [c.get("name", "?") for c in chars if not c.get("approved")]
        if unapproved:
            fail(f"gate characters-approved: not approved -> {', '.join(unapproved)}")

        publish_gated = False
        for stage in STAGES:
            if stage == "publish" and (args.reuse_only or not job.get("approved_for_publish")):
                manifest["stages"]["publish"] = {
                    "status": "gate-stop",
                    "detail": "reuse-only verification; nothing published" if args.reuse_only else
                              "approved_for_publish not set; artifacts staged, nothing published",
                }
                publish_gated = True
                break
            fn = getattr(stages, f"stage_{stage}")
            detail = fn(job, manifest, dry_run=dry_run)
            stage_status = "ok"
            if isinstance(detail, dict) and (detail.get("stopped") or detail.get("rate_limited_at")):
                # A stage that stopped early (e.g. Instagram's daily limit)
                # is partial, never "ok" — the manifest tells the truth.
                stage_status = "partial"
                manifest["partial"] = detail.get("stopped") or "stage stopped early"
            manifest["stages"][stage] = {"status": stage_status, "detail": detail}
            print(f"[{stage}] {stage_status}")

        if publish_gated:
            manifest["status"] = "staged"
        elif manifest.get("partial"):
            manifest["status"] = "partial"
        else:
            manifest["status"] = "complete"
    except GateStop as e:
        manifest["status"] = "gate-stop"
        manifest["gate"] = str(e)
        print(f"GATE STOP: {e}")
    except Exception as e:  # noqa: BLE001
        manifest["status"] = "failed"
        manifest["error"] = f"{type(e).__name__}: {e}"
        print(f"FAILED: {type(e).__name__}: {e}")

    name = Path(str(manifest['job'])).name
    out = receipts / f"{name}-{ts}-{uuid4().hex[:8]}.json"
    out.write_text(json.dumps(manifest, indent=2) + '\n')
    print(f"manifest -> {out}")
    sys.exit(0 if manifest["status"] in ("complete", "staged", "partial") else 1)


if __name__ == "__main__":
    main()
