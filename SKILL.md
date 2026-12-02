---
name: fresh-account-release-gate
description: Before any release, run a brand-new account through signup and every screen in a real browser on the exact build that will ship, save a screenshot per step, build a contact sheet and show it before asking for the go-ahead. Covers deploy safety (rollback id, live-versus-branch check, clean deploy copy, re-runnable migrations) and a release note that says which screens change for whom. Use for "ready to release?", "gate this build", "deploy checklist", "is it safe to ship".
---

# Fresh-account release gate

A release can pass every unit test, every API smoke check and every check you run with your own account, and still lock out every new user. This gate catches that by doing what a new user does, on the build that will ship, and showing the owner the evidence before they say yes.

## When to use

- Before any release of a web app, extension or site that has signup, onboarding or plan-based screens.
- Before giving a non-technical owner a deploy command or an "OK to ship?" question.
- After a bug report from a new user: run the gate to find the rest of that class of bug.

Not for a pure back-end change with no user path. Even then, run steps 1 and 2 if signup touches that back end.

## Inputs you need

- The exact build or commit that will ship, running somewhere you can reach (a preview URL, a staging deploy, or a local run of that commit).
- A way to create a brand-new account: an invite link, a signup page, a test email inbox (a plus-address such as `you+gate17@example.com` works on most providers).
- A real browser you can script: Playwright, Puppeteer, or the gstack browse tool.
- The list of screens a new user should reach, by plan type (trial, paid, free, lifetime, admin).
- `scripts/contact_sheet.py` from this skill (Python 3, standard library; `--pdf` also needs Google Chrome or Chromium).

## Method

### 1. Pin the build

Write down the commit or build id that will ship. Run the gate on that, and nothing else.

Why: a gate once ran against the live version instead of the new build. The owner looked at the screenshots, saw the old design, and could not tell what was changing. A gate on the wrong build is worse than no gate, because it looks like proof.

### 2. Create a brand-new account

Not your own, not a seeded test user, not an account that has "done setup before". Use a new email each run. Go in through the same door a real user uses: the invite email, the signup page, the store listing.

Why: old accounts have already passed onboarding, have rows in tables a new user lacks, and often have admin flags. In one release, every check passed with existing accounts, and no new user could get past setup step 1: the Continue button called an API route that a beta access guard blocked. Nobody had created a fresh account since the guard was added. The owner found it himself, stuck on step 1.

### 3. Walk the whole new-user path in a real browser

Script it so it prints PASS or FAIL per step and saves a screenshot per step, named in order:

```
01-invite-email.png
02-signup.png
03-verify-email.png
04-setup-step-1.png
05-setup-step-2.png
06-first-screen.png
07-<each main screen>.png
...
20-logout.png
21-login-second-device.png
22-password-reset.png
```

Cover:
- Signup, email verification, every setup step, and the first screen after setup.
- Every main screen, for each plan type the release touches. A trial user and a paid user often see different screens.
- Log out, log in again in a fresh browser profile (a second device).
- Password reset, end to end, including the email arriving.
- Desktop and phone widths for the screens that changed.

Also record browser console errors and failed network calls per step. A 403 on a background call is often the first sign of a guard blocking new users.

Name any failed step's screenshot with `FAIL` in the file name. The contact sheet outlines those in red.

Why the password reset: in the same release, reset emails had never worked because the mail service key was not set in production. Nobody had tried it with a real inbox.

### 4. When one new-user bug appears, audit the whole path

Do not fix only the one route. List every API call the new-user path makes and check each one against whatever can block it: access guards, plan checks, feature flags, rate limits, missing environment variables. Fix the class of bug, then run the gate again from step 2 with another new account.

### 5. Build the contact sheet and show it

```bash
python3 scripts/contact_sheet.py shots/ --title "Release 2.4.0, fresh account, build abc1234" --pdf
```

It writes `contact-sheet.html` (and a PDF) with every screen in order, labelled, failures in red. Exit code 1 if any screen is marked FAIL.

Show the contact sheet to the owner before asking for the go-ahead. The owner should see what a new user will see, not read a list of passed tests.

### 6. Deploy safely

If you deploy (or hand the owner the commands), do these in order:

