#!/usr/bin/env python3
"""Render the Ep1 conversation map as a human doc (md + phone HTML) from the
measured JSON map + the job's locked script text (restores exact punctuation).
Annotations (direction) are authored in ANNOT below, keyed by (seq, phrase_idx);
radio annotations match by substring. Cut points for assembly = marked landings."""
import json, html

MAP = json.load(open("/home/hatch/workspace/visionweaver/loop/jobs/fireside-ep01-v3-conversation-map.json"))
JOB = json.load(open("/home/hatch/workspace/visionweaver/loop/jobs/fireside-ep01-v3.json"))
MD_OUT = "/home/hatch/workspace/goals/fireside-series-production/files/fireside-ep01-conversation-maps.md"
HTML_OUT = "/home/hatch/workspace/goals/fireside-series-production/files/fireside-ep01-conversation-maps.html"

def t(s):
    return f"{int(s//60)}:{int(s%60):02d}"

# restore punctuated phrase text from job script by word count
job_cues = JOB["audio"]["cues"]
for c in MAP["cues"]:
    tokens = job_cues[c["cue_index"]]["text"].split()
    i = 0
    for p in c["phrases"]:
        n = len(p["text"].split())
        p["text"] = " ".join(tokens[i:i+n])
        i += n

# (seq, phrase_idx) -> direction note
ANNOT = {
 (1,2): "▲ Warmth rises through this line — it lands on the next breath:",
 (1,3): "“a true one.” — the promise of the night, given a breath of its own. Her smile lands there.",
 (1,4): "▼ Settles. The kids are on the rug by now; the room quiets into listening.",
 (2,0): "CHECK-PIECE MAP (verified against the approved clip): wide frame, hands open out toward the kids.",
 (2,1): "Hand settles open on her lap — plain, placing the time.",
 (2,2): "Head tilts, eyes drop — telling turns into remembering; the voice thins on “story.” Then a full second of held quiet before “Times were hard.”",
 (2,6): "Explainer's beat — a small head-shake on “doesn't keep your money in a box.”",
 (2,9): "Gesture widens — “the whole town” opens her hands slightly.",
 (2,10): "▼ Pace eases into the plain-fact cadence; hands still by “an ordinary day.”",
 (3,0): "▼ Temperature drops — the turn of the story. Her face shadows.",
 (3,2): "The one quickened passage — “everybody ran” — the kids lean in.",
 (3,6): "Finality. A slow head-shake as the doors close.",
 (4,1): "The name lands with its own weight — a 1.4-second held pause follows before “He'd only had the job eight days.”",
 (4,4): "Lightens — “a bank holiday, he called it” carries a near-smile; the kids can almost smile back.",
 (4,6): "Counting rhythm — “one by one” — small nods on the beat.",
 (5,1): "▲ PEAK of the explanation — “no President had ever done,” set up by a 1.1-second pause.",
 (5,4): "Direct address — “the way I'm talking to you” — her eyes move from kid to kid. The most intimate beat in the scene.",
 (5,6): "Three-part cadence begins: what happened / what he had done / what would happen next — a finger-count rhythm.",
 (6,0): "SHIFT → NADIA. A child's quick interruption — no pause before it. Grand turns to her; the room's attention moves with the voice.",
 (7,0): "Affirmation first — she names her: “That's the right question, Nadia.” A nod to Nadia alone.",
 (7,3): "Warmth peak of the answer — “Neighbors helped neighbors.”",
 (7,5): "The week unrolls — Monday, Tuesday, the little places — counting cadence again, ▼ soft close.",
 (8,0): "SHIFT → JUNE. The smallest voice; the room's energy drops to her level and Grand turns down toward her.",
 (9,2): "THESIS of the episode — “That's why his voice mattered” — lands after a 1.3-second held pause.",
 (9,4): "“The way we're sitting now” — she gestures at the room itself; the parallel lands.",
 (9,5): "▼▼ THE HUSH — the longest pause in the beat (1.56s) sits inside this line. Then the handoff:",
 (9,6): "SHIFT → THEO at the radio — “turn the dial for Grand, love.” The dial glow comes up; the scene hands itself to the Radio.",
 (15,0): "Staccato — “Slow. Plain.” Two-word beats with air between them; Grand is savoring it.",
 (15,6): "The truth mechanism — “they believed him about the rest.” Level, no triumph.",
 (15,9): "▲ Gentle triumph — “to put their money back in.” The room exhales.",
 (16,1): "THE LESSON, step one — “fear grows in the dark.”",
 (16,2): "Step two, after a 1.4-second held pause — “it shrinks when somebody turns on a light.”",
 (16,3): "Step three — “and tells the truth plainly.” Her hands fold. This is the episode's thesis in Grand's own words.",
 (17,0): "SHIFT → NADIA + her notebook. ECHO: she quotes the Radio's close (15:30, “Together we cannot fail”) back into the room — the system marks this as an echo pair.",
 (18,0): "SHIFT → JUNE — the release. “He sounded like a grandpa” — the smallest, fastest cue in the episode; warmth breaks open.",
 (19,0): "Grand's soft laugh lives here — “He did, didn't he?”",
 (19,1): "The bedtime question, delivered slowly — pauses of 1.3 seconds — an invitation, not a quiz.",
 (19,5): "Goodnights spaced 1.7 and 1.7 seconds apart — each name gets its own beat. Fire at its lowest; the episode settles toward dark.",
}
RADIO_ANNOT = [
 ("let me state the simple fact", "LANDING (after a 1.1s held pause) — the speech settles into teaching. The room goes fully still."),
 ("undermined confidence on the part of the public", "The diagnosis. In the close listening shot, June leans into Grand's side."),
 ("no sound bank is a dollar worse", "REASSURANCE PEAK — Grand's hand rests on June's shoulder (listen-close material)."),
 ("the phantom of fear will soon be laid", "LANDING (after a 0.94s held pause) — the room's stillest stretch so far."),
 ("under the mattress", "The speech's most quoted sentence. A tiny smile from Grand — she knows this line."),
 ("Confidence and courage are the essentials", "CREED — the speech names its own thesis."),
 ("Let us unite in banishing fear", "The call. Nobody moves."),
 ("Together we cannot fail", "CLOSE of the speech — and the episode's echo point: Nadia repeats this line at 16:34. Hold the room in full stillness, then air before the Afterglow."),
]

