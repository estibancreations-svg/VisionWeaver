// Pass/fail browser test for the master app. Run: node <this file> <absolute path to index.html>
const { chromium } = require('playwright');
const path = process.argv[2];
const url = 'file://' + path;
const results = [];
function check(name, ok, detail) { results.push({ name, ok: !!ok, detail: detail || '' }); }

(async () => {
  const browser = await chromium.launch();
  const errors = [];
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 860 } });
  const page = await ctx.newPage();
  page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
  page.on('pageerror', e => errors.push('pageerror: ' + e.message));
  await page.goto(url);

  // 1. Auth gate: sign-up first
  check('auth screen shows on load', await page.isVisible('#authRoot'));
  await page.fill('#aEmail', 'tester@example.com');
  await page.fill('#aPass', 'short');
  await page.click('button[type=submit]');
  check('short password rejected', (await page.textContent('#authMsg')).includes('at least 8'));
  await page.fill('#aPass', 'longenough1');
  await page.click('button[type=submit]');
  await page.waitForSelector('#appRoot:not(.hidden)');
  check('account created and app opens', await page.isVisible('#appRoot'));

  // 2. Ticker counts from sign-in
  await page.waitForTimeout(2200);
  const t1 = await page.textContent('#ticker');
  check('ticker shows signed-in time', /Signed in \d\d:\d\d:\d\d/.test(t1), t1);

  // 3. Demo mode: real work present, labelled
  check('starts in DEMO', (await page.textContent('#modeBadge')) === 'DEMO');
  await page.click('button[data-page="programs"]');
  const progText = await page.textContent('#view');
  check('demo shows Crossroads Part 01 as Real', progText.includes('Crossroads of Identity') && progText.includes('Real'));
  check('demo shows Fireside Ep 1 v3', progText.includes('Fireside Ep 1 (v3)'));

  // 4. Gate 2: blocked without APPROVED, recorded
  await page.click('button[data-page="quality"]');
  await page.fill('#gateWord', 'approved');
  await page.click('button[data-act="gate"]');
  let gateLog = await page.textContent('#view');
  check('Gate 2 blocks lowercase approved and records it', gateLog.includes('Blocked'));
  await page.fill('#gateWord', 'APPROVED');
  await page.click('button[data-act="gate"]');
  gateLog = await page.textContent('#view');
  check('Gate 2 passes with APPROVED and records it', gateLog.includes('Passed'));

  // 5. THELMA proposes only -> Guild PENDING -> approve persists
  await page.click('button[data-page="copilot"]');
  await page.fill('#propTitle', 'Test proposal');
  await page.fill('#propBody', 'Draft a sample outline.');
  await page.click('button[data-act="propose"]');
  await page.click('button[data-page="guild"]');
  let guild = await page.textContent('#view');
  check('proposal lands in Guild as PENDING', guild.includes('Test proposal') && guild.includes('PENDING'));
  await page.click('button[data-act="approve"]');
  guild = await page.textContent('#view');
  check('approve flips to APPROVED', guild.includes('APPROVED'));

  // 6. Hold Queue: five real stages, demo card advances in place (no copies)
  await page.click('button[data-page="hold"]');
  const beforeCount = await page.locator('button[data-act="advHold"]').count();
  await page.locator('button[data-act="advHold"]').first().click();
  await page.locator('button[data-act="advHold"]').first().click();
  await page.locator('button[data-act="advHold"]').first().click();
  await page.locator('button[data-act="advHold"]').first().click();
  const holdHtml = await page.textContent('#view');
  check('hold card reaches Publish stage', holdHtml.includes('Advance to done'));
  check('advancing does not duplicate demo cards', (await page.locator('button[data-act="advHold"]').count()) === beforeCount, beforeCount + ' before');

  // 7. Worlds visual views really recompose (different element structure)
  await page.click('button[data-page="worlds"]');
  const v1Cards = await page.locator('#view .grid .card').count();
  await page.click('button[data-act="view"][data-v="V3"]');
  const v3Table = await page.locator('#view table').count();
  const v1After = await page.locator('#view .grid').count();
  check('V3 renders a table', v3Table === 1);
  check('V3 drops the card grid', v1After === 0 && v1Cards > 0, 'V1 cards ' + v1Cards);
  await page.click('button[data-act="view"][data-v="V2"]');
  check('V2 renders a list, not a table', (await page.locator('#view table').count()) === 0 && (await page.locator('#view .views-list').count()) === 1);

  // 8. Export workspace text
  await page.click('button[data-page="savemap"]');
  await page.click('button[data-act="export"]');
  check('export shows workspace JSON', (await page.inputValue('#exportText')).includes('"workspace"'));

  // 9. Switch to Blank: zero Sample/Real records leak
  await page.click('#btnMode');
  check('switches to BLANK', (await page.textContent('#modeBadge')) === 'BLANK');
  await page.click('button[data-page="home"]');
  const blankHome = await page.textContent('#view');
  check('blank home has no Sample label', !blankHome.includes('Sample'));
  check('blank home shows no Crossroads record', !blankHome.includes('Crossroads of Identity'));
  await page.click('button[data-page="cast"]');
  check('blank cast has no Sample cast', !(await page.textContent('#view')).includes('Grand'));
  await page.click('button[data-page="reports"]');
  check('blank KPI shows zeros, not Sample figures', !(await page.textContent('#view')).includes('2,400,000'));
  // Blank still keeps the proposal the owner filed (user data), but no demo rows
  await page.click('button[data-page="guild"]');
  check('blank Guild shows only owner-filed proposal', (await page.textContent('#view')).includes('Test proposal'));
  await page.click('#btnMode');

  // 10. Sign out and back in: data persists per account
  await page.click('#btnSignOut');
  check('sign-out returns to sign-in', await page.isVisible('#authRoot'));
  await page.click('button[data-auth="signin"]');
  await page.fill('#aEmail', 'tester@example.com');
  await page.fill('#aPass', 'wrongpass99');
  await page.click('button[type=submit]');
  check('wrong password refused', (await page.textContent('#authMsg')).includes('No account matches'));
  await page.fill('#aPass', 'longenough1');
  await page.click('button[type=submit]');
  await page.waitForSelector('#appRoot:not(.hidden)');
  await page.click('button[data-page="guild"]');
  check('proposal persists after sign-in', (await page.textContent('#view')).includes('Test proposal'));

  // 11. Honest health: no fabricated green for Supabase/Vercel
  await page.click('button[data-page="home"]');
  const homeTxt = await page.textContent('#view');
  check('Supabase shown as not wired, not LIVE', homeTxt.includes('Not wired') && !/Supabase[^]{0,40}LIVE/.test(homeTxt));

  // 12. Mobile: no horizontal page scroll at 400px
  const m = await browser.newContext({ viewport: { width: 400, height: 800 }, isMobile: true, hasTouch: true });
  const mp = await m.newPage();
  mp.on('pageerror', e => errors.push('mobile pageerror: ' + e.message));
  await mp.goto(url);
  await mp.fill('#aEmail', 'mobile@example.com');
  await mp.fill('#aPass', 'longenough1');
  await mp.click('button[type=submit]');
  await mp.waitForSelector('#appRoot:not(.hidden)');
  for (const pg of ['home', 'worlds', 'hold', 'quality', 'connections']) {
    await mp.click('button[data-page="' + pg + '"]');
    const sw = await mp.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
    check('no horizontal scroll on ' + pg + ' at 400px', sw <= 0, 'overflow ' + sw + 'px');
  }
  await m.close();

  // 13. Every placeholder is now built: each page opens with its title and no "Not built" text
  const generic = ['vision','strategic','initiatives','cmi','teams','csuite','create','design','designcomm','scene','media','post','distrib','finance','security','resources','assets'];
  if ((await page.textContent('#modeBadge')) !== 'DEMO') await page.click('#btnMode'); // ensure Demo
  for (const pg of generic) {
    await page.click('button[data-page="' + pg + '"]');
    const txt = await page.textContent('#view');
    check('page built: ' + pg, !txt.includes('Not built in this version') && (await page.locator('#view h1').count()) === 1);
  }
  // 14. Initiatives: real records from the Master Dashboard, status changes persist
  await page.click('button[data-page="initiatives"]');
  check('initiatives shows 12 real records', (await page.locator('#view select[data-gstat]').count()) === 12);
  await page.locator('#view select[data-gstat]').first().selectOption('Completed');
  await page.reload();
  await page.waitForSelector('#appRoot:not(.hidden)');
  await page.click('button[data-page="initiatives"]');
  check('initiative status change persists after reload', (await page.locator('#view select[data-gstat]').first().inputValue()) === 'Completed');

  // 15. Finance ledger: demo seed plus an owner entry adds up; the total is computed from entries
  await page.click('button[data-page="finance"]');
  await page.fill('#gName-finance', 'Test cost');
  await page.fill('#gAmt-finance', '12.5');
  await page.click('button[data-act="gAdd"][data-page="finance"]');
  check('finance total includes demo $7.10 plus owner $12.50', (await page.textContent('#view')).includes('$19.60'));

  // 16. Owner-added item can be deleted; seed rows cannot
  await page.click('button[data-page="finance"]');
  await page.locator('button[data-act="gDel"]').first().click();
  check('owner item deleted, total back to $7.10', (await page.textContent('#view')).includes('$7.10'));
  check('seed rows have no delete button', (await page.locator('button[data-act="gDel"]').count()) === 0);

  // 17. Blank: none of the seeded real records appear
  await page.click('#btnMode');
  await page.click('button[data-page="initiatives"]');
  const blankInit = await page.textContent('#view');
  check('blank initiatives shows no seeded records', !blankInit.includes('CMGIO Autopilot') && blankInit.includes('Nothing recorded'));
  await page.click('button[data-page="finance"]');
  check('blank finance total is $0.00', (await page.textContent('#view')).includes('$0.00'));
  await page.click('#btnMode');

  // 18. Visual views on a generic page recompose: V3 table, V2 list
  await page.click('button[data-page="resources"]');
  await page.click('button[data-act="view"][data-v="V3"]');
  check('resources V3 is a table', (await page.locator('#view table').count()) === 1);
  await page.click('button[data-act="view"][data-v="V2"]');
  check('resources V2 is a list', (await page.locator('#view table').count()) === 0 && (await page.locator('#view .list').count()) >= 1);

  // 19. Distribution never publishes directly: no Published status offered
  await page.click('button[data-page="distrib"]');
  check('distribution offers no Published status', (await page.locator('#view select[data-gstat] option', { hasText: 'Published' }).count()) === 0);

  // 20. Learn: eight lessons, progress counts, Open button moves to the right page, progress survives reload
  await page.click('button[data-page="learn"]');
  check('learn page shows 8 lessons', (await page.locator('#view h2', { hasText: 'Lesson ' }).count()) === 8);
  check('learn starts at 0 of 8', (await page.textContent('#view')).includes('0 of 8'));
  await page.locator('button[data-act="lessonDone"]').first().click();
  check('completing a lesson shows 1 of 8', (await page.textContent('#view')).includes('1 of 8'));
  await page.reload();
  await page.waitForSelector('#appRoot:not(.hidden)');
  await page.click('button[data-page="learn"]');
  check('lesson progress survives reload', (await page.textContent('#view')).includes('1 of 8'));
  await page.locator('button[data-act="goto"][data-page="quality"]').first().click();
  check('Open button moves to the named page', (await page.textContent('#pageTitle')).includes('Quality'));

  await browser.close();
  check('zero console or page errors', errors.length === 0, errors.join(' | '));

  const failed = results.filter(r => !r.ok);
  for (const r of results) console.log((r.ok ? 'PASS ' : 'FAIL ') + r.name + (r.detail ? '  [' + r.detail + ']' : ''));
  console.log('\n' + (results.length - failed.length) + ' of ' + results.length + ' passed');
  process.exit(failed.length ? 1 : 0);
})().catch(e => { console.error('TEST CRASH', e); process.exit(2); });
