#!/usr/bin/env python3
"""Apply the conversation map to the Ep1 v3 loop job: locked-off, map-written
motion prompts on all 5 shots + map references. Backs up the job first."""
import json, shutil

JOB = "/home/hatch/workspace/visionweaver/loop/jobs/fireside-ep01-v3.json"
shutil.copy(JOB, JOB + ".bak-20261023-premap")
job = json.load(open(JOB))

LOCK = ("Completely static locked-off camera: no zoom, no pan, no tilt, no reframing — "
        "the framing, the room, the furniture and every object stay exactly as in the image "
        "for the whole shot. ")

PROMPTS = [
    LOCK + ("Living motion only, written against the conversation map (Beat 1): the three children settle "
            "onto the rug during the opening breaths, coats and shoes coming off; Grand's hands open toward "
            "them as she welcomes them in, her smile landing on 'a true one'; by the last breath the room has "
            "quieted into listening. Fire flickering gently, vintage radio waiting on the side table."),
    LOCK + ("Motion written against the conversation map (Beat 2): Grand tells the story with small true "
            "gestures — hands opening out as she begins, one hand settling open on her lap for the plain facts, "
            "a small head-shake at the bank keeping no money in a box, hands widening slightly at 'the whole town'; "
            "at 'before your Grand was even a story' her head tilts and her eyes lower — telling turning to "
            "remembering — then a held stillness. When the oldest girl asks her question, Grand turns to her and "
            "nods; when the youngest asks, Grand turns down toward her; the boy stays quiet between them, listening. "
            "Warm lamplight, fire flicker, no repeated loop gesture."),
    LOCK + ("Only subtle living motion under the Radio Speech (Beat 3, wide): the fire flickering gently, the "
            "wooden radio's dial glowing amber, the children breathing softly, Grand still in her chair. The room "
            "stays fully still through the speech; the only reactions are the conversation map's marked landings "
            "and nowhere else. No gesture repeats."),
    LOCK + ("Close listening shot under the Radio Speech (Beat 3): the quiet boy's and youngest girl's faces in "
            "firelight, Grand's hand resting near, the radio's dial glowing soft. Small true reactions ONLY at the "
            "conversation map's marked landings — the youngest leans into Grand's side at 'undermined confidence', "
            "Grand's hand rests on her shoulder at 'no sound bank is a dollar worse off', full stillness at "
            "'Together we cannot fail'. Otherwise breathing and firelight only."),
    LOCK + ("Afterglow (Beat 4): the fire lower and gentler. Nadia closes her notebook on her line; June, sleepy "
            "against the chair arm, delivers hers; Grand answers with a soft laugh, then gives the bedtime question "
            "slowly, with long pauses, and speaks each goodnight on its own beat — Nadia, Theo, June — as the frame "
            "settles toward dark. No repeated loop gesture."),
]
MAPS = [
    "conversation map seq01 (Gather)",
    "conversation map seq02–seq09 (Explanation + both questions)",
    "conversation map seq10–seq14 (Radio Speech) — wide; cuts to close shot land on map landings only",
    "conversation map seq10–seq14 (Radio Speech) — close; reactions only at map landings",
    "conversation map seq15–seq19 (Afterglow + goodnight)",
]
for i, shot in enumerate(job["shots"]):
    shot["prompt"] = PROMPTS[i]
    shot["map"] = MAPS[i]

job["conversation_map"] = "~/workspace/visionweaver/loop/jobs/fireside-ep01-v3-conversation-map.json"
job["conversation_map_doc"] = "~/workspace/goals/fireside-series-production/files/fireside-ep01-conversation-maps.md"
job["production_order"] = ("conversation -> images -> video (Steve, Oct 23 2026): script + voices locked and "
                           "mapped first; images framed per beat from the map; video motion written against the "
                           "speech (vibrato, shifts). Camera locked off on every shot per Steve's approval.")
json.dump(job, open(JOB, "w"), indent=1, ensure_ascii=False)
print("job updated; shots:", len(job["shots"]))
for i, s in enumerate(job["shots"]):
    print(i, s["prompt"][:110], "...")
