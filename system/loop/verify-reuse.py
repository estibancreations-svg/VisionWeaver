#!/usr/bin/env python3
"""Run the existing Fireside loop with synthetic cached media and no external calls."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

LOOP = Path(__file__).resolve().parent


def run(*command):
    return subprocess.run(command, check=True, text=True, capture_output=True).stdout


def main():
    with TemporaryDirectory(prefix="visionweaver-reuse-") as directory:
        work = Path(directory)
        cached_shot = work / "shot.mp4"
        audio = work / "tone.wav"
        run("ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=c=navy:s=320x180:r=24",
            "-t", "1", "-c:v", "libx264", str(cached_shot))
        run("ffmpeg", "-v", "error", "-f", "lavfi", "-i", "sine=frequency=440:duration=1",
            "-c:a", "pcm_s16le", str(audio))
        job = json.loads((LOOP / "jobs/fireside-ep01-looptest.json").read_text())
        job.update(name="fireside-portable-acceptance", output_dir=str(work / "outputs"),
                   output_name="master.mp4")
        job["audio"] = {"provided": [str(audio)], "outdir": str(work / "audio")}
        job["characters"][0]["look_ref"] = None
        job["shots"][0]["id"] = "shot"
        job_path = work / "job.json"
        job_path.write_text(json.dumps(job))
        command = [sys.executable, str(LOOP / "run.py"), str(job_path), "--reuse-only", "--work-dir", str(work)]
        master = work / "outputs/master.mp4"
        print(run(*command).strip())
        first_digest = hashlib.sha256(master.read_bytes()).hexdigest()
        print(run(*command).strip())
        assert hashlib.sha256(master.read_bytes()).hexdigest() == first_digest
        receipts = [json.loads(p.read_text()) for p in (work / "receipts").glob("*.json")]
        assert len(receipts) == 2
        for receipt in receipts:
            assert receipt["status"] == "staged"
            assert receipt["stages"]["publish"]["status"] == "gate-stop"
            assert receipt["stages"]["animate"]["detail"]["credits"] == 0
        assert sum(bool(r["stages"]["assemble"]["detail"].get("reused")) for r in receipts) == 1
        report = json.loads(run("ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name",
                                "-of", "json", str(master)))
        assert {stream["codec_type"] for stream in report["streams"]} == {"audio", "video"}
        cached_shot.unlink()
        failure = subprocess.run(command, text=True, capture_output=True)
        assert failure.returncode == 1 and "reuse-only: cached shot missing" in failure.stdout
        assert not list(work.rglob("*.publish.json"))
        print(f"Master SHA-256 {first_digest}")
        print("PASS: audio/video master, stable reuse, missing media fails closed, zero credits and publication held.")


if __name__ == "__main__":
    main()
