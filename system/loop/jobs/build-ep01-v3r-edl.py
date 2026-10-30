#!/usr/bin/env python3
"""Build the v3r (photorealistic) EDL from the conversation map.

The map drives assembly (Steve's order, Oct 23 2026):
- audio: the 19 cues trimmed to their measured speech spans (dead air removed
  at the source), placed with performance gaps; anchors on segment starts.
- picture: 5 locked-off clips tiled across the timeline, cut ONLY at phrase
  boundaries, cue starts, character shifts and marked radio landings.
- captions: regenerated from map phrases on the new timeline (v2 styles).
Output fps is 24 - the clips' native rate (the parked build's 30fps EDL
forced a conversion that juddered)."""
import json, subprocess
from pathlib import Path

WS = Path("/home/hatch/workspace")
MAP = json.loads((WS / "visionweaver/loop/jobs/fireside-ep01-v3-conversation-map.json").read_text())
JOB = json.loads((WS / "visionweaver/loop/jobs/fireside-ep01-v3.json").read_text())
AUD_SRC = Path("/home/hatch/workspace/goals/fireside-series-production/files/fireside-audio")
TRIM_DIR = Path("/home/hatch/workspace/visionweaver/loop/jobs/v3r-audio")
TRIM_DIR.mkdir(exist_ok=True)
ASS_OUT = AUD_SRC / "ep01v3r-captions.ass"
EDL_OUT = Path("/home/hatch/workspace/visionweaver/loop/jobs/fireside-ep01-v3r-edl.json")

CLIP = {"gather": "v3r-ep01-gather.mp4", "explain": "v3r-ep01-explain.mp4",
        "wide": "v3r-ep01-listen-wide.mp4", "close": "v3r-ep01-listen-close.mp4",
        "afterglow": "v3r-ep01-afterglow.mp4"}
GAPS = {1: 0.8, 5: 0.25, 6: 0.35, 8: 0.35, 9: 1.0, 10: 0.6, 11: 0.6, 12: 0.6, 13: 0.6, 14: 1.2}
DEFAULT_GAP = 0.45
LANDING_SUBS = ["let me state the simple fact", "undermined confidence on the part of the public",
                "no sound bank is a dollar worse", "the phantom of fear will soon be laid",
                "under the mattress", "Confidence and courage are the essentials",
                "Let us unite in banishing fear", "Together we cannot fail"]

# restore punctuated phrase text from the job script by word count
job_cues = JOB["audio"]["cues"]
for c in MAP["cues"]:
    toks = job_cues[c["cue_index"]]["text"].split()
    i = 0
    for p in c["phrases"]:
        n = len(p["text"].split())
        p["text"] = " ".join(toks[i:i + n])
        i += n

# ---- audio timeline -------------------------------------------------------
cues = MAP["cues"]
cursor = 0.0
for c in cues:
    trim_start = max(0.0, c["speech_start"] - 0.12)
    trim_end = min(c["duration"], c["phrases"][-1]["end"] + 0.18)  # last segment end (speech_start+speech_time would cut mid-performance: it excludes the pauses)
    c["trim_start"], c["trim_end"] = trim_start, trim_end
    c["ep_start_new"] = cursor
    cursor += (trim_end - trim_start) + GAPS.get(c["seq"], DEFAULT_GAP)
TOTAL = cursor - GAPS.get(cues[-1]["seq"], DEFAULT_GAP) + 1.5  # 1.5s settle tail

# trim the audio files
for c in cues:
    src = AUD_SRC / c["file"]
    dst = TRIM_DIR / c["file"]
    dur = c["trim_end"] - c["trim_start"]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{c['trim_start']:.3f}",
                    "-to", f"{c['trim_end']:.3f}", "-i", str(src),
                    "-af", f"afade=t=in:st=0:d=0.03,afade=t=out:st={dur - 0.06:.3f}:d=0.06",
                    "-b:a", "160k", str(dst)], check=True)

def ep_phrase(c, p):
    off = c["ep_start_new"] - c["trim_start"]
    return p["start"] + off, p["end"] + off

# ---- picture plan ---------------------------------------------------------
phrase_bounds = sorted({round(ep_phrase(c, p)[0], 3) for c in cues for p in c["phrases"]} |
                       {round(ep_phrase(c, p)[1], 3) for c in cues for p in c["phrases"]})
by_seq = {c["seq"]: c for c in cues}
events = [(0.0, "gather")]  # (time, clip)
for c in cues:
    s = c["ep_start_new"]
    if c["seq"] in (2, 3, 4, 5, 7, 9):
        events.append((s, "explain"))
    elif c["seq"] == 6:
        events.append((s, "close"))
    elif c["seq"] == 8:
        events.append((s, "close"))
    elif c["seq"] in (15, 16, 17, 18, 19):
        events.append((s, "afterglow"))
