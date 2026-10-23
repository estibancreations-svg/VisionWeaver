# MAPPING — What was done, what system did it, and when

Master map for the VisionWeaver feed. All times America/Chicago.
Format per entry: **date/time — work — system — outcome.**

Retroactive coverage note: this map opened Oct 22 2026. Entries are being backfilled
to Oct 15 2026 (when the work began) conversation by conversation, in the order the
records are uploaded. An item's absence means its record has not been uploaded yet —
not that the work did not happen.

---

## Conversation: Fireside / VisionWeaver production thread (Oct 18–22 2026)

Record: [`conversations/2026-10-18-to-2026-10-22-fireside-visionweaver-thread.md`](conversations/2026-10-18-to-2026-10-22-fireside-visionweaver-thread.md)
Chat: Muse side chat `b5cdf55d-c31d-4639-8194-f96efdaf520e`

### Oct 18 2026
- **Evening — Zapier MCP connected and audited** (Google Drive, Instagram for Business, YouTube; 17 tools) — *Zapier MCP / Jason* — Page capability map established: add = yes, change = mostly, delete = weakest.
- **Evening — Fireside brand pages built new** (Steve's old pages What U Say Shirt's and Estiban Creations left untouched): YouTube channel "Fireside" @firesideClippings (UCpG2BiQDEtEbwvWdfLDaKAw); Instagram @firesideclippings (Business) — *Zapier (YouTube) / instagram-cli (IG)* — Live. Facebook Page parked — Steve hit platform challenges (his side).
- **Evening — Grand's look approved** (render-4) and grandparents ensemble cast with voices (Nannie, Papi, Wai Po, Grand) — *Image generation / Voice service / Steve (approval)* — Locked.

### Oct 18–19 2026
- **Fireside v1 season launch push** — 30 episode videos staged; YouTube uploads private via Zapier `upload_video` (observed platform throttle: 5/day); Instagram reels posted direct — *Zapier MCP / instagram-cli* — At pause: YouTube ep01–ep11 private, IG reels ep01–ep12 live.
- **Oct 19 — Ep29 version pick resolved**: v3 (torch passage first) chosen; ep29.mp4 rebuilt to match — *Steve (pick) / Jason (rebuild)* — Closed; never to be reported open again.

### Oct 20 2026
- **Format v3 locked by Steve**: every episode = Gather → Grand's Explanation (kids ask questions) → the Radio Speech, entire and verbatim → Afterglow. Spec written to the goal workspace — *Steve (format) / Jason (spec)* — The v1 episodes became Radio Speech source assets and marketing material.
- **Kid cast locked**: Nadia (10, question-asker), Theo (8, quiet listener), June (6, settler) — structure Steve's, names/looks/props Jason's design — *Steve / Jason* — Bundles filed.
- **Ep1 v3 job programmed into the VisionWeaver loop** (`jobs/fireside-ep01-v3.json`), publish gate closed (`approved_for_publish: false`) — *Jason / VisionWeaver loop* — Ready pending cast approval.

