# Claude Finished Version — master system app

Single-file app (`index.html`). All 33 pages built, plus Learn and Connections. Demo and Blank modes, local sign-in, live clock, Gate 2 (type APPROVED), THELMA propose-only to the Guild queue, Hold Queue, Visual Views, and a learning path.

Data is stored per account in this browser only. The app does not call Supabase or Vercel; the sandbox that hosts it blocks outside connections. Supabase wiring needs the owner's credential step.

Tests: `test.js` (Playwright). Run: `node test.js /absolute/path/to/index.html`. Last result: 65 of 65 passed on two runs.

See `../MANUAL.md` for the full reference.
