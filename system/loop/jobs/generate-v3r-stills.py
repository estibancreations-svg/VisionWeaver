#!/usr/bin/env python3
"""Generate the photorealistic Ep1 stills via the Runway connector (gen4_image,
10 credits each): 3 kid character refs + room set + 5 scene frames framed from
the conversation maps. Grand's look is already locked (grand-proof-01.png);
her description below is repeated verbatim in every scene for consistency."""
import json, subprocess, sys, time
from pathlib import Path

RUNWAY = "/home/hatch/workspace/custom-connectors/custom.runway/bin/runway.py"
RUNWAY_BODY = "/home/hatch/workspace/custom-connectors/custom.runway/bin/runway_body.py"
OUT = Path("/home/hatch/workspace/goals/fireside-series-production/files/fireside-images/v3-realistic")
TMP = Path("/tmp/v3r-stills")
TMP.mkdir(exist_ok=True)

GRAND = ("an elderly grandmother with shoulder-length silver-grey wavy hair and small gold earrings, "
         "wearing a burgundy cardigan over a floral blouse")
NADIA = "a 10-year-old girl with long dark wavy hair, wearing a red cardigan over a cream dress, a small notebook and pencil in her lap"
THEO = "an 8-year-old boy with short brown hair and freckles, wearing a green sweater"
JUNE = "a 6-year-old girl with her hair in two pigtails, wearing a yellow dress, holding a small stuffed bear"
ROOM = ("a cozy 1990s Chicago living room with a stone fireplace with a real fire burning, a rug before it, "
        "and a vintage brown wooden radio with a glowing amber dial on a side table")
STYLE = ("Photorealistic cinematic live-action film still, real skin, real firelight and warm lamplight, "
         "filmed on 35mm, not illustration, not cartoon, not CGI")

STILLS = [
    ("nadia-ref", "720:1280",
     f"Portrait of {NADIA}, seated on a rug, thoughtful curious expression. Warm firelight, cozy living room softly blurred behind her. {STYLE}"),
    ("theo-ref", "720:1280",
     f"Portrait of {THEO}, sitting cross-legged with his chin resting in his hands, quiet listening expression. Warm firelight, cozy living room softly blurred behind him. {STYLE}"),
    ("june-ref", "720:1280",
     f"Portrait of {JUNE}, hugging her stuffed bear, gentle trusting expression. Warm firelight, cozy living room softly blurred behind her. {STYLE}"),
    ("room-set-realistic", "1280:720",
     f"Empty room, no people: {ROOM}, a worn armchair beside the fireplace. {STYLE}"),
    ("scene-gather", "1280:720",
     f"Wide shot of {ROOM}. {GRAND} seated in the worn armchair by the fireplace, turned toward three children settling onto the rug: {NADIA} sitting tall at the left, {THEO} cross-legged in the center, {JUNE} leaning against the arm of the chair at the right. {STYLE}"),
    ("scene-explain", "1280:720",
     f"Medium-wide shot in {ROOM}. {GRAND} in the armchair mid-storytelling, hands open in a gentle gesture, telling a story to the three children listening around her on the rug: {NADIA} with her notebook ready, {THEO} cross-legged with chin in hands, {JUNE} against the chair arm with her bear. {STYLE}"),
    ("scene-listen-wide", "1280:720",
     f"Wide shot of {ROOM}. The whole room still and quiet: {GRAND} in her armchair and the three children on the rug — {NADIA}, {THEO}, {JUNE} — all seated together listening toward the vintage radio with its glowing amber dial, fire burning low. {STYLE}"),
    ("scene-listen-close", "1280:720",
     f"Close shot: {THEO} and {JUNE}'s faces in warm firelight, listening intently, the grandmother's hand resting gently near the little girl's shoulder, the edge of the vintage radio with its glowing amber dial soft in the foreground, stone fireplace glow behind them. {STYLE}"),
    ("scene-afterglow", "1280:720",
     f"Wide shot, dimmer and quieter, in {ROOM} at the end of story night, fire lower in the fireplace. {GRAND} in her armchair; {NADIA} closing her notebook; {THEO} sleepy, cross-legged; {JUNE} drowsy, leaning against the chair arm hugging her bear. Evening calm. {STYLE}"),
]

def call(method, path, body=None):
    if body is not None:
        bf = TMP / "body.json"
        bf.write_text(json.dumps(body))
        r = subprocess.run(["python3", RUNWAY_BODY, method, path, str(bf)],
                           capture_output=True, text=True, timeout=120)
    else:
        r = subprocess.run(["python3", RUNWAY, method, path],
                           capture_output=True, text=True, timeout=60)
    txt = r.stdout or ""
    payload = json.loads(txt.split("\n", 1)[1]) if txt.startswith("HTTP") else json.loads(txt)
    return payload

def main():
    results = {}
    pending = {}
    for name, ratio, prompt in STILLS:
        body = {"model": "gen4_image", "promptText": prompt, "ratio": ratio}
        resp = call("POST", "/v1/text_to_image", body)
        tid = resp.get("id") or resp.get("task_id")
        if not tid:
            print(f"{name}: NO TASK ID: {str(resp)[:200]}", flush=True)
            results[name] = {"error": str(resp)[:200]}
            continue
        pending[name] = tid
        print(f"{name}: task {tid}", flush=True)
    deadline = time.time() + 1200
    while pending and time.time() < deadline:
        time.sleep(6)
        for name in list(pending):
            st = call("GET", f"/v1/tasks/{pending[name]}")
            status = st.get("status")
            if status == "SUCCEEDED":
                url = (st.get("output") or [None])[0]
                raw = TMP / f"{name}.raw"
                subprocess.run(["curl", "-sL", "-o", str(raw), url], timeout=180)
                dst = OUT / f"{name}.jpg"
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw),
                                "-q:v", "3", str(dst)], timeout=120)
                results[name] = {"task": pending[name], "file": str(dst)}
                print(f"{name}: OK -> {dst}", flush=True)
                del pending[name]
            elif status == "FAILED":
                results[name] = {"task": pending[name], "error": str(st)[:300]}
                print(f"{name}: FAILED {str(st)[:200]}", flush=True)
                del pending[name]
    for name in pending:
        results[name] = {"task": pending[name], "error": "timeout"}
    (OUT / "v3r-stills-manifest.json").write_text(json.dumps(results, indent=1))
    print(json.dumps(results, indent=1))

if __name__ == "__main__":
    main()
