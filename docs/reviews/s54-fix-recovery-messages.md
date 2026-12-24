# Review — Story s54-fix-recovery-messages

> Fresh-context review. Each issue classified: critical / major / minor.
> Diff reviewed: `git diff origin/dev...HEAD` (story diff), HEAD `52a9d58`

Review status: complete
Reviewed head: 52a9d58
Review scope: story

## Fix history

| Attempt | Trigger | Before | After | Status | Duration / evidence |
| --- | --- | --- | --- | --- | --- |

Critical fixes used: 0 / 2
Major fixes used: 0 / 1
Fix action: none

## Plan compliance
- [x] The code does what the plan specifies, nothing more. Tasks 1 to 6 are all present, and the eleven keys and texts match the validated table word for word in both languages.
- [x] Run interdicts respected:
  - `api/`, `openapi.json`, `schema.ts`, `web/components/ui`, `web/package.json`, `AGENTS.md` and `AGENTS.local.md` have an empty diff. So the 100-character limit has not moved and no frozen test of s46 to s52 is touched.
  - `unanswered` and `attempt` are unchanged. No new token, package or setting.
  - #75, #83 and #88 are not fixed in passing: a code with typographic dashes still reaches the API, which answers `recovery_wrong` as before.
  - No code, username or address in the address bar, browser storage or console: taken from the record's UI check. The new code writes to none of them.
  - Not checked: that no issue was closed on GitHub.
- [x] "Verified facts": no contradiction found in the facts the diff relies on. Neither `/api/me` nor `/api/instance` refuses a visitor without an account, so the added `getMe()` does not close "Create an account" to the people it is for.

## Anti-hallucination
- [x] No invented API, function or import. Opened: `getMe`, `getInstance`, `profile.has_password`, `fieldOf`, `unanswered`, `attempt`, `Refusal`, `useSend`, `useAction`, `useErrorText`, `Message`, `TextField`, `App.name`, and the route `/me/profile/recovery-codes`.
- [x] No plausible-but-wrong logic. `fieldOf` matches on `recovery_code_`: only `recovery_code_invalid` starts that way, so `recovery_wrong` and `recovery_unanswered` stay at the top of the form. One text is inexact for some people: M1.
- [x] The code matches what it claims to do.

**The point everything turns on holds: the site never refuses a code the API would accept.** Checked against the real `read_code`, not a copy of it:
- I went through every Unicode character. 62 can appear in a text the API accepts, "ß" and ligatures included. None of them makes the site refuse.
- 30,000 random accepted texts, plus one per character: 0 refused by the site.

## Rules compliance
- [x] Repo conventions followed: no hard-coded text, errors through `useErrorText`, tokens and existing components only. One commit per issue, as the plan validated, instead of one per story.
- [x] `docs/review-rules.md` is absent: no project rule applied.
- [x] No accepted ADR contradicted. The new texts agree with D-160 (no email, codes are the way back) and with D-86 and D-150.
- [x] Only the tools of the project profile (`playwright`).
- [x] Design system respected. The notice is the existing `Message` with the link style already used elsewhere. The change to the s48 design is recorded at the top of its `design.md`.

## Tests
- [x] `docs/verif/` holds only its `.md` record. Checked by hand, `ztp-gate` is not installed.
- [x] Verification record current and taken as proof: tree `bb17841` is identical to HEAD outside `docs/`, status complete, every exit code 0. Taken from it, not re-run: `make check` (API 1012 passed, site 71 passed), `pnpm --dir web typecheck`, `pnpm --dir web build`.
- [x] Freeze held: `e2e/tests/recovery-messages.spec.ts` is identical to `b7d867c`.
- [x] One test per criterion, named by its id; AC4 is a `UI check`, as planned. 5 tests out of a budget of 25.
- [x] The case left open by the tests review is there: `recovery-code.test.ts` covers the typographic dash and the non-breaking space.
- [x] Spot check on `isOneRecoveryCode`, on `web/lib/recovery-code.test.ts` only (1 test):
  - Made stricter than the API (upper case and dashes only): 1 of 1 red, on the lower-case code.
  - Made to accept everything: 1 of 1 red, on the empty text.
  - Restored, `git diff --exit-code` clean.
