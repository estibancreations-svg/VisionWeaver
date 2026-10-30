#!/usr/bin/env python3
"""Build the Fireside Ep1 v3 EDL + captions from rendered assets.

Run AFTER: all audio cues exist (Grand, Radio, Nadia, June) in the goal
audio dir AND the 5 animated clips exist in the loop runs dir.
Fails loudly listing anything missing. Timeline is computed from ACTUAL
probed durations; audio events anchor to the shot that contains their
start. Captions: one .ass, per-speaker colors (Radio = amber/gold).
"""
import json
import math
import subprocess
import sys
from pathlib import Path

HOME = Path.home()
AUDIO = HOME / "workspace/goals/fireside-series-production/files/fireside-audio"
CLIPS = HOME / "workspace/visionweaver/loop/runs"
EDL_OUT = HOME / "workspace/visionweaver/loop/jobs/fireside-ep01-v3-edl.json"
CAP_OUT = AUDIO / "ep01v3-captions.ass"

GAP = 0.5        # between cues inside a beat
BEAT_GAP = 1.0   # between beats
RADIO_GAP = 0.25 # between speech chunks

# beat -> (clip ids in rotation, [(cue file, speaker)])
BEATS = [
    ("gather", ["v3-ep01-gather"], [
        ("ep01v3-grand-gather.mp3", "Grand"),
    ]),
    ("explain", ["v3-ep01-explain"], [
        ("ep01v3-grand-explain-1.mp3", "Grand"),
        ("ep01v3-grand-explain-2.mp3", "Grand"),
        ("ep01v3-grand-explain-3.mp3", "Grand"),
        ("ep01v3-grand-explain-4.mp3", "Grand"),
        ("ep01v3-nadia-question.mp3", "Nadia"),
        ("ep01v3-grand-answer-nadia.mp3", "Grand"),
        ("ep01v3-june-question.mp3", "June"),
        ("ep01v3-grand-answer-june.mp3", "Grand"),
    ]),
    ("radio", ["v3-ep01-listen-wide", "v3-ep01-listen-close"], [
        ("ep01v3-radio-1.mp3", "Radio"),
        ("ep01v3-radio-2.mp3", "Radio"),
        ("ep01v3-radio-3.mp3", "Radio"),
        ("ep01v3-radio-4.mp3", "Radio"),
        ("ep01v3-radio-5.mp3", "Radio"),
    ]),
    ("afterglow", ["v3-ep01-afterglow"], [
        ("ep01v3-grand-afterglow-1.mp3", "Grand"),
        ("ep01v3-grand-afterglow-2.mp3", "Grand"),
        ("ep01v3-nadia-afterglow.mp3", "Nadia"),
        ("ep01v3-june-afterglow.mp3", "June"),
        ("ep01v3-grand-goodnight.mp3", "Grand"),
    ]),
]

