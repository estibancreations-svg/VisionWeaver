# Master System Build Out Live — Replication Kit

## What this is
The one VisionWeaver working system: a single-page app with all 33 pages from the master map, plus a Learn page and a Connections page. It runs in the browser and keeps each account's records in that browser.

- Live app: https://claude.ai/artifact/1tJTq1QK8U4e3FGsj37nvy
- Source: `app/index.html` (branch `claude-finished-version`)
- Tests: `app/test.js` (65 of 65 passed on two runs)

## Where to start
1. `TUTORIALS/walkthrough.md` — eight-lesson learning path, start to finish (same lessons as the Learn page in the app).
2. `USER-GUIDE.md` — what each page does and how to use it.
3. `MANUAL.md` — the full reference: data, wiring status, testing, troubleshooting.
4. `TUTORIALS/how-to-guides.md` — short recipes, one task each.

## Decisions and design
- `DECISIONS.md` — locked decisions. Read these before changing anything.
- `AI-ASSISTANT.md` — THELMA is propose-only; approvals go to the Directors Guild.
- `DATABASE.md` — the data shape of the earlier server build (reference only; the current app stores data in the browser).
- `CONNECTIONS.md` — connection inventory and status.
- `ROADMAP.md` — open items.

## Demo vs Blank
- **Demo:** real work labelled Real, plus a labelled Sample set.
- **Blank:** nothing from the sample set. Only what the user adds.

## Data home (not wired)
- Supabase "Master Dashboard" holds the production data. The app does not call it. Wiring needs the owner's credential step and a server, per DECISIONS.md item 7.
- Supabase "MASTER_CEO_DASHBOARD" holds the page registry, projects, release gates and initiatives. Several app records were taken from it as Real.

## Known issue (resolved 2026-11-02)
Sign-up and sign-in failed on an earlier build because its accounts were not saved where the sign-in screen implied. The current app says plainly that accounts live in its own browser storage, and the walkthrough starts with account creation.