- [x] No test made redundant. `recovery-codes.spec.ts` (s48) changed by one line because the copy now has a first line; the record says so.

End-to-end is a ship check, not run by me. The caller's log `.ztp/evidence/s54-fix-recovery-messages/ship-e2e.log` shows 14 passed, exit 0, for the four specs the plan names, on desktop and phone.

## Screens
**Opened by me**, on the existing production images of `52a9d58`, web 3054 and API 8054, **`AUTH_MODE=password`**, French and English, 375 px. All as expected:
- Signed out: no notice, both AC4 texts present, no Google link on the sign-in page.
- After sign-up: 8 codes, a copy that starts with the app's name, the "paste them now" text under the button.
- After a reload: the notice on both screens, with the form still there.
- The whole set pasted: refused under the field, focus in it, nothing sent. A password that is too short then moves the error to the password field.
- A good code in lower case without dashes opens the account, with no notice over the new codes.

**Implementer's images opened**: `sheet-fr-forms.png`, `sheet-en-codes.png`, `sheet-wide.png`. They cover the lost answer, a failed second copy, the profile, the password change, and several styles in light and dark. Nothing broken.

## Regressions
- [x] No impact found on existing code paths. `RecoveryCodes` is shared by sign-up, recovery, the profile and the password change: all four seen after a copy.
- The two pages now also need `/api/me`. The layout already calls it, and `getMe` is cached per request. If it fails while `/api/instance` answers, these pages show the error page; other pages that use `getMe` do the same.

## Findings
- M1 — minor — `web/messages/fr.json:578`, `web/messages/en.json:578` (`aboutForgotten`) — The text asks for a code "received when you created your account". Codes are replaced after a password change, a recovery or a renewal (D-160), and those from sign-up then stop working. Someone who kept both sets is pointed to the wrong one, and gets `recovery_wrong`. That error does say a replaced code no longer works, so nobody is locked out by it. The person validated this wording: changing it is their call. For example, "un de vos derniers codes de secours, reçus à la création du compte ou au dernier changement de mot de passe". — open
- M2 — minor — `web/app/sign-in/recovery/recovery-screen.tsx:22` — `showRefusal` is a word-for-word copy of the one in `web/app/sign-in/new/sign-up-form.tsx:18`; only `NAMES` differs. One shared helper taking the names would avoid the two drifting apart. — open
- M3 — minor — `e2e/tests/recovery-messages.spec.ts` — Four browser scenarios that select on French copy, where the doctrine asks for one per story and stable identifiers. Already raised in the tests review; the plan's reason holds (independent defects, no other layer shows these screens). Frozen: nothing to change now. — open

Not a finding: an account with a password but no codes yet also reads "your codes are in My profile". The linked page handles that case and offers to create them.

## Not verified
- **Screen readers.** The announcement after a copy, and the field error when Enter is pressed with the focus already in that field. Gesture: VoiceOver on, copy the codes and listen for "Codes copiés" then the new text; paste the set, press Enter in the field, and listen for the error.
- **A real phone, Safari, Firefox.** Only Chromium was used. Gesture: on an iPhone, create an account, copy the codes, switch to a notes app, paste, then come back to the tab. If the page reloads, the notice must be there.
- **Password managers** filling or saving the "Code de secours" field: not tried.
- **Lost answer in password mode**: seen only in the implementer's images and the end-to-end log, both in fake Google mode.
- **An account without a password**: covered by the frozen AC1 only, not looked at.
- **The other theme images**: checked by the implementer's script, not by eye.
- `make test-stack`, `make security`, `make test-turso`: not run. Neither Docker nor the API changes.
- `Smoke test`, `Deploy`, `Secret scan`: `—` in `AGENTS.local.md`, so not run.

## Verdict
Max severity: minor
Ship allowed: yes