# cue file -> spoken text (for captions). Radio text is read from the
# script file at build time so captions match the render source exactly.
TEXTS = {
    "ep01v3-grand-gather.mp3": "Come in close, my loves. Coats off, shoes off, right here on the rug. Tonight the radio has a story for us — a true one. It's about a night when a whole country sat by their radios, just like this, and listened.",
    "ep01v3-grand-explain-1.mp3": "This happened a long, long time ago, in the spring of 1933, before your Grand was even a story. Times were hard. Many people had no work, and many had no money to spare. Now, most folks kept what little money they had in a bank. And a bank doesn't keep your money in a box in the back. It lends it out — to a farmer for seed, to a family for a house — and that's how the money helps the whole town. But that means the bank only keeps a little bit of cash in the building, just enough for an ordinary day.",
    "ep01v3-grand-explain-2.mp3": "Then people got frightened. Word went around that the banks might not be safe, and everybody ran to take their money out at the same time. Imagine the whole town lining up at one little door, all on the same morning. Even a good, honest bank doesn't keep enough cash for that. So bank after bank had to close its doors.",
    "ep01v3-grand-explain-3.mp3": "Right in the middle of it, the country got a new President — Franklin Roosevelt. He'd only had the job eight days. First, he closed every bank in the country for a few days — a bank holiday, he called it — so everyone could take a breath. Then his helpers checked every bank, one by one, to see which were strong and which needed help.",
    "ep01v3-grand-explain-4.mp3": "And then, on a Sunday night, he did something no President had ever done. He sat down in front of a radio microphone, and he talked to the whole country at once — not in fancy Washington words, but in plain words, the way I'm talking to you — and he explained the whole thing: what happened, what he had done, and what would happen next.",
    "ep01v3-nadia-question.mp3": "But Grand — if the banks were closed, how did people buy food?",
    "ep01v3-grand-answer-nadia.mp3": "That's the right question, Nadia. For those few days, shops gave people credit — you took your bread and your milk, and you paid when the banks opened again. Neighbors helped neighbors. And it was only a few days, because the President's plan had the strong banks opening again that very week — the biggest cities on Monday, more towns on Tuesday, and the little places after that.",
    "ep01v3-june-question.mp3": "Were the people scared, Grand?",
    "ep01v3-grand-answer-june.mp3": "They were, June. Grown people, scared about the money they'd saved their whole lives. That's why his voice mattered. He wasn't scolding them. He was sitting with them, the way we're sitting now. So hush — let's listen to him tell it himself. Theo, turn the dial for Grand, love.",
    "ep01v3-grand-afterglow-1.mp3": "Well. Did you hear how he talked? Slow. Plain. Not one fancy word he didn't explain. He told the people the truth — that some banks would not open again, and he didn't hide it — and because he told the truth about the hard part, they believed him about the rest. And the very next morning, do you know what happened? People lined up again — but this time, to put their money back in.",
    "ep01v3-grand-afterglow-2.mp3": "That's the thing I want you to carry from this night: fear grows in the dark, and it shrinks when somebody turns on a light and tells the truth plainly. When you're scared — of anything — ask for the true story, all of it, and listen the whole way through, the way you just did.",
    "ep01v3-nadia-afterglow.mp3": "He said, \"Together we cannot fail.\" I wrote that one down.",
    "ep01v3-june-afterglow.mp3": "I wasn't scared. He sounded like a grandpa.",
    "ep01v3-grand-goodnight.mp3": "He did, didn't he? All right, my loves. One question to take to bed with you: when somebody you love is frightened, what true thing could you say to help them feel brave? Think on it in your sleep. Goodnight, Nadia. Goodnight, Theo. Goodnight, June.",
}


def dur(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "format=duration", "-of", "csv=p=0", str(path)],
                       capture_output=True, text=True)
    return float(r.stdout.strip())


def radio_texts():
    sp = (HOME / "workspace/goals/fireside-series-production/files/"
          "fireside-ep01-v3-script.md").read_text()
    beat3 = sp.split("## BEAT 3")[1].split("## BEAT 4")[0].split("\n", 1)[1]
    paras = [p.strip().replace("\n", " ") for p in beat3.split("\n\n") if p.strip()]
    paras[1] = paras[0] + " " + paras[1]
    paras = paras[1:]
    # match the cue split used in the job: [0:2]+split, then 4, 9, 13
    groups = [[paras[0], paras[1]], [paras[2], paras[3]],
              paras[4:9], paras[9:13], paras[13:]]
    return {f"ep01v3-radio-{i}.mp3": " ".join(g) for i, g in enumerate(groups, 1)}