BEAT_TITLES = {
 "1-gather": "BEAT 1 — THE GATHER (0:00–0:24)",
 "2-explanation": "BEAT 2 — THE EXPLANATION (0:24–3:59)",
 "3-radio-speech": "BEAT 3 — THE RADIO SPEECH (3:59–15:31) — the entire first fireside chat, verbatim",
 "4-afterglow": "BEAT 4 — THE AFTERGLOW (15:31–17:07)",
}
SHOT_FOR_BEAT = {
 "1-gather": "SHOT 0 — GATHER (locked-off wide). Kids settle during Grand's breaths; her hands open on “a true one.” Fire and radio in frame the whole beat.",
 "2-explanation": "SHOT 1 — EXPLAIN (locked-off). The workhorse shot: Grand + kids in one composition for the whole beat. Her gesture map is the phrases below; the kids' questions play in the same frame — turns read through her gaze and their bodies, never a camera move.",
 "3-radio-speech": "SHOTS 2 + 3 — LISTEN WIDE / LISTEN CLOSE (both locked-off). Dial glow up from the handoff. Inside the beat: breathing, fire, dial glow ONLY — reactions happen at the marked landings and nowhere else. Assembly cuts wide↔close ON the landings, never mid-phrase — the cut points are the map's gift to the assembler.",
 "4-afterglow": "SHOT 4 — AFTERGLOW (locked-off). Fire lower. Nadia's notebook at 16:34; June's release at 16:39; the goodnights dim the frame toward dark.",
}

md = []
md.append("# Fireside Ep 1 — CONVERSATION MAPS (v3, photorealistic run)")
md.append("")
md.append("Episode: **“On the Bank Crisis” — FDR's First Fireside Chat (1933)**. Built Oct 23, 2026, under Steve's production order: **conversation first → images → video**.")
md.append("")
md.append("**What this is:** every line of the episode, in performance order, with its breaths, pauses, emphasis points and character shifts **measured from the rendered audio** (ffmpeg silence analysis on the actual cue files — not estimated). Phrase times are the script's phrases aligned across those measured breaths at each cue's own pace. The full machine-readable map (every phrase, every pause) lives with the VisionWeaver job: `visionweaver/loop/jobs/fireside-ep01-v3-conversation-map.json`.")
md.append("")
md.append("**Totals:** 19 cues · 2,551 words · 17:07 of conversation (Gather 0:24 · Explanation 3:35 · Radio Speech 11:32 · Afterglow 1:36).")
md.append("")
md.append("**How to read it:** ▲ the voice swells · ▼ the voice drops/softens · **SHIFT** attention or speaker changes · **LANDING** a phrase that arrives after a held pause of ~0.9s or more — these landings are also the assembler's cut points. Direction notes say what the picture does at that moment; everything not noted is stillness, breathing, firelight.")
md.append("")
md.append("**The rule the maps enforce (Steve, Oct 23 2026):** motion is written against the speech — who is talking, where the voice swells or drops, when the scene shifts from character to character. No voice is ever laid under finished animation again.")
md.append("")

