# Review — Story s30-fix-security-findings

> Fresh-context review. Each issue classified: critical / major / minor.
> Diff reviewed: `git diff 218ea368a7c23c001594bdc810d59923447f6aac b8373731e977dbb42306065b26b7860f8c8f620c` (correction diff: one line of code, one test case, and the previous report).
> The previous review, of the full story, is this file at commit 7c59ebc. The change it judged uncommitted is commit 218ea36, unaltered: `git diff 300c66a 218ea36` has the same sha256, a64a0efc18d731cf098462437f905b8e882c454f92ddc97182ef9e5d768ce370.

Review status: complete
Reviewed head: b8373731e977dbb42306065b26b7860f8c8f620c
Review scope: correction

## Fix history

| Attempt | Trigger | Before | After | Status | Duration / evidence |
| --- | --- | --- | --- | --- | --- |
| 1 | major (F2, asked by the person in charge) | 218ea368a7c23c001594bdc810d59923447f6aac | b8373731e977dbb42306065b26b7860f8c8f620c | reviewed: F2 closed, no new finding | 2026-12-22; duration not measured |

Critical fixes used: 0 / 2
Major fixes used: 1 / 1
Fix action: none (no critical is open, `Fix level: critical`, and the major budget is used up)

## Plan compliance

- [ ] The code does what the plan specifies, nothing more. **There is still no plan** (F1). Judged against #47 and the expectation written in F2:
  - `OverflowError` is in `DAMAGED`, and the requested case is in `test_a_damaged_archive_is_refused_with_a_code`.
  - The diff contains nothing else, apart from the previous report. #47 is now met.
- [ ] Run interdicts: none written, as there is no plan.

## Anti-hallucination

- [x] No invented API, function or import. `OverflowError` is a Python built-in. `ZipInfo.header_offset`, used by the test, exists and produces the intended archive.
- [x] No plausible-but-wrong value or logic. With the line removed, the error comes from `zipfile` when it moves to the member's position. That happens inside the `try` of `_collection`, so the correction is in the right place.
- [x] The code matches what it claims. Extra check by the reviewer: 46,193 damaged archives, **0 errors without a code**. They covered:
  - 11 positions around the 31, 32, 63 and 64-bit bounds, on 3 members;
  - extreme values in the header fields;
  - random damage on 4 archives, one of them with 64-bit fields.

## Rules compliance

- [ ] Repo conventions: F1, F3 and F4 are still open. The correction itself follows them (commit format, issue number, style).
- [x] `docs/review-rules.md`: absent, no rule applied.
- [ ] Accepted ADRs: F3. The correction contradicts none.
- [x] Only the tools of the project profile.
- [x] Design system: not concerned, no screen in the correction.
- [x] No secret and no personal data in the diff, previous report included.

## Tests

- [x] `docs/verif/`: absent, so nothing misplaced.
- [x] Verification record: **missing**, and `ztp-gate` is not installed. Re-run by the reviewer on b837373:
  - `make check-api`: exit 0, 915 passed (ruff, import rules and contract included).
  - `pnpm --dir web typecheck`: exit 0.
  - `make check` was not run as such, because it contains the production build. The site's lint and unit tests were not replayed: the correction does not touch `web/`.
  - CI run 51099851886 on b837373, read at 15:47 UTC: `check-api` and `check-web` succeeded; **`turso` and `stack` were still running**.
- [ ] Freeze: cannot be checked. There is no acceptance-test commit and no `docs/tests/` (F1).
- [ ] One test per criterion, named by its id: F5. The correction adds a case to an existing test, not a new function.
- [x] Spot check: `OverflowError` removed from `DAMAGED`, on `api/tests/store/test_anki_package.py` only → **1 test red** (« impossible place »), 40 green. It fails on the error without a code, so the case does exercise the rule. File restored from a copy: same sha256, `git diff --exit-code` clean.
- [x] Redundant tests: none.

## Regressions

- [x] No impact on existing paths. `_collection` is called only by `open_collection`, which only `import_anki` (`services/imports.py`) calls. It already handles `AnkiRefused`, and `anki_unreadable` has its text in French and English. No other code in the API reads a zip.

