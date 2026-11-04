# Claude Finished Version — master system app

Single-file app (`index.html`) with all 33 pages built, Demo and Blank modes, local sign-in, live ticker, Gate 2 (type APPROVED), THELMA propose-only to the Directors Guild queue, Hold Queue, Visual Views, honest health states.

Data: stored per account in this browser only. Supabase and Vercel are not called from the app; the sandbox that hosts it blocks outside connections. Supabase wiring still needs the owner's credential step.

Tests: `test.js` (Playwright). Run: `node test.js /absolute/path/to/index.html`. Last result: 60 of 60 passed on two runs.
