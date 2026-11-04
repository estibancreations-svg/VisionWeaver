# Manual: VisionWeaver Master System (Claude Finished Version)

This is the full reference. It covers what the app is, how to open it, how data is kept, what is wired and what is not, how it was tested, and how to fix common problems. For learning, start with `TUTORIALS/walkthrough.md`. For what each page does, read `USER-GUIDE.md`.

---

## 1. What this is

A single-page working app with 33 pages from the master map, plus a Learn page and a Connections page. It runs in the browser. You can open it, sign up, add work, and move it through approvals.

**Location**
- Live app: https://claude.ai/artifact/1tJTq1QK8U4e3FGsj37nvy (private to its owner until shared from the Share menu)
- Source: branch `claude-finished-version` of the VisionWeaver repo, file `master-system-build-out-live/app/index.html`
- Tests: `master-system-build-out-live/app/test.js`

---

## 2. Opening and signing in

1. Open the live link.
2. On first use, choose **Create account**. Enter an email and a password of at least 8 characters.
3. Later, choose **Sign in** and enter the same details.

**Important**
- Accounts are stored in the browser you use. Another browser or device starts with no accounts.
- A Supabase or Google password does not work here.
- If you clear browser data, your accounts and records are removed. Export first (section 6).

---

## 3. Modes

| Mode | What you see |
|---|---|
| **Demo** | Your real work, labelled Real, from the sources named on each page. Placeholder data, labelled Sample. |
| **Blank** | Nothing from the sample set. Only what you add. |

Switch with the top-bar button. Your additions are kept in both modes. The sample set is shown only in Demo.

**Labels**
- **Real**: recorded in a source file, the Master Dashboard, or the 2.0 build record. The source is shown on the page where it is available.
- **Sample**: placeholder, typed into the build for demonstration.
- **Yours**: a record you added in this account.

---

## 4. Pages and what each one does

All 33 pages in the map are built. Each page is listed in `USER-GUIDE.md`. Two extra pages (Learn and Connections) were added.

**Built the rich way (own interface):** Home, Programs & Projects, AI Co-Pilot, Directors Guild, Book Creation, Avatar Engineering, Worlds & Locations, Quality & Audit (Gate 2), Reports & Insights, Settings, Characters / Cast, Voice Library, Hold Queue, Loop Engine & Run Manifests, Save Map & Storage, Plans & Tiers.

**Built as a working list with status, add, delete and three Visual Views:** Vision Builder, Strategic Planner, Initiatives, CMI, Teams, C-Suite, Create & Produce, Design Studio, Design & Commercial, Scene & Production, Media Library, Post Production, Distribution & Growth, Finance & Accounting, IT & Security, Resources, Assets & Knowledge.

---

## 5. Core rules built into the app

- **Propose only (THELMA):** THELMA can file a proposal. It cannot publish, send, run or spend. Each proposal sits PENDING in the Directors Guild until a person approves it.
- **Gate 2:** a publish attempt passes only if the word APPROVED is typed exactly. Every attempt is recorded, passed or blocked.
- **Honest status:** a connection is shown as live only after a check ran. Otherwise it reads "not wired" or "not checked."
- **No fabricated activity:** the activity list shows only actions you took.
- **Blank stays clean:** sample records never appear in Blank.
- **Visual Views recompose:** picking V1, V2 or V3 changes the layout of the page.

---

## 6. Data: where it lives and how to keep a copy

- **Where:** in your browser's local storage, under this app's own key. It is per account, per browser.
- **Export:** **Export workspace JSON** (top bar, or on Save Map & Storage). The export opens a box with the text. Press **Copy**, then save the text outside the app. Download buttons can be blocked in some viewers.
- **Size:** if the browser refuses to save, the app shows a message that changes are not kept. Export and reduce what is stored.

---

## 7. What is wired, and what is not

| Item | Status | Why |
|---|---|---|
| Local sign-in and records | Working | Stored in this browser. |
| Supabase data home (Master Dashboard) | Not wired | The app runs in a sandbox that blocks outside connections. Wiring needs your credential step and a server. Your decision (DECISIONS.md, item 7) requires your explicit word before any write. |
| Vercel checks | Not checked | Same sandbox limit. The two stale projects were archived and paused. |
| GitHub, Drive, Dropbox connections | Recorded or not connected | Shown as recorded in the source files, not live-checked. Dropbox needs your sign-in. |
| Directives D1–D16 | Not in the app | Their text is not in the source files. Waiting on the final directives PDF. |
| Loop manifests (40 historical) | Counted, not imported | Import is a separate GitHub step. Do not type them in by hand. |
| Publishing to outside platforms | Not done by the app | Gate 2 records the approval. Publishing itself is a separate step you run outside the app. |

---

## 8. Testing

- Test file: `app/test.js`, run with Playwright.
- Command: `node test.js /absolute/path/to/index.html`
- Coverage: sign-up and sign-in, the clock, both modes, Gate 2, the Guild queue, Hold Queue, Visual Views on Worlds and a generic page, the workspace export, every page opening, Initiatives saving across a reload, the Finance ledger total, delete rules, blank-mode isolation, Distribution not offering "Published," Learn progress, and no sideways scrolling at 400 px.
- Last result: 65 of 65 checks passed on two runs, with zero console errors.

**Not tested:** the published link itself was not run through the browser test. Run the test or sign up once on the live link to confirm it matches.

---

## 9. Troubleshooting

| Problem | What to do |
|---|---|
| "No account matches that email and password." | Check the spelling. If you never created the account in this browser, choose **Create account** first. |
| "Could not save in this browser." | Browser storage is full or blocked. Export your work, free space, or allow storage for the page. |
| Export box does not download a file. | Use the box and press **Copy**. Downloads are blocked in some viewers. |
| The clock shows a different time than you expect. | The clock counts from your sign-in time in this browser. Signing out and in restarts it. |
| Health says DEGRADED for local storage. | The browser blocked storage. Allow site data for the page. |
| A page is missing. | All 33 are built. Check the spelling of the menu item and that you are signed in. |

---

## 10. Changes in this version

- All 33 pages built, plus Learn and Connections.
- Learn: eight lessons with saved progress and Open buttons.
- Documentation rewritten to match the app as built. The earlier kit described a server-side build that is no longer the live system.

---

## 11. Who to ask

- Decisions and approvals: the owner (DECISIONS.md).
- Wiring Supabase or Vercel: the owner's credential step, then a separate build.
- Directives text: the final directives PDF.
