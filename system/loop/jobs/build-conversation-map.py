#!/usr/bin/env python3
"""Build the Ep1 v3 conversation map: measured breaths/pauses per cue, script
phrases aligned to the measured speech segments, episode timeline.
Reads cue texts from the loop job (single source of truth); writes JSON map.
Timings are measured from the rendered audio (silencedetect); phrase-to-time
alignment distributes words across measured speech segments at the cue's own
pace (uniform within speech time). No audio is modified."""
import json, re, subprocess, sys

JOB = "/home/hatch/workspace/visionweaver/loop/jobs/fireside-ep01-v3.json"
OUT = "/home/hatch/workspace/visionweaver/loop/jobs/fireside-ep01-v3-conversation-map.json"
AUD = "/home/hatch/workspace/goals/fireside-series-production/files/fireside-audio"

# Episode performance order (script beats): cue indexes into job audio.cues
ORDER = [0, 1, 2, 3, 4, 15, 5, 17, 6, 10, 11, 12, 13, 14, 7, 8, 16, 18, 9]
BEATS = [(0, 1, "1-gather"), (1, 9, "2-explanation"), (9, 14, "3-radio-speech"), (14, 19, "4-afterglow")]

def probe_dur(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", path], capture_output=True, text=True)
    return float(r.stdout.strip())

def silences(path, dur):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af",
                        "silencedetect=noise=-35dB:d=0.30", "-f", "null", "-"],
                       capture_output=True, text=True)
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    iv = []
    for i, s in enumerate(starts):
        e = ends[i] if i < len(ends) else dur
        iv.append((s, e))
    return iv

def speech_segments(sil, dur):
    segs, cur = [], 0.0
    for s, e in sil:
        if s > cur + 0.05:
            segs.append((cur, s))
        cur = max(cur, e)
    if dur > cur + 0.05:
        segs.append((cur, dur))
    return [(round(a, 2), round(b, 2)) for a, b in segs if b - a > 0.05]

def split_phrases(text):
    # clause split on , ; : and after an em dash (dash stays as last token of
    # the phrase so word counts match the raw token stream exactly)
    parts = re.split(r"(?<=[,;:])\s+|(?<=\.)\s+|(?<=—)\s+", text)
    phrases, buf = [], ""
    for p in parts:
        p = p.strip()
        if not p:
            continue
        cand = (buf + " " + p).strip() if buf else p
        if len(cand.split()) <= 3 and phrases:
            phrases[-1] = phrases[-1] + " " + p
            buf = ""
        elif len(cand.split()) > 11 and buf:
            phrases.append(buf)
            buf = p
        else:
            buf = cand
        if buf and (buf.endswith(".") or buf.endswith("?") or buf.endswith("!")) and len(buf.split()) >= 3:
            phrases.append(buf)
            buf = ""
    if buf:
        if phrases and len(buf.split()) <= 3:
            phrases[-1] = phrases[-1] + " " + buf
        else:
            phrases.append(buf)
    # hard-split any phrase still > 13 words at a conjunction
    out = []
    for ph in phrases:
        w = ph.split()
        while len(w) > 13:
            cut = 9
            for j in range(6, min(12, len(w) - 2)):
                if w[j].lower() in ("and", "but", "or", "—"):
                    cut = j
                    break
            out.append(" ".join(w[:cut]))
            w = w[cut:]
        out.append(" ".join(w))
    return out

def align(phrases, segs):
    """Uniform pace across speech segments; returns phrases with start/end."""
    total_speech = sum(b - a for a, b in segs)
    words = []
    for ph in phrases:
        words.extend(ph.split())
    if total_speech <= 0 or not words:
        return []
    # word timeline: walk segments, fill words proportionally
    timeline = []  # (start, end) per word
    wi = 0
    n = len(words)
    for a, b in segs:
        seg_words = max(1, round(n * (b - a) / total_speech))
        seg_words = min(seg_words, n - wi)
        if seg_words <= 0:
            continue
        step = (b - a) / seg_words
        for k in range(seg_words):
            timeline.append((a + k * step, a + (k + 1) * step))
        wi += seg_words
    while wi < n:  # rounding remainder goes on the last segment's end
        a, b = segs[-1]
        timeline.append((b, b))
        wi += 1
    out, idx = [], 0
    for ph in phrases:
        cnt = len(ph.split())
        seg_ph = timeline[idx:idx + cnt]
        idx += cnt
        if seg_ph:
            out.append({"text": ph, "start": round(seg_ph[0][0], 1), "end": round(seg_ph[-1][1], 1)})
    return out

def main():
    job = json.load(open(JOB))
    cues = job["audio"]["cues"]
    mapped, clock = [], 0.0
    for pos, ci in enumerate(ORDER):
        c = cues[ci]
        path = f"{AUD}/{c['file']}"
        dur = probe_dur(path)
        sil = silences(path, dur)
        segs = speech_segments(sil, dur)
        phrases = align(split_phrases(c["text"]), segs)
        pauses = [{"at": round(s, 1), "dur": round(e - s, 2)} for s, e in sil if e - s >= 0.3]
        speech_time = sum(b - a for a, b in segs)
        entry = {
            "seq": pos + 1, "cue_index": ci, "character": c["character"], "file": c["file"],
            "ep_start": round(clock, 1), "duration": round(dur, 1),
            "speech_start": segs[0][0] if segs else 0, "speech_time": round(speech_time, 1),
            "pace_wpm": round(len(c["text"].split()) / (speech_time / 60)) if speech_time else 0,
            "segments": len(segs), "pauses": pauses, "phrases": phrases,
        }
        mapped.append(entry)
        clock += dur
        print(f"seq{pos+1:02d} cue{ci:02d} {c['character']:<9} dur={dur:6.1f} segs={len(segs):3d} "
              f"pace={entry['pace_wpm']:3d}wpm longest_pause={max([p['dur'] for p in pauses], default=0):.2f}s phrases={len(phrases)}")
    beats = []
    for a, b, name in BEATS:
        beats.append({"beat": name, "ep_start": mapped[a]["ep_start"],
                      "ep_end": round(mapped[b - 1]["ep_start"] + mapped[b - 1]["duration"], 1)})
    result = {"episode": "Fireside Ep1 v3 — On the Bank Crisis", "total_duration": round(clock, 1),
              "beats": beats, "cues": mapped,
              "method": "Pauses/segments measured from rendered audio (ffmpeg silencedetect -35dB, min 0.30s). "
                        "Phrase times: script phrases aligned across measured speech segments at each cue's own pace."}
    json.dump(result, open(OUT, "w"), indent=1, ensure_ascii=False)
    print("\nbeats:", beats)
    print("total:", round(clock, 1), "s  ->", OUT)

if __name__ == "__main__":
    main()
