#!/usr/bin/env python3
"""VisionWeaver autonomous loop v1.

One story in -> finished master out, no hand-carrying between steps.

Usage:
    run.py jobs/<job>.json [--dry-run]
    run.py jobs/<job>.json --reuse-only --clip-dir DIR --receipt-dir DIR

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
import hashlib
import json
import sys
import time
from pathlib import Path
from uuid import uuid4

LOOP = Path(__file__).resolve().parent
RUNS = LOOP / "runs"
RUNS.mkdir(exist_ok=True)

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
    mode.add_argument("--reuse-only", action="store_true")
    parser.add_argument("--clip-dir", type=Path)
    parser.add_argument("--receipt-dir", type=Path)
    args = parser.parse_args()
    if args.reuse_only and not (args.clip_dir and args.receipt_dir):
        parser.error("--reuse-only requires --clip-dir and --receipt-dir")
    if not args.reuse_only and (args.clip_dir or args.receipt_dir):
        parser.error("--clip-dir and --receipt-dir require --reuse-only")
    job_path = args.job
    dry_run = args.dry_run

    job = json.loads(job_path.read_text())
    ts = time.strftime("%Y%m%d-%H%M%S")
    manifest = {
        "job": job.get("name", job_path.stem),
        "job_file": str(job_path),
        "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "dry_run": dry_run,
        "stages": {},
    }

    import stages  # noqa: E402

    try:
        if args.reuse_only:
            manifest["reuse_only"] = True
            manifest["run_dir"] = str(args.clip_dir.resolve())
            manifest["preflight"] = stages.check_reusable_inputs(job, args.clip_dir)
            if manifest["preflight"]:
                fail("reuse-only preflight blocked; see preflight entries")

        # Gate 1: characters approved (look + voice locked)
        chars = job.get("characters", [])
        unapproved = [c.get("name", "?") for c in chars if not c.get("approved")]
        if unapproved:
            fail(f"gate characters-approved: not approved -> {', '.join(unapproved)}")

        publish_gated = False
        for stage in STAGES:
            if stage == "publish" and (args.reuse_only or not job.get("approved_for_publish")):
                detail = "approved_for_publish not set; artifacts staged, nothing published"
                if args.reuse_only:
                    detail = "reuse-only run; publication held"
                manifest["stages"]["publish"] = {
                    "status": "gate-stop",
                    "detail": detail,
                }
                publish_gated = True
                break
            fn = getattr(stages, f"stage_{stage}")
            detail = fn(job, manifest, dry_run=dry_run)
            if args.reuse_only and stage == "assemble":
                with Path(detail["master"]).open("rb") as master:
                    detail["sha256"] = hashlib.file_digest(master, "sha256").hexdigest()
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

    receipts = args.receipt_dir if args.reuse_only else RUNS
    receipts.mkdir(parents=True, exist_ok=True)
    if args.reuse_only:
        filename = f"{job_path.stem}-{ts}-{uuid4().hex}.json"
    else:
        filename = f"{manifest['job']}-{ts}.json"
    out = receipts / filename
    out.write_text(json.dumps(manifest, indent=2))
    print(f"manifest -> {out}")
    sys.exit(0 if manifest["status"] in ("complete", "staged", "partial") else 1)


if __name__ == "__main__":
    main()
