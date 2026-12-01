# Session 1 review

Date: December 1, 2026. Reviewer: the implementing Codex assistant.
This is a self-review, not an independent agent review.

## Observed validation

- All five `unittest` tests passed locally on Python 3.14.4.
- `node --check static/app.js` passed.
- A real `/api/discover` request for finance in Dallas returned HTTP 200 and
  five possible profiles using the configured OpenAI account and `gpt-5-mini`.
  This was one live query, not a comprehensive search-quality evaluation.
- The browser sample flow returned three fictional finance examples, clearly
  labeled as samples. No sample card linked to a real person.
- Inspected the sample results at 1280 × 900 and 390 × 844. The page fit each
  width without horizontal overflow. No browser console errors were observed.
- The temporary browser viewport override was reset after verification.

## Boundaries and remaining work

- The real profiles' biographical details have not been independently verified.
  Search URL provenance checks do not prove every claim in an AI summary.
- The simple education pattern can miss valid phrasing or misread negation.
  Its output is explicitly a summary mention to verify, not verified alumni status.
- Live trial coverage is limited to one career and city. Relevance across the
  other categories, incomplete results, and repeat-search quality need review.
- The browser flow was tested in sample mode; the live backend was tested
  separately. A complete live browser search remains a useful next user trial.
- There is no database, saved-contact workflow, authentication, or public
  deployment yet. Paid search needs access/usage controls before public hosting.
- The student's substantial code contribution, personal README sections,
  reflection, demo video, portfolio entry, and course submission remain ahead.

GitHub creation, source synchronization, and CI are checked after this file is
committed; their final results are reported in the chat and GitHub run history.

## Personalization increment review — December 1, 2026

Reviewer: the implementing Codex assistant; this remains a self-review.

- All eight local tests passed. Added coverage for company focus without a school
  requirement, student-athlete terminology, profile persistence, invalid edits,
  malformed keywords, and keeping the full profile out of external API calls.
- Two live keyword-only trials returned HTTP 200 with five possible profiles
  each. The full resume profile was not sent to OpenAI in these trials.
- Browser sample search using the student-athlete suggestion returned one clearly
  fictional example with local background-overlap reasons. Saving the profile
  succeeded and its name and suggestions survived reloading the page.
- The expanded profile editor fit a 390-pixel viewport without horizontal overflow.
- The raw resume and local profile are excluded from Git. Only a fictional profile
  example is tracked. No contact details were imported into the saved profile.

Limits: two live queries do not establish accuracy across all career areas. The
local explanation checks term overlap, not verified relationships or shared life
experience. Student-athlete variants include football, which may produce broad
matches. Suggested keywords remain editable; new resume PDFs are not imported
automatically. Authentication and usage limits are still needed before publishing
the personalized app or a paid live-search endpoint to the public.
