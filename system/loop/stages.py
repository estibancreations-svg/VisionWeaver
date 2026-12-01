"""Stage implementations for the VisionWeaver autonomous loop v1.

Every stage shells out to a tool already proven in production:
  cast     -> resolves character locks (look + voice) from the job; verifies refs exist
  voice    -> verifies provided audio, or renders TTS cues via /opt/hatch/bin/tts
  animate  -> Runway image_to_video via the custom.runway connector (spends credits)
  assemble -> ffmpeg still+audio assembly (fireside-style), the Crossroads
              EDL assembler, or 'prebuilt' (verify finished masters exist)
  publish  -> stages the upload packet for the Publisher (Zapier YouTube
              action), or runs the Instagram season executor when the job
              sets publish_target: "instagram"

All stages are idempotent: existing artifacts are reused, never re-rendered.
"""
import base64
import json
import os
import signal
import subprocess
import tempfile
import time
from pathlib import Path

HOME = Path.home()
WS = HOME / "workspace"
RUNWAY_BODY = HOME / "workspace/custom-connectors/custom.runway/bin/runway_body.py"
RUNWAY = HOME / "workspace/custom-connectors/custom.runway/bin/runway.py"
TTS = Path("/opt/hatch/bin/tts")
IG_CLI = Path("/opt/hatch/bin/instagram-cli")
ASSEMBLER = HOME / "workspace/goals/crossroads-of-identity-episode-1-production/files/assembler/assemble.py"
FFMPEG = "ffmpeg"

# Locked voice library (Steve, Oct 17 2026). Jobs may only cast from here
# unless the job explicitly allows a new voice hunt.
LOCKED_VOICES = {
    "wise-lighthouse": "avocado_v2:TruthTeller",
    "husky-campfire": "avocado_v2:briggs",
    "tender-cushion": "avocado_v2:vdc_2561",
    "solemn-pillar": "avocado_v2:vdc_5723",
    "homespun-basket": "avocado_v2:myrtle",
    "nadia-voice": "avocado_v2:vd2_r8_rep1k_0033_v068_28k_g5k",
    "june-voice-provisional": "avocado_v2:vdc_NOID21",
}


def sh(cmd, **kw):
    """Run a subprocess in its own process group. On timeout, kill the
    WHOLE group — Oct 21 2026 lesson: subprocess.run's timeout killed the
    assembler (direct child) but orphaned its ffmpeg grandchild, which
    kept writing the output file for 58 minutes after the run had been
    manifested as failed, with a second assembler later writing the same
    path concurrently. No orphans, ever (fixed Oct 22 2026)."""
    timeout = kw.pop("timeout", 300)
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                         text=True, start_new_session=True, **kw)
    try:
        out, err = p.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(os.getpgid(p.pid), signal.SIGKILL)
        except ProcessLookupError:
            pass
        p.communicate()
        raise RuntimeError(
            f"{' '.join(map(str, cmd[:4]))} timed out after {timeout}s "
            f"(process group killed)")
    if p.returncode != 0:
        raise RuntimeError(f"{' '.join(map(str, cmd[:4]))} failed: {err[-500:]}")
    return out


def data_uri(path):
    p = Path(path).expanduser()
    raw = p.read_bytes()
    mime = "image/png" if p.suffix.lower() == ".png" else "image/jpeg"
    return f"data:{mime};base64," + base64.b64encode(raw).decode()


# ---- stages ---------------------------------------------------------------

def stage_cast(job, manifest, dry_run=False):
    """Resolve every character's lock: voice id + look ref must exist."""
    resolved = []
    for c in job.get("characters", []):
        voice_key = c.get("voice")
        voice_id = LOCKED_VOICES.get(voice_key, voice_key)
        if voice_key not in LOCKED_VOICES and not job.get("allow_new_voices"):
            raise RuntimeError(f"character {c.get('name')}: voice '{voice_key}' not in locked library")
        look = c.get("look_ref")
        if look and not Path(look).expanduser().exists():
            raise RuntimeError(f"character {c.get('name')}: look_ref missing: {look}")
        resolved.append({"name": c["name"], "voice_id": voice_id, "look_ref": look})
    return {"characters": resolved}