cues = MAP["cues"]
beat_ranges = {"1-gather": (0, 1), "2-explanation": (1, 9), "3-radio-speech": (9, 14), "4-afterglow": (14, 19)}
html_beats = []
for beat, (a, b) in beat_ranges.items():
    md.append(f"## {BEAT_TITLES[beat]}")
    md.append("")
    md.append(f"*{SHOT_FOR_BEAT[beat]}*")
    md.append("")
    hb = [f"<h2>{html.escape(BEAT_TITLES[beat])}</h2><p class='shot'>{html.escape(SHOT_FOR_BEAT[beat])}</p>"]
    for c in cues[a:b]:
        head = f"**{t(c['ep_start'])} — {c['character']}** · {c['duration']}s · {len(c['phrases'])} breaths"
        md.append(head)
        md.append("")
        hb.append(f"<div class='cue'><div class='cuehead'>{t(c['ep_start'])} — {html.escape(c['character'])} · {c['duration']}s</div>")
        for i, p in enumerate(c["phrases"]):
            line = f"- `{t(c['ep_start']+p['start'])}` {p['text']}"
            note = ANNOT.get((c["seq"], i))
            if c["character"] == "The Radio":
                for sub, n in RADIO_ANNOT:
                    if sub.lower() in p["text"].lower():
                        note = n
                        break
            if note:
                line += f"  \n  → {note}"
            md.append(line)
            hb.append(f"<p class='ph'><span class='ts'>{t(c['ep_start']+p['start'])}</span> {html.escape(p['text'])}"
                      + (f"<span class='note'>→ {html.escape(note)}</span>" if note else "") + "</p>")
        md.append("")
        hb.append("</div>")
    html_beats.append("".join(hb))

md.append("## What the maps change when the run fires")
md.append("")
md.append("- **Images:** each shot's still is framed from its beat map above — who speaks, who reacts, where the weight sits.")
md.append("- **Video:** the five shot prompts in the VisionWeaver job now carry this direction with the camera locked off — gestures on the marked phrases, stillness in the pauses, reactions only at landings.")
md.append("- **Assembly:** cuts land on phrase boundaries and marked landings — never mid-phrase, never in a pause's middle. The dead-air and loop-jump defects of the parked cartoon build are designed out here, at the map level.")
md.append("- **Echo pair (system-marked):** the Radio's close “Together we cannot fail” (15:30) ↔ Nadia's notebook line (16:34). The Afterglow only works if the speech's close is given full stillness — the map protects it.")
md.append("")
md.append("Voices: Grand — Homespun Basket · The Radio — Solemn Pillar · Nadia — locked (Steve's pick, sample 8) · June — provisional (Jason's pick; swaps free). All 19 cues already rendered; voice cost for the run is $0.")
open(MD_OUT, "w").write("\n".join(md))

css = """body{font-family:-apple-system,system-ui,sans-serif;margin:0;padding:16px;background:#171310;color:#f2e9dd;line-height:1.45}
h1{font-size:21px}h2{font-size:17px;margin-top:28px;color:#ffcf99}.shot{color:#cbb99e;font-style:italic}
.cue{background:#221c16;border-radius:10px;padding:10px 12px;margin:12px 0}.cuehead{font-weight:700;margin-bottom:6px}
.ph{margin:5px 0}.ts{color:#a78f6d;font-variant-numeric:tabular-nums;margin-right:6px}.note{display:block;color:#ffcf99;margin:2px 0 6px 0}
p.intro{color:#e6d9c4}"""
intro = ("<h1>Fireside Ep 1 — Conversation Maps</h1>"
         "<p class='intro'>Conversation first → images → video. Every line in performance order, with breaths, pauses, "
         "emphasis and character shifts measured from the rendered audio. ▲ voice swells · ▼ voice drops · SHIFT = speaker/attention change · "
         "LANDING = a phrase arriving after a held pause — also the assembler's cut points. Totals: 19 cues · 2,551 words · 17:07 of conversation.</p>")
open(HTML_OUT, "w").write(f"<!doctype html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>Fireside Ep1 Conversation Maps</title><style>{css}</style></head><body>{intro}{''.join(html_beats)}</body></html>")
print("wrote", MD_OUT)
print("wrote", HTML_OUT)
