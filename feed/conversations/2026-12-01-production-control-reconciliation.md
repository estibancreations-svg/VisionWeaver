# VisionWeaver production control reconciliation

December 1, 2026 · Estiban Creations

The [Meta workup](https://meta.ai/share/c/E7iFmINezC?utm_source=ios_cl) describes a blocker board, fix links, a shared approvals queue, credit controls and a completion log. Both file paths it reported as added returned 404 from the default branches. This record captures the reusable work and the acceptance evidence for the existing VisionWeaver loop.

## Reuse across the hubs

| Hub | Existing work and how it applies |
| --- | --- |
| VisionWeaver | The [production loop](../../system/SYSTEM.md) owns cast, voice, animation, assembly and the publish hold. The [2.0 reference UI](../../visionweaver-2.0/README.md) already shows seven preflight checks and a Hold Queue. Its local preflight and cost display are design references for the deployed job view. |
| CEO Dashboard, Prime, C-Suite and Design Studio | CEO Dashboard is the front door. Its Render launch currently redirects `/systems/visionweaver` to Prime, and its Avatar Engineering route responds separately. [Dashboard PR #68](https://github.com/estibancreations-svg/MASTER_CEO_DASHBOARD/pull/68), [Prime PR #3](https://github.com/estibancreations-svg/VisionWeaver-Prime/pull/3) and the [Render tracker](https://chatgpt.com/space/page_e91dca1c6bd48191b04066ead7d1d750) track these surfaces, C-Suite authentication and the Design Studio handoff. The scoped production-view decision and owner-session acceptance remain open. |
| Research, Drive and production archive | The [Research Hub lineage](https://github.com/estibancreations-svg/VisionWeaver-Research-and-Construct-Outlines-/blob/236ca21/VERSIONS.md) and Fireside Runway archive establish Runway as the media layer. The [Fireside Drive episode folder](https://drive.google.com/drive/folders/1YT2BMB9obJwVQMkqOoFKX4hsUTCD_zfm) holds the loop-test master. The [creative archive](https://github.com/estibancreations-svg/Estiban-Creative-Production-Archive) holds published Sites snapshots and the Discovery E01 package. Discovery E01 and the Fireside loop test are distinct assets. |
| THELMA, Master System Buildout and Supabase | [THELMA](https://github.com/estibancreations-svg/-THELMA-AI) already has a propose-only governance and monitoring contract. The Master Dashboard project already has `production_jobs`, `workspace_jobs`, `workspace_job_events`, `vw_review_decisions`, `vw_book_approvals`, `vw_integration_receipts` and `resource_usage_events`. This audit found three research and three outline book approvals and no rows in the queried `production_jobs`, `vw_review_decisions` or `vw_integration_receipts` tables. Confirm which existing queue and policy owns dispatch for the chosen surface before wiring any automatic start. |
| Sites and launcher | The VisionWeaver Weekly Tracker, Novella Studio, Discovery Series Studio, Creative Works Registry and Systems Desktop already exist as companion surfaces. They can reference the verified production receipt and job link when available. Database ownership and write-back for these companions were outside this check. |

## Fireside acceptance evidence

- Source: existing `ep01-looptest.mp4` master in Drive, 47.833 seconds, H.264 video and AAC audio, SHA-256 `6e0b28b08f5308673c8b9a78d00869abec47e70e9989f1f7b9b0f55a0fe79b04`. The local test used a frame, an audio track and a five-second motion excerpt derived from that master with FFmpeg. These are offline test inputs.
- With the motion excerpt absent, preflight returned `missing_cached_clip` with the expected path. No cast, voice, animation or assembly stage started. Restoring the excerpt allowed cast, voice, cached animation and fresh FFmpeg assembly to pass. The subsequent run reused the existing master and recorded the same checksum, `154274a24229d03449069533c727cb58735e4f1cb8b0451b04e6e8db5ec126f7`. The assembled file decoded successfully. Both successful runs recorded zero animation credits and held publication.
- Render returned 200 for Dashboard health, the launch and Avatar Engineering routes, and both media readiness endpoints. Anonymous assembly returned 401 `production_sign_in_required`. The offline run establishes loop behavior and local receipts. Live job dispatch, completion events after signing back in, the deployed worker's ability to read the source, and notification delivery are open.

## Corrected production blockers

- Crossroads Part 1 is approved and finished in the [committed production log](../../projects/creative-ip/crossroads-of-identity/production/book-01-convergence/episode-01-the-news/approvals-log.md). Part 2 has four first-batch approvals and eleven second-batch frames logged for selection. A previously recorded S10 Runway result was retrievable. Confirm the selected assets and versioned worker-accessible locations before any paid dispatch.
- The existing Fireside editor graph is available. The app server's access to its published Dev endpoint version remains unverified. The board should display those facts independently. Runway invocation status, expected outputs, node errors, persistent media and credit receipts all belong to the same scene record.
- The current Avatar State query still shows `32_VIEW_MASTER` at 0/32. The [Gate 0 record](../../docs/reviews-2026-11-09/05-gate-0-status-2026-11-09.md) tracks the C-Suite binding, the BOY-001 RAIN v02 evidence bundle and canonical release confirmation.

The next acceptance is one signed-in staging job using the existing Fireside fixture and the selected dispatch path. Confirm the blocker link opens the exact input, the job resumes once, the completion event survives a new session, and the assistant and approval view report the same state. Hold publishing and paid rendering while that path is being verified.