def stage_voice(job, manifest, dry_run=False):
    """Verify provided audio, or render TTS cues."""
    audio = job.get("audio", {})
    outdir = Path(audio.get("outdir", str(HOME / "workspace/your_files/fireside-audio"))).expanduser()
    outdir.mkdir(parents=True, exist_ok=True)
    done = []
    # Provided files: verify they exist.
    for f in audio.get("provided", []):
        p = Path(f).expanduser()
        if not p.exists():
            raise RuntimeError(f"provided audio missing: {f}")
        done.append(str(p))
    # TTS cues: render each (idempotent).
    cast = {c["name"]: c for c in manifest["stages"]["cast"]["detail"]["characters"]}
    for cue in audio.get("cues", []):
        char = cast[cue["character"]]
        out = outdir / cue["file"]
        if out.exists():
            done.append(str(out))
            continue
        if manifest.get("reuse_only"):
            raise RuntimeError(f"reuse-only: cached voice cue missing: {out}")
        if dry_run:
            done.append(f"[dry-run] {out}")
            continue
        sh([str(TTS), "speak", "--voice", char["voice_id"],
            "--output", str(out), "--text", cue["text"]])
        done.append(str(out))
    return {"files": done}


def stage_animate(job, manifest, dry_run=False):
    """Runway image_to_video per shot. Spends credits: 60 per 5s, 120 per 10s."""
    shots = job.get("shots", [])
    if not shots:
        return {"shots": [], "credits": 0}
    rundir = Path(manifest.get("run_dir", str(HOME / "workspace/visionweaver/loop/runs"))).expanduser()
    rundir.mkdir(parents=True, exist_ok=True)
    results, credits = [], 0
    for s in shots:
        out = rundir / f"{s['id']}.mp4"
        if out.exists():
            results.append({"id": s["id"], "file": str(out), "reused": True})
            continue
        if manifest.get("reuse_only"):
            raise RuntimeError(f"reuse-only: cached shot missing: {out}")
        dur = int(s.get("duration", 5))
        cost = 120 if dur >= 10 else 60
        if dry_run:
            results.append({"id": s["id"], "dry-run": True, "credits": cost})
            credits += cost
            continue
        body = {
            "model": "gen4.5",
            "promptImage": data_uri(s["image"]),
            "promptText": s.get("prompt", "subtle cinematic motion, locked character"),
            "duration": dur,
            "ratio": s.get("ratio", "720:1280"),
        }
        body_file = rundir / f"{s['id']}.body.json"
        body_file.write_text(json.dumps(body))
        resp = sh(["python3", str(RUNWAY_BODY), "POST", "/v1/image_to_video", str(body_file)],
                  timeout=120)
        task = json.loads(resp.split("\n", 1)[1]) if resp.startswith("HTTP") else json.loads(resp)
        task_id = task.get("id") or task.get("task_id")
        if not task_id:
            raise RuntimeError(f"shot {s['id']}: no task id in {str(task)[:200]}")
        # Poll to completion.
        for _ in range(60):
            time.sleep(10)
            st = sh(["python3", str(RUNWAY), "GET", f"/v1/tasks/{task_id}"], timeout=60)
            payload = json.loads(st.split("\n", 1)[1]) if st.startswith("HTTP") else json.loads(st)
            status = payload.get("status")
            if status == "SUCCEEDED":
                break
            if status == "FAILED":
                raise RuntimeError(f"shot {s['id']}: task failed: {str(payload)[:300]}")
        else:
            raise RuntimeError(f"shot {s['id']}: timed out waiting for {task_id}")
        # Download the artifact.
        url = (payload.get("output") or [None])[0]
        if not url:
            raise RuntimeError(f"shot {s['id']}: no output url")
        sh(["curl", "-sL", "-o", str(out), url], timeout=180)
        credits += cost
        results.append({"id": s["id"], "file": str(out), "task_id": task_id, "credits": cost})
    return {"shots": results, "credits": credits}