### Oct 21 2026
- **PRODUCTION PAUSE ordered by Steve** (Fireside + all future production, Ep1 v3 build excepted): crons `fireside-launch-push`, `visionweaver-loop-runner`, `crossroads-part2-keyframes-watch` and hook `visionweaver-queue-ping` disabled and verified — *Muse (scheduling) / Jason* — Nothing deleted; all re-enable on Steve's word. Already-live content untouched.
- **~13:59–14:16 — Character sheets reviewed; cast APPROVED by Steve** ("I remember — were good to go"). Sheets: Nadia, Theo (clean version; an earlier labeled version had invented a trait for Theo and was retired), June, the Room — *Image generation / Steve (approval)* — All six job characters `approved: true`.
- **Ep1 v3 script written** — Gather, Explanation with checked facts (Mar 4–12 1933), Nadia's and June's questions with Grand's answers, the full speech, Afterglow. **Key finding:** the existing ep01 radio audio was only a 47.8-second excerpt; the complete speech (1,931 words) was sourced from American Rhetoric (public domain, transcribed from original audio; cross-checked against Miller Center / Pepperdine) — *Jason (research + writing)* — Script filed in the goal workspace.
- **Voices rendered** — Grand ×10 cues (Homespun Basket), the President ×5 cues covering the entire speech (Solemn Pillar, ≈11.5 min), kid cues ×4 — *VisionWeaver loop (voice stage) / Voice service* — 19 cues total, durations verified.
- **15:09 — Nadia's voice LOCKED by Steve's tap**: hunt sample 8 (`avocado_v2:vd2_r8_rep1k_0033_v068_28k_g5k`) from 8 rendered samples. **June's voice PROVISIONAL** — Jason's pick (sample 5), flagged to Steve, never presented as locked — *Voice service / Steve (pick) / Jason (pick)*.
- **Scene keyframes ×5 generated and visually verified** (Gather, Explain, Listen-wide, Listen-close, Afterglow) — *Image generation / Jason (QC)* — One defect caught and regenerated before animation: first Listen-wide had June with the wrong hair.
- **Animation rendered** — 5 clips × 10.04s, Runway Gen-4.5 image-to-video, through the loop — *VisionWeaver loop / Runway* — ≈600 credits (≈$6). Frame-grab QC passed.
- **EDL generator written** (`build-ep01-v3-edl.py`) — computes the episode timeline, anchors, and per-speaker captions — *Jason (by hand — code)* — The loop has no EDL author for this format; this file is Jason's, and its timing assumptions are where the audio defects below were born.
- **Assembly runs** — the loop's assemble stage (Crossroads EDL assembler) timed out at the system's 1800s cap mid-encode; two further runs were killed by platform restarts. Pre-caption masters survived each time; the caption-burn pass was finished by running the assembler's own command directly — *VisionWeaver loop / Crossroads assembler / Jason (by hand — finishing passes)* — System repair made the same day: loop assemble timeout raised 1800s → 7200s (`stages.py`).
- **QC found two defects; fixed before delivery** — (1) Listen-wide and Afterglow clips drifted: the camera pulled back and invented a different room. Re-animated through the loop with locked-camera prompts (≈240 credits ≈ $2.40; originals kept in `runs/rejected/`). (2) Captions clipped at bottom-left: a field-order bug in the caption style file, fixed in the generator and the generated file (bottom-center) — *Jason (QC) / VisionWeaver loop / Runway* — Re-verified on frame grabs + audio level checks. Total Ep1 v3 animation spend ≈ 840 credits ≈ $8.40.
- **~17:15 — Ep1 v3 delivered to Steve for review** — master `ep01-v3.mp4` (17:34, 1280×720) + playable review page uploaded to the Dropbox hub, `04-Fireside` folder (byte-exact, hash-verified). **Not published** — the publish gate stayed closed — *Dropbox / Jason*.
- **Evening — Steve watched it and flagged defects; Jason's measured re-review CONFIRMED them.** Measured on the delivered file (silence detection + stream probes): dead air at the joins — 7.79s after the Gather, 3.85s before the speech, 10.50s after the speech (beats were padded to whole 10.04s shots and cues were placed by full file length, baked-in silence included); judder — 24fps clips forced to 30fps; loop jumps — the speech rides two 10s clips alternating ≈35 plays each; 431MB file heavy for the Dropbox player. **Provenance stated to Steve plainly**: the pieces were rendered by the systems above; the timing file and the finishing passes were Jason's hand work, and the audio defects live in Jason's timing code — *Steve (review) / Jason (measurement: ffmpeg)* — The earlier "QC passed" had verified stills only; motion and audio timing had not actually been checked. That gap is on the record.
- **18:53 — Steve's decision: STOP AND LEAVE IT HERE.** His words on the proof: a loop of minimal movement — not bad, not the best; it stands as the training point for how he, Jason, and VisionWeaver are supposed to work. Ep1 v3 stays as-is: staged, unpublished, **not rebuilt**. The proposed fix path (speech-trimmed cues, rebuilt timing, native 24fps, more listening angles) is parked with it — *Steve* — Next work moves to the VisionWeaver conversation: launch the actual system and work directly in it.

### Oct 22 2026
- **21:00 — Steve directed this feed**: upload this conversation to the GitHub feed for the system — a mapping of what's been done, what system did it, and when — applicable to everything from here forward and back to when the work began — *Steve (direction)* — This entry and the record beside it are the first upload under the rule.

---

*Backfill status: 1 conversation uploaded (this one). All other conversations since
Oct 15 2026 — main chat and side chats (CEO Dashboard, GrantOS, Crossroads, drops,
and the rest) — are owed to this map and will be added conversation by conversation.*