1. **Note the rollback target.** Record the id of the deployment that is live now. That is what you promote back to if the release goes wrong.
2. **Check what is actually live.** Fetch a live page and compare it with the same page built from the branch you think is live (a hash of the HTML works: `curl -s https://example.com/privacy | md5` on macOS, `md5sum` on Linux). Branches drift. Once a "live" branch was two commits behind what was actually deployed, and deploying it would have rolled back someone else's work.
3. **Deploy from a clean copy.** Export the exact commit without git history (`git archive <commit> | tar -x -C <empty dir>`), copy in the hosting project's link file, and deploy from there. Some hosting plans refuse deploys whose commit author is not the account owner, and the CLI can wait forever without saying why. A clean copy avoids that and guarantees no uncommitted local files ship.
4. **Migrations safe to run twice.** Write them with `if not exists` guards so they can run before or after the deploy, and again by accident. Run a read-only check first (the table exists, the column is missing), then the migration, then the read-only check again.
5. **Check the real pages after deploy.** Load each main page and the API endpoints the pages call. If a banner or price loads from an API in the browser, check that endpoint, not the page HTML.
6. **Run the gate again on production** with another new account, at least steps 2 and 3 up to the first main screen.

### 7. Say what the release changes, and for whom

When you report the release as live, add one line per changed screen: what changes, who sees it (trial, paid, lifetime, admin), and what is still waiting in the next release.

Why: "the new version is live" was read as "everything we built is live". The owner opened the screen he cared about, saw the old design, and asked what went wrong. That release only changed the welcome page and a banner for trial users; the redesign he expected was in the next version.

Check the store listing or the live site yourself before saying what is or is not uploaded.

## Rules and why

- **Fresh account every run.** Old accounts hide every onboarding bug.
- **Exact build only.** A gate on the wrong build is false proof.
- **Real browser, not API calls.** API checks miss buttons that call the wrong route, broken redirects and blocked background calls.
- **Show screenshots, not a pass count.** "42 checks passed" means nothing to a non-technical owner. A contact sheet does.
- **Fix the class of bug.** One blocked route usually means others are blocked too.
- **Rollback id before deploy.** Finding it under pressure takes too long.
- **Say what changes for whom.** Prevents the "why do I still see the old screen?" message.

## Common traps

- Reusing yesterday's test email, so the "new" account already exists.
- Skipping email steps because the test inbox is a hassle. Email is where releases quietly break.
- Testing only the plan you are on. Trial users see different screens.
- Running the gate on staging, then shipping a different commit after a "small fix".
- A gate script that clicks through but never asserts anything. Each step needs a PASS condition (a heading, a URL, an element that only appears on success).
- Calling the release done because the deploy said Ready. Ready means the build finished, not that users can sign up.

## Worked example

Example: release 2.4.0 of a web app with trial and paid plans.

1. Build pinned: commit `abc1234`, preview URL from the host.
2. New account `owner+gate24@example.com` via the invite link.
3. Journey script: 22 steps. Step 04 (setup step 1, Continue) FAIL: the button's call returned 403. Console showed the same 403 on two more background calls.
4. Audit: listed the 14 API routes on the new-user path. Three were missing from the access guard's allow-list. Added all three. New account `owner+gate24b@example.com`: 22 of 22 PASS.
5. Contact sheet: 22 screens, 0 FAIL. Sent to the owner with: "This is what a new trial user will see on 2.4.0."
6. Owner said go. Rollback id noted. Live `/privacy` hash matched the release branch's parent. Deployed from a `git archive` copy. Migration 021 ran twice in staging with no error, then once in production. Main pages and their API calls returned 200. Steps 2-6 passed on production with a third new account.
7. Release note: "Setup steps and the welcome page change for new trial users. Paid users see no change in this release. The new reports screen is in 2.5.0."

## What good output looks like

- The pinned build id.
- The contact sheet (HTML or PDF), every screen in order, failures marked.
- A PASS/FAIL line per step, with the console and network errors for any FAIL.
- For any bug found: the class of bug and every place it was fixed.
- Deploy record: rollback id, live-versus-branch check result, migration checks, post-deploy page checks.
- The release note: which screens change, for whom, and what waits for the next release.

Related: [`verify-before-claim`](https://github.com/vishant-art/verify-before-claim) for the general habit of evidence before claims, and the [`ui-change-pipeline`](https://github.com/vishant-art/ui-change-pipeline) skill for the design checks that come before a release.