# dial handoff: last phrase of seq09 -> wide
dial_phrase = by_seq[9]["phrases"][-1]
events.append((round(ep_phrase(by_seq[9], dial_phrase)[0], 3), "wide"))
# radio: alternate wide/close at chunk starts + landings
radio = [c for c in cues if c["character"] == "The Radio"]
cur = "wide"
events.append((radio[0]["ep_start_new"], "wide"))
for c in radio:
    if c["seq"] != 10:
        cur = "close" if cur == "wide" else "wide"
        events.append((c["ep_start_new"], cur))
    for p in c["phrases"]:
        ps, _ = ep_phrase(c, p)
        is_landing = any(s.lower() in p["text"].lower() for s in LANDING_SUBS)
        if is_landing:
            cur = "close" if cur == "wide" else "wide"
            events.append((round(ps, 3), cur))
events.sort()
# dedupe: keep last clip at same/near time
ev = []
for tme, clip in events:
    if ev and tme - ev[-1][0] < 0.4:
        ev[-1] = (ev[-1][0], clip)
    else:
        ev.append((tme, clip))
events = ev

segments = []
for i, (start, clip) in enumerate(events):
    span_end = events[i + 1][0] if i + 1 < len(events) else TOTAL
    tcur = start
    while span_end - tcur > 10.04:
        cands = [b for b in phrase_bounds if tcur + 1.2 <= b <= tcur + 10.04]
        cut = max(cands) if cands else tcur + 10.04
        segments.append({"id": f"p{len(segments)+1:03d}", "file": CLIP[clip],
                         "duration": round(cut - tcur, 3), "_start": round(tcur, 3)})
        tcur = cut
    if span_end - tcur > 0.05:
        segments.append({"id": f"p{len(segments)+1:03d}", "file": CLIP[clip],
                         "duration": round(span_end - tcur, 3), "_start": round(tcur, 3)})

seg_by_start = {s["_start"]: s["id"] for s in segments}
audio = []
for c in cues:
    sid = seg_by_start.get(round(c["ep_start_new"], 3))
    if sid is None:  # nearest segment at/before cue start
        cand = [s for s in segments if s["_start"] <= c["ep_start_new"] + 0.01]
        sid = cand[-1]["id"]
        off = round(c["ep_start_new"] - cand[-1]["_start"], 3)
    else:
        off = 0.02
    audio.append({"file": c["file"], "anchor": {"shot": sid, "offset": off},
                  "gain": 1.0, "label": f"{c['character']}: {c['file']}"})

# ---- captions -------------------------------------------------------------
STYLES = {
    "Grand": "Grand,Georgia,34,&H00F5EBDC,&H00000000,&H80000000,&H00000000,0,0,0,0,100,100,0,0,1,2,0,2,40,40,36,1",
    "Radio": "Radio,Georgia,36,&H003FB6E8,&H00000000,&H80000000,&H00000000,-1,0,0,0,100,100,0,0,1,2,0,2,40,40,36,1",
    "Nadia": "Nadia,Georgia,34,&H00E6E6FA,&H00000000,&H80000000,&H00000000,0,0,0,0,100,100,0,0,1,2,0,2,40,40,36,1",
    "June": "June,Georgia,34,&H00D8F4FF,&H00000000,&H80000000,&H00000000,0,0,0,0,100,100,0,0,1,2,0,2,40,40,36,1",
}
STYLE_FOR = {"Grand": "Grand", "The Radio": "Radio", "Nadia": "Nadia", "June": "June"}

def ass_t(s):
    h = int(s // 3600); m = int((s % 3600) // 60); sec = s % 60
    return f"{h}:{m:02d}:{sec:05.2f}"

lines = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1280", "PlayResY: 720", "",
         "[V4+ Styles]",
         "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding"]
for st in STYLES.values():
    lines.append(f"Style: {st}")
lines += ["", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
for c in cues:
    style = STYLE_FOR[c["character"]]
    for p in c["phrases"]:
        ps, pe = ep_phrase(c, p)
        words = p["text"].split()
        chunks = [words]
        if len(words) > 9:  # split near the middle at a clause mark if present
            mid = len(words) // 2
            best = min(range(3, len(words) - 2), key=lambda i: abs(i - mid) - (2 if words[i - 1].endswith((",", "—", ";")) else 0))
            chunks = [words[:best], words[best:]]
        step = (pe - ps) / len(chunks)
        for k, ch in enumerate(chunks):
            lines.append(f"Dialogue: 0,{ass_t(ps + k * step)},{ass_t(ps + (k + 1) * step)},{style},,0,0,0,,{' '.join(ch)}")
ASS_OUT.write_text("\n".join(lines) + "\n")

edl = {"title": "Fireside Ep 1 v3r — On the Bank Crisis (photorealistic, conversation-mapped)",
       "output": {"width": 1280, "height": 720, "fps": 24},
       "shots": [{"id": s["id"], "file": s["file"], "duration": s["duration"]} for s in segments],
       "audio": audio, "captions": str(ASS_OUT)}
EDL_OUT.write_text(json.dumps(edl, indent=1))

print(f"total timeline: {TOTAL:.1f}s ({int(TOTAL//60)}:{int(TOTAL%60):02d})")
print(f"segments: {len(segments)}  (max {max(s['duration'] for s in segments):.2f}s)")
from collections import Counter
print("clip plays:", Counter(s["file"] for s in segments))
print("cue starts:", [(c["seq"], round(c["ep_start_new"], 1)) for c in cues])
print("wrote", EDL_OUT, "and", ASS_OUT, f"({len(lines)-14} caption lines)")