def stage_assemble(job, manifest, dry_run=False):
    """ffmpeg assembly. Mode 'still' (cover+audio) or 'crossroads' (EDL multi-shot)."""
    asm = job.get("assembly", {"mode": "still"})
    outdir = Path(job.get("output_dir", str(HOME / "workspace/your_files/fireside-video"))).expanduser()
    outdir.mkdir(parents=True, exist_ok=True)
    mode = asm.get("mode", "still")
    if mode == "prebuilt":
        # Masters already exist (e.g. a finished season of episodes).
        # Verify every one is on disk; publish works from these files.
        masters = []
        for m in job.get("masters", []):
            p = Path(m).expanduser()
            if not p.exists():
                raise RuntimeError(f"prebuilt master missing: {m}")
            masters.append(str(p))
        return {"masters": masters, "reused": True}
    if mode == "still":
        shot = manifest["stages"]["animate"]["detail"]["shots"][0]
        audio = manifest["stages"]["voice"]["detail"]["files"][0]
        out = outdir / job.get("output_name", f"{job.get('name', 'job')}.mp4")
        if out.is_file() and out.stat().st_size:
            try:
                reused_duration = float(sh(["ffprobe", "-v", "error", "-select_streams", "v:0",
                                            "-show_entries", "stream=duration", "-of", "csv=p=0",
                                            str(out)], timeout=30).strip())
                if reused_duration > 0:
                    return {"master": str(out), "reused": True}
            except (RuntimeError, ValueError):
                pass
        if dry_run:
            return {"master": f"[dry-run] {out}"}
        src = shot["file"] if shot.get("file", "").endswith(".mp4") else job["shots"][0]["image"]
        with tempfile.TemporaryDirectory(prefix=".visionweaver-", dir=outdir) as temporary:
            master = Path(temporary) / "master.mp4"
            if src.endswith(".mp4"):
                dur = float(sh(["ffprobe", "-v", "error", "-show_entries",
                                "format=duration", "-of", "csv=p=0", audio]).strip())
                sh([FFMPEG, "-y", "-v", "error", "-stream_loop", "-1", "-i", src, "-i", audio,
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
                    "-t", str(dur), str(master)], timeout=1800)
            else:
                sh([FFMPEG, "-y", "-v", "error", "-loop", "1", "-i", src, "-i", audio,
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "30",
                    "-c:a", "aac", "-b:a", "128k", "-shortest", str(master)], timeout=1800)
            os.replace(master, out)
        return {"master": str(out)}
    if mode == "crossroads":
        edl = asm["edl"]
        edl_path = Path(edl).expanduser()
        out = outdir / job.get("output_name", "master.mp4")
        # Idempotency (Oct 22 2026 — crossroads mode previously re-ran the
        # full encode on EVERY invocation, unlike 'still' mode): a finished
        # master that is newer than its EDL and probes as valid video is
        # reused, never re-encoded. Set assembly.force=true to rebuild.
        if out.exists() and out.stat().st_size > 0 and not asm.get("force"):
            try:
                dur = float(sh(["ffprobe", "-v", "error", "-show_entries",
                                "format=duration", "-of", "csv=p=0", str(out)],
                               timeout=60).strip())
            except Exception:  # noqa: BLE001 — unprobeable master = rebuild
                dur = 0.0
            if dur > 0 and out.stat().st_mtime >= edl_path.stat().st_mtime:
                return {"master": str(out), "edl": edl, "reused": True,
                        "note": "existing master newer than EDL; encode skipped"}
        if dry_run:
            return {"master": f"[dry-run] {out}", "edl": edl}
        # assemble.py takes the EDL positionally and the master via -o;
        # shot/audio paths in the EDL resolve relative to the EDL's folder.
        # Timeout: 3,600s — the assembler now does ONE veryfast pass with
        # captions in-graph (Oct 22 2026 fix; 120s proof segment encoded
        # in ~62s ≈ 2x realtime; the old two-pass medium encode needed
        # ~47min-1h55m, which is why the original 1,800s cap fired).
        assembler = Path(os.environ.get("VISIONWEAVER_ASSEMBLER_PATH", str(ASSEMBLER))).expanduser().resolve()
        if not assembler.is_file():
            raise RuntimeError(f"Crossroads assembler not found: {assembler}. Set VISIONWEAVER_ASSEMBLER_PATH to its approved installation.")
        cmd = ["python3", str(assembler), str(edl_path), "-o", str(out)]
        if asm.get("shots_dir"):
            cmd += ["--shots-dir", asm["shots_dir"]]
        if asm.get("audio_dir"):
            cmd += ["--audio-dir", asm["audio_dir"]]
        sh(cmd, timeout=3600, cwd=str(edl_path.parent))
        return {"master": str(out), "edl": edl}
    raise RuntimeError(f"unknown assembly mode: {mode}")


