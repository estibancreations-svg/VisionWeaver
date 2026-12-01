# VisionWeaver Render acceptance

The CEO Dashboard is the staging entry point. Its Avatar Engineering route uses the Master Dashboard Supabase project. Render serves the companion Director Studio from the Design Studio repository. The hosted Director Studio artifact is byte-identical to the canonical source build, as recorded in the Design Studio provenance file.

- [Dashboard staging](https://master-ceo-dashboard-staging.onrender.com/systems/visionweaver/avatar-engineering)
- [Director Studio staging](https://estiban-design-studio-staging.onrender.com/director)
- [Expired-link repair and artifact provenance](https://github.com/estibancreations-svg/DESIGN_STUDIO/commit/b5203496a7327d044eaede7b0b0b809bcb58381c)
- [Design Studio Render deployment](https://dashboard.render.com/web/srv-dc1qj2l6e07s73e3o73g/deploys/dep-dc75g1mq1p3s73e2o28g)

The existing Fireside job is the basis of the portable acceptance run. `python3 system/loop/verify-reuse.py` uses a synthetic cached shot and tone on disk. It executes the original cast, voice, animation-reuse, and FFmpeg assembly stages. It verifies an H.264/AAC master, a byte-identical second run, zero generation credits, a controlled failure with a missing input, and a closed publish gate. Run it on a host with Python 3, FFmpeg and FFprobe. This fixture certifies the local execution path. Live authenticated dispatch, existing production asset recovery, Runway generation, and publish approval have separate acceptance checks.

The production worker must own one dispatch per job. The existing Supabase studio and orchestrator schedules are active. Confirm their exact job ownership and delivery receipts before adding any Render worker or scheduler. For Crossroads mode, an approved assembler installation can be passed through `VISIONWEAVER_ASSEMBLER_PATH`. Reuse existing footage and preserve the Shot 02 gate through Avatar State and the locked Continuity Capsule.
