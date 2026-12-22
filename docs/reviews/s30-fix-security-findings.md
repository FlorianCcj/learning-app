# Review — Story s30-fix-security-findings

> Fresh-context review. Each issue classified: critical / major / minor.
> Diff reviewed: `git diff 7ad7e73fd79bde37efe55cae55503a488ce42d54` = committed `git diff origin/dev...HEAD` (7ad7e73..300c66a) + the uncommitted change on `services/reports.py` and `tests/services/test_reports.py` (sha256 of `git diff`: a64a0efc18d731cf098462437f905b8e882c454f92ddc97182ef9e5d768ce370).

Review status: complete
Reviewed head: 300c66a2e2fd93cd050393da7e71a2284e2361c8 + the uncommitted change above
Review scope: story

## Fix history

| Attempt | Trigger | Before | After | Status | Duration / evidence |
| --- | --- | --- | --- | --- | --- |
| 1 | major (F2, asked by the person in charge) | 218ea368a7c23c001594bdc810d59923447f6aac (300c66a + the change above, since committed) | — | started | 2026-12-22 |

Critical fixes used: 0 / 2
Major fixes used: 1 / 1
Fix action: review (attempt 1 is corrected and waits for its review; `Fix level: critical` alone would not have started it)

## Plan compliance

- [ ] The code does what the plan specifies, nothing more. **There is no plan** (F1). Judged against the 14 criteria of `docs/tickets/s30-fix-security-findings.md`:
  - 13 are met.
  - #47 is met except for one form of damaged archive (F2).
  - #53 was checked on GitHub: `dev` and `main` both require `check (check-api)`, `check (check-web)`, `turso` and `stack`.
- [ ] Run interdicts: none written, as there is no plan.
- Content outside the 14 criteria:
  - The conversion of the 152 decisions and of lots 1 to 29 into stories (F3).
  - The uncommitted change, which goes further than #54. It is covered by D-151 (« ne voit ni ne traite »).

## Anti-hallucination

- [x] No invented API, function or import. New references were opened: `setlimit`, `hide_parameters`, `check_content`, `folders_of`, `TakeOut` and its props, the routes called by the site, `first_labels`, `EMAIL_MAX_CHARS`.
- [ ] No plausible-but-wrong value or logic: F2.
- [x] The code matches what it claims, F2 aside. Extra checks run by the reviewer:
  - CSV: old and new `_cut` compared on 200,000 random inputs, 0 differences. Malformed files of 60,000 to 180,000 lines read in 0.12 s at most.
  - Italic marks: old and new `to_html` compared on 300,000 random inputs, 0 differences.
  - Anki: about 63,000 randomly damaged packages or collections (3 format versions), every one accepted or refused with a code. A separate hand-built case gave F2.
  - Export limit: an encoded address, a trailing slash and a query string are all counted.
  - Guest reading link: the API answers 401 `account_required`.
  - Contract: every array in a request body or a query has a maximum size.
  - Decisions: 152 texts and statuses match the archive, 0 differences.
  - Stories: no CA-xx is in two `Source` lines. Only CA-89 and CA-90 are absent, as the file says.

## Rules compliance

- [ ] Repo conventions: F1, F3, F4.
- [x] `docs/review-rules.md`: absent, no rule applied.
- [ ] Accepted ADRs: F3. D-39, D-45, D-60, D-73, D-97 and D-151 are respected.
- [x] Only the tools of the project profile.
- [x] Design system: the new section of `access-panel.tsx` uses the existing components (`Card`, `TakeOut`) and no hard-coded color. Texts exist in French and English.

## Tests

- [x] `docs/verif/`: absent, so nothing misplaced.
- [x] Verification record: **missing**, and `ztp-gate` is not installed. Suite and type check were re-run by the reviewer on the exact code, uncommitted change included:
  - `make check-api`: exit 0, 914 passed (ruff, import rules, contract included).
  - `pnpm --dir web typecheck`: exit 0. `pnpm lint`: exit 0. `pnpm test`: exit 0, 67 passed.
  - `e2e` type check: exit 0.
  - `make check` was not run as such: it contains the production build, which belongs to ship.
  - CI run 51092662954 on 300c66a: the 4 jobs succeeded. They run `make check-api`, `check-web` (build included), `test-turso`, `test-stack`, `test-e2e` and the Trivy checks. **It does not cover the uncommitted change.**
- [ ] Freeze: cannot be checked. There is no `test(s30-fix-security-findings): acceptance tests` commit and no `docs/tests/` (F1).
- [ ] One test per criterion, named by its id: each criterion that has code has at least one test that exercises it, but the number is in the docstring, not in the name (F5).
- [x] Spot check, two invariants, on their own test files:
  - #43, the check when a tag's role of creator is accepted (`services/transfers.py`) removed → **3 tests red**.
  - Uncommitted change, `_not_mine` (`services/reports.py`) made neutral → **2 tests red**.
  - Both files restored from copies, same sha256 as before.