def _ig_publish_season(job, manifest, dry_run=False):
    """Instagram season executor: post each episode in the job as a reel.

    This is the proven ig-season-push.py logic, owned by the loop so the
    SYSTEM runs the season (Steve's directive, Oct 20 2026: everything runs
    in and through VisionWeaver). Discipline carried over verbatim:
      - resumable via the shared done-file (one episode id per line)
      - success recorded in the done-file the moment a post lands
      - HTTP 429 (daily publish limit) stops ALL Instagram calls at once
      - 3 consecutive non-429 failures also stop the run
    Episodes absent from the job are never touched (ep29 stays held).
    """
    cfg = job["instagram"]
    acct = cfg["account_id"]
    done_file = Path(cfg["done_file"]).expanduser()
    done = set()
    if done_file.exists():
        done = {ln.strip() for ln in done_file.read_text().splitlines() if ln.strip()}

    results = {"posted": [], "skipped_already_live": [], "failed": [],
               "rate_limited_at": None, "stopped": None}
    consec_fail = 0
    episodes = cfg["episodes"]
    for i, ep in enumerate(episodes):
        key = ep["id"]
        if key in done:
            results["skipped_already_live"].append(key)
            continue
        video, cover = Path(ep["video"]).expanduser(), Path(ep["cover"]).expanduser()
        if not (video.exists() and cover.exists()):
            results["failed"].append({"id": key, "error": "video or cover file missing"})
            continue
        if dry_run:
            results["posted"].append({"id": key, "dry_run": True})
            continue
        print(f"[publish] posting {key} ...", flush=True)
        try:
            r = subprocess.run(
                [str(IG_CLI), "post-feed", "--account-id", acct,
                 "--file", str(video), "--cover", str(cover),
                 "--caption", ep["caption"]],
                capture_output=True, text=True, timeout=900)
            out = (r.stdout or "") + (r.stderr or "")
            ok = r.returncode == 0
        except subprocess.TimeoutExpired:
            results["failed"].append({"id": key, "error": "timeout - outcome unknown, verify before retry"})
            out, ok = "TIMEOUT", False
        if ok:
            fbid = ""
            try:
                fbid = json.loads(r.stdout).get("media_fbid", "")
            except Exception:  # noqa: BLE001
                pass
            with open(done_file, "a") as f:
                f.write(key + "\n")
            done.add(key)
            results["posted"].append({"id": key, "media_fbid": fbid})
            print(f"[publish] ok {key} {fbid}", flush=True)
            consec_fail = 0
        else:
            results["failed"].append({"id": key, "error": out[-300:]})
            print(f"[publish] FAIL {key}: {out[-200:]}", flush=True)
            if "429" in out:
                results["rate_limited_at"] = key
                results["stopped"] = "HTTP 429 daily publish limit - all Instagram calls stopped"
                break
            consec_fail += 1
            if consec_fail >= 3:
                results["stopped"] = "3 consecutive failures"
                break
        if i < len(episodes) - 1:
            time.sleep(30)
    return results


def stage_publish(job, manifest, dry_run=False):
    """Publish. Default: stage the upload packet for the Publisher
    (Zapier YouTube). Jobs with publish_target 'instagram' execute the
    season run directly through instagram-cli (gate already checked by
    run.py: approved_for_publish must be set)."""
    if job.get("publish_target") == "instagram":
        return _ig_publish_season(job, manifest, dry_run=dry_run)
    master = manifest["stages"]["assemble"]["detail"]["master"]
    meta = job.get("metadata", {})
    packet = {
        "file": master,
        "title": meta.get("title", job.get("name")),
        "description": meta.get("description", ""),
        "tags": meta.get("tags", []),
        "privacy": job.get("publish_privacy", "private"),
        "schedule": job.get("publish_schedule"),
    }
    pkt_file = Path(manifest.get("run_dir", str(HOME / "workspace/visionweaver/loop/runs"))).expanduser()
    pkt_file.mkdir(parents=True, exist_ok=True)
    out = pkt_file / f"{job.get('name', 'job')}.publish.json"
    if dry_run:
        # A dry run must not touch the staged packet on disk (found in the
        # Oct 22 2026 audit: dry runs silently rewrote the packet file).
        return {"packet": f"[dry-run] {out}",
                "note": "dry run — packet NOT written, nothing staged"}
    out.write_text(json.dumps(packet, indent=2))
    return {"packet": str(out), "note": "staged for Publisher; upload runs on APPROVED"}
