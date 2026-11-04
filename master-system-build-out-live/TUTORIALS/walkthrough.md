# Learning Path: VisionWeaver Master System, Start to Finish

Think of this like a class at a big design conference. You take eight short lessons in order. Each lesson tells you what to do, where to do it, and how to check it worked. You can also do them inside the app: open **Learn: start here** (the first item in the left menu). Your progress is saved in that browser.

Time: about 30 minutes.

Before you start, open the app: https://claude.ai/artifact/1tJTq1QK8U4e3FGsj37nvy

---

## Lesson 1: Create your account and sign in (5 min)

**Goal:** Get into the app and understand where your account lives.

**Steps**
1. On the sign-in screen, stay on the **Create account** tab.
2. Enter an email and a password of at least 8 characters. Press **Create account**.
3. Sign out from the top bar. Sign in again with the same email and password.

**Check:** You land back in the app. The top bar shows a *Signed in* clock.

**Good to know:** Accounts live in this app's own browser storage. They are separate from Supabase and Vercel. A Supabase or Google password will not work here.

---

## Lesson 2: Read the clock and the health panel (3 min)

**Goal:** Know what is live and what is not.

**Steps**
1. Look at the top bar. The *Signed in* clock counts from your sign-in time. It is the monitor.
2. Scroll to the bottom of any page. The **Health** panel shows what was really checked.
3. Notice that Supabase and Vercel say *not wired* or *not checked*. That is correct for this build.

**Check:** You can name the one health item that is live (local storage) and the two that are not.

**Analogy:** A smoke alarm that says "working" without ever being tested is a lie. This panel only says "working" after it has tested.

---

## Lesson 3: Demo and Blank modes (4 min)

**Goal:** Know the difference between the sample set and an empty workspace.

**Steps**
1. Read the badge at the top. It says **DEMO**.
2. Open **Programs & Projects**. Each record has a **Real** or **Sample** label.
3. Press **Switch to Blank**. Open Programs & Projects again. It is empty. Press **Switch to Demo** to return.

**Check:** Blank shows no records from the sample set.

**Analogy:** Demo is a furnished model home you can walk through. Blank is the empty house you move into.

---

## Lesson 4: Add records and change status (5 min)

**Goal:** Use the working pages the way they are meant to be used.

**Steps**
1. Open **Finance & Accounting**. Enter a name and an amount, then press **Add**.
2. Watch the *Total recorded* line change.
3. Open **Initiatives**. Change one status with its dropdown. Reload the page and confirm the status stayed.

**Check:** Your entry is in the list, and the status change survives a reload.

**Note:** You can delete only the entries you added. The sample and real seed rows have no delete button.

---

## Lesson 5: THELMA proposes, the Guild approves (5 min)

**Goal:** Learn the propose-only rule. THELMA never publishes or spends on its own.

**Steps**
1. Open **AI Co-Pilot (THELMA)**. Enter a title and a body, then press **File proposal to the Guild**.
2. Open **Directors Guild**. Your proposal shows **PENDING**.
3. Press **Approve**. It changes to **APPROVED** and stays that way after a reload.

**Check:** The proposal moved from PENDING to APPROVED. Nothing was published.

**Analogy:** THELMA is an assistant who writes the memo and puts it in your inbox. Only you can send it.

---

## Lesson 6: Gate 2, the APPROVED word (4 min)

**Goal:** Learn why nothing publishes without the word APPROVED.

**Steps**
1. Open **Quality & Audit**. Type `approved` in lowercase and press **Attempt publish**. It is blocked.
2. Type `APPROVED` in capitals and press **Attempt publish**. It passes.
3. Read the **Gate record**. Both attempts are listed.

**Check:** The gate log shows one *Blocked* and one *Passed* entry.

**Analogy:** Gate 2 is a bouncer with a guest list. The word is the name on the list, and the bouncer writes down every person who tries to get in.

---

## Lesson 7: Hold Queue and Visual Views (4 min)

**Goal:** Move work through stages, and change how a page is laid out.

**Steps**
1. Open **Hold Queue**. Press **Advance** on a card until it reaches **Publish**. The stages are Cast, Voice, Animate, Assemble, Publish.
2. Open **Worlds & Locations**. Press **V3** and see a table. Press **V1** and see cards.
3. Every Visual View changes the layout itself, not just a label.

**Check:** The card reached Publish. The Worlds layout changed for each pick.

---

## Lesson 8: Save and export your work (4 min)

**Goal:** Keep a copy of your workspace outside the app.

**Steps**
1. Open **Save Map & Storage**. Press **Export workspace JSON**.
2. Press **Copy** in the box that opens. Downloads can be blocked in some viewers, so copying the text is the reliable way.
3. Paste it into a note somewhere safe.

**Check:** You have a copy of the workspace text saved outside the app.

---

## You finished

You now know how to sign in, read the monitor, switch modes, add records, route an approval, pass the publish gate, move work through the queue, and save a copy. For what each page does, read `USER-GUIDE.md`. For the full reference, read `MANUAL.md`. For short task recipes, read `how-to-guides.md`.
