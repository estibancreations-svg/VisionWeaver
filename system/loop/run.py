#!/usr/bin/env python3
"""VisionWeaver autonomous loop v1.

One story in -> finished master out, no hand-carrying between steps.

Usage:
    run.py jobs/<job>.json [--dry-run]

Stages: cast -> voice -> animate -> assemble -> publish

Gates (hard stops, Steve's standing rules):
    1. characters-approved: every character in the job must carry approved:true
       (look + voice locked) before anything renders.
    2. approved-for-publish: the publish stage runs only when the job carries
       approved_for_publish:true. Without it, the loop stages everything and stops.

Each run writes a manifest to runs/<job>-<timestamp>.json recording every
stage, artifact, task id and spend.
"""
import json
import sys
import time
from pathlib import Path

LOOP = Path(__file__).resolve().parent
RUNS = LOOP / "runs"
RUNS.mkdir(exist_ok=True)

STAGES = ["cast", "voice", "animate", "assemble", "publish"]


class GateStop(Exception):
    pass


def fail(msg):
    raise GateStop(msg)


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    job_path = Path(sys.argv[1])
    dry_run = "--dry-run" in sys.argv[2:]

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
        # Gate 1: characters approved (look + voice locked)
        chars = job.get("characters", [])
        unapproved = [c.get("name", "?") for c in chars if not c.get("approved")]
        if unapproved:
            fail(f"gate characters-approved: not approved -> {', '.join(unapproved)}")

        publish_gated = False
        for stage in STAGES:
            if stage == "publish" and not job.get("approved_for_publish"):
                manifest["stages"]["publish"] = {
                    "status": "gate-stop",
                    "detail": "approved_for_publish not set; artifacts staged, nothing published",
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

    out = RUNS / f"{manifest['job']}-{ts}.json"
    out.write_text(json.dumps(manifest, indent=2))
    print(f"manifest -> {out}")
    sys.exit(0 if manifest["status"] in ("complete", "staged", "partial") else 1)


if __name__ == "__main__":
    main()