- [x] Redundant tests: none found.

## Regressions

- [x] No break found in existing paths. Opened: other places where the role of creator changes (succession, account deletion), other places where a tag becomes a folder (sharing, group, link), `add_items` callers, `make rollback`, the Turso test stack, the start in production.
- Migration 0026 only adds columns with a default in the database. It can be undone, and passes on SQLite and on Turso (CI).

## Findings

- **F1 — major — process — open.** No validated plan, no acceptance tests committed first and frozen, no verification record. `AGENTS.md` requires all three for a defect too, and complexity 5 with a migration and a contract change belongs to the full track. The ticket says the work was done on direct request, one commit per issue, but it does not record that these gates were waived. Nothing proves the tests were red before the code; the spot check covers two invariants only.
- **F2 — major — `api/src/learning_app_api/store/anki_package.py:37` (`DAMAGED`) — open.** One form of damaged archive still ends in an error without a code (`OverflowError`), where #47 asks for a refusal with a code. Reproduced on `open_collection`. `OverflowError` was added to `MALFORMED` (line 35) but not to `DAMAGED`, which covers the opening of the archive. No data is touched and nothing leaks. Expected: `anki_unreadable`, with a case in `test_a_damaged_archive_is_refused_with_a_code`.
  - *Caller's note, not the reviewer's: corrected on 2026-12-22, `OverflowError` added to `DAMAGED`, with the case « impossible place », red without the correction. `make check-api`: 915 passed. Open until a reviewer closes it.*
- **F3 — major — `docs/decisions/001-*` — open.** The former ADR 001, on the choice of method, was `accepted`; it was deleted and its number reused for D-01.
  - `AGENTS.md` says an ADR is immutable and is replaced by a new one. `CONTRIBUTING.md`, in this same diff, says « Une décision ne s'efface jamais ».
  - It had explicitly rejected the two conversions made here (decisions into files, lots into stories). No decision explains the reversal, and the choice of method is no longer written as a decision.
  - Expected: a decision 153 that says what it replaces, or a written statement from the person in charge that the removal is intended.
  - *Caller's note, not the reviewer's: the person in charge asked in words, on 2026-12-22, for this removal, for every mention to go, and for both conversions. The finding stays open until a reviewer closes it on that statement.*
- **F4 — minor — `docs/architecture.md:289`, `docs/deployment.md:198` — open.** Both list when development mode is refused, without the online database added by #55. The architecture does not mention the two new refusals of #56 either.
- **F5 — minor — `api/tests/` — open.** 38 new test functions for `Test budget: 25`; the method asks to stop rather than exceed it. Fourteen independent defects explain it, but no decision says so. Test names do not carry the criterion's id.
- **F6 — minor — `web/app/moderation/page.tsx:57` — open (uncommitted change).** The page still offers « autoriser la republication » to an administrator on a deck they created or handed over. The API now always refuses it (403). The button should be hidden, or the screen should say that another administrator decides.
- **F7 — minor — `api/src/learning_app_api/services/sharing.py:412` — open.** When a folder is opened only by a link or an invitation, and its creator is also the deck's creator, that person appears twice in « qui a accès »: as creator, then with edit right through the folder. Reproduced. The folder is needed for the « Dossiers où il est rangé » section, not in the list of persons.
- **F8 — minor — `api/src/learning_app_api/routes/labels.py:18` — open.** Replacing the labels of a card accepts 100 names, but a card can carry more (50 from the file plus 100 for all cards, or several additions by selection). By reading, not run: beyond 100, saving its labels is refused with the general code `invalid_request`, without saying why.

## Not verified

- **Screens**: no browser was opened. The end-to-end tests passed in CI on 300c66a, not with the uncommitted change. To do by hand:
  - Open `/decks/<id>/access` for a deck placed in someone else's folder, in light and dark, on a phone width. Click « Retirer du dossier ».
  - As an administrator, open `/moderation` with one of your own decks removed, and click the republish button (F6).
- **CI on the uncommitted change**: it must be committed and pushed for CI to judge it.
- **Production build**: not run here (`Build stage: ship-if-route`). It passed in CI on 300c66a.
- **A real Anki file**: test packages are built by the tests. Import a real `.apkg` exported by a recent Anki, with several decks and long HTML notes, to check that the new limits refuse nothing legitimate.
- **A real Turso account and Vercel**: nothing is online. `--online` and `make rollback` were read and tested on their arguments only, never run against an online database.
- **Real Google sign-in and real administrator ids**: only the mock was used.
- **`Smoke test`, `Deploy`, `Rollback`, `Secret scan`**: `—` in `AGENTS.local.md`, so not run.

## Verdict

Max severity: major
Ship allowed: yes