def main():
    texts = dict(TEXTS)
    texts.update(radio_texts())
    missing = []
    for _, clips, cues in BEATS:
        for c in clips:
            if not (CLIPS / f"{c}.mp4").exists():
                missing.append(f"clip {c}.mp4")
        for f, _ in cues:
            if not (AUDIO / f).exists():
                missing.append(f"audio {f}")
    if missing:
        print("MISSING:\n" + "\n".join(missing))
        sys.exit(1)

    shots, audio, events = [], [], []  # events: (start, dur, speaker, text)
    t = 0.0
    shot_starts = []
    for beat, clips, cues in BEATS:
        gap = RADIO_GAP if beat == "radio" else GAP
        seg_start = t
        cur = t + 0.3  # small lead-in before the first cue of each beat
        placed = []
        for f, speaker in cues:
            d = dur(AUDIO / f)
            placed.append((cur, f, speaker, d))
            cur += d + gap
        seg_end = cur - gap + 0.8  # trailing breath, covered by picture
        # picture: rotate clips until the segment is covered
        i = 0
        pt = seg_start
        while pt < seg_end - 0.01:
            cid = clips[i % len(clips)]
            cd = dur(CLIPS / f"{cid}.mp4")
            sid = f"{beat}-{i+1:02d}"
            shots.append({"id": sid, "file": f"{cid}.mp4", "duration": round(cd, 3)})
            shot_starts.append((sid, pt, cd))
            pt += cd
            i += 1
        for start, f, speaker, d in placed:
            # find the shot containing start
            sid, off = None, 0.0
            for s_id, s_start, s_dur in shot_starts:
                if s_start <= start < s_start + s_dur:
                    sid, off = s_id, start - s_start
                    break
            audio.append({"file": f, "anchor": {"shot": sid, "offset": round(off, 3)},
                          "gain": 1.0, "label": f"{speaker}: {f}"})
            events.append((start, d, speaker, texts[f]))
        t = pt  # picture is continuous concat — no gaps between beats

    # captions .ass
    def ts(sec):
        h = int(sec // 3600); m = int((sec % 3600) // 60); s = sec % 60
        return f"{h}:{m:02d}:{s:05.2f}"
    styles = {
        "Grand": "Style: Grand,Georgia,34,&H00F5EBDC,&H00000000,&H80000000,&H00000000,0,0,0,0,100,100,0,0,1,2,0,2,40,40,36,1",
        "Radio": "Style: Radio,Georgia,36,&H003FB6E8,&H00000000,&H80000000,&H00000000,-1,0,0,0,100,100,0,0,1,2,0,2,40,40,36,1",
        "Nadia": "Style: Nadia,Georgia,34,&H00E6E6FA,&H00000000,&H80000000,&H00000000,0,0,0,0,100,100,0,0,1,2,0,2,40,40,36,1",
        "June": "Style: June,Georgia,34,&H00D8F4FF,&H00000000,&H80000000,&H00000000,0,0,0,0,100,100,0,0,1,2,0,2,40,40,36,1",
    }
    lines = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1280", "PlayResY: 720", "",
             "[V4+ Styles]",
             "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding"]
    lines += list(styles.values())
    lines += ["", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    for start, d, speaker, text in events:
        words = text.split()
        per = 7
        chunks = [" ".join(words[i:i+per]) for i in range(0, len(words), per)]
        step = d / max(len(chunks), 1)
        for j, ch in enumerate(chunks):
            lines.append(f"Dialogue: 0,{ts(start + j*step)},{ts(start + (j+1)*step)},{speaker},,0,0,0,,{ch}")
    CAP_OUT.write_text("\n".join(lines) + "\n")

    edl = {
        "title": "Fireside Ep 1 v3 — On the Bank Crisis",
        "output": {"width": 1280, "height": 720, "fps": 30},
        "shots": shots,
        "audio": audio,
        "captions": str(CAP_OUT),
    }
    EDL_OUT.write_text(json.dumps(edl, indent=1))
    total = shot_starts[-1][1] + shot_starts[-1][2]
    print(f"EDL written: {len(shots)} shots, {len(audio)} audio events, "
          f"picture {total:.1f}s, captions {CAP_OUT.name}")


if __name__ == "__main__":
    main()