## Findings

- **F1 — major — process — open.** No validated plan, no acceptance tests committed first and frozen, no verification record. `AGENTS.md` requires all three for a defect too, and complexity 5 with a migration and a contract change belongs to the full track. The ticket says the work was done on direct request, one commit per issue, but does not record that these gates were waived. The correction did not add a record either.
- **F2 — major — `api/src/learning_app_api/store/anki_package.py:46` (`DAMAGED`) — closed.** One form of damaged archive ended in an error without a code. Closure evidence, on b837373: the archive is refused with `anki_unreadable`, the new case is red without the line and green with it, and none of the 46,193 damaged archives gives an error without a code.
- **F3 — major — `docs/decisions/` — open.** The former ADR 001 was `accepted`. It was deleted and its number reused, whereas `AGENTS.md` says an ADR is immutable and `CONTRIBUTING.md` says a decision is never erased. It had also rejected the two conversions made here (decisions into files, lots into stories).
  - The caller relays a statement from the person in charge, dated 2026-12-22, that asks for the removal and both conversions. It answers the substance of the finding, and nothing found contradicts it.
  - It does not close the finding: it reaches this review only through an agent. The repository and PR #57 state the removal (PR description, message of 8150f10), but not who decided it. PR #57 has no comment and no review.
  - Expected: one comment by that person on PR #57, saying that the removal and both conversions are intended. It does not need to name the decision. No code change is needed.
- **F4 — minor — `docs/architecture.md:289`, `docs/deployment.md:198` — open.** Both list when development mode is refused, without the online database added by #55. The architecture does not mention the two new refusals of #56 either.
- **F5 — minor — `api/tests/` — open.** 38 new test functions for `Test budget: 25`; the method asks to stop rather than exceed it. Fourteen independent defects explain it, but no decision says so. Test names do not carry the criterion's id.
- **F6 — minor — `web/app/moderation/page.tsx:57-61` — open.** The page still offers « autoriser la republication » to an administrator on a deck they created or handed over, and the API always refuses it (403). The button should be hidden, or the screen should say that another administrator decides.
- **F7 — minor — `api/src/learning_app_api/services/sharing.py:412` — open.** When a folder is opened only by a link or an invitation, and its creator is also the deck's creator, that person appears twice in « qui a accès ». The folder is needed for the « Dossiers où il est rangé » section, not in the list of persons.
- **F8 — minor — `api/src/learning_app_api/routes/labels.py:18` — open.** Replacing the labels of a card accepts 100 names, but a card can carry more. By reading, not run: beyond 100, saving its labels is refused with the general code `invalid_request`, without saying why.

F4, F6, F7 and F8 were checked again by reading b837373: the correction changes none of them. No new finding in this scope.

## Not verified

- **CI on b837373**: `turso` and `stack` were not finished. Wait for both to be green on PR #57 before merging. They also cover commit 218ea36, which no completed CI run had covered.
- **Screens**: no browser was opened, and the end-to-end tests belong to ship. To do by hand:
  - Open `/decks/<id>/access` for a deck placed in someone else's folder, in light and dark, on a phone width. Click « Retirer du dossier ».
  - As an administrator, open `/moderation` with one of your own decks removed, and click the republish button (F6).
  - Import a damaged `.apkg` and check that the message and its code are shown.
- **A real Anki file**: test packages are built by the tests. Import a real `.apkg` exported by a recent Anki, with several decks and long HTML notes.
- **Production build**: not run here (`Build stage: ship-if-route`).
- **A real Turso account and Vercel**: nothing is online. `--online` and `make rollback` were never run against an online database.
- **Real Google sign-in and real administrator ids**: only the mock was used.
- **`Smoke test`, `Deploy`, `Rollback`, `Secret scan`**: `—` in `AGENTS.local.md`, so not run.
- **The rest of the story**: not audited again, as this is a correction review. The previous review's conclusions stand for it.

## Verdict

Max severity: major
Ship allowed: yes
