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

## Contact-tracking increment review — December 1, 2026

Reviewer: the implementing Codex assistant; this remains a self-review.

- All fourteen local tests passed. Six added tests cover duplicate saves without
  losing progress, date boundaries and guidance, invalid edits preserving notes,
  fictional/live source separation, API persistence across app instances without
  search calls, and corrupt database handling without resetting records.
- JavaScript syntax checks passed for `app.js`, `contacts.js`, and `dom.js`.
- A temporary browser server and isolated SQLite database were used for QA;
  the user's existing server and real contact storage were not changed.
- The sample browser flow saved a practice contact, recorded notes and outreach,
  and retained both after reloading. Refreshing with unsaved edits was blocked
  with an instruction to save first. The edits remained present.
- The two-week follow-up suggestion appeared due on the expected date. Due-only
  filtering included it; pausing the contact removed it. Setting a conversation
  date and Chat scheduled updated the next action and scheduled-chat count.
- Repeating the sample search recognized the existing contact and disabled the
  save button. Notes and progress remained intact. Practice contacts did not
  increase the real-contact navigation count.
- Inspected the contact interface at 1280 × 900 and the expanded editor at
  390 × 844. Neither viewport had horizontal overflow, and no browser console
  errors were observed. The viewport override was reset and QA server stopped.

The database is local and excluded from Git, alongside the private profile and
API key. This increment makes no live API calls for contact management. Guidance
is based on status and dates, not knowledge that a person has actually replied;
the user must keep records current. Reminders appear only in the app. Public
deployment, authentication/usage controls, the student's code contribution, and
the remaining course deliverables still need work. GitHub synchronization and
CI for this increment are verified after committing and reported in the chat.

## Search-scope correction review — December 1, 2026

Reviewer: the implementing Codex assistant; this remains a self-review.

- Inspected the old query for Business analytics / Dallas with no keyword. It
  included the saved school and only the business analyst title.
- A live retry of that old query returned five generated, source-supported,
  displayed profiles. The user's exact empty response was not reproduced and its
  original rejection stage is unknown; the hidden school requirement was verified.
- Removed implicit school anchoring while preserving local background ranking.
  Added analytics title alternatives, visible scope, and separate empty-result
  explanations without relaxing URL provenance checks or adding paid retries.
- All sixteen tests passed locally. New regression coverage checks identical
  queries with background ranking on/off, school ranking differences, analytics
  terminology, and each empty-result stage. JavaScript syntax checks passed.
- A live browser search with the updated app, Business analytics / Dallas,
  no keyword, and background ranking enabled displayed five possible profiles
  with the scope 'Business analytics · Dallas · All schools'. No console errors
  were observed. The QA server used isolated contact storage and was stopped.

Two successful trials do not guarantee repeated search quality or verify every
biographical claim. Search output can vary. Contact notes, the full resume
profile, and the API key remain local. CI for the correction is checked after
the commit and reported in chat.

## Optional CMU education filter review — December 1, 2026

Reviewer: the implementing Codex assistant; this remains a self-review.

- All eighteen tests passed. Added coverage for CMU/Tepper education versus
  employment, other schools, negated and unverified education, independent
  background ranking, keyword combinations, invalid checkbox values, and a
  useful empty-result message. JavaScript syntax checks passed.
- Browser QA confirmed that the checkbox starts off. The finance/Dallas sample
  search displayed three examples with it off and two with it on. Adding the
  student-athlete keyword while background ranking was off left one example.
- One live Business analytics / Dallas search with CMU education only on and
  background ranking off displayed two possible profiles with CMU education
  mentions and the matching visible search scope. No console errors were seen.
- The QA server used isolated contact storage and was stopped after verification.

This is a summary-evidence filter, not independent degree verification. Its
conservative phrase rules may miss valid education descriptions; claims in AI
summaries still need checking in the source. No full resume or contact notes
were transmitted. The public source excludes all local private storage. GitHub
CI is verified after committing and reported in chat.

## Multiple career areas review — December 1, 2026

Reviewer: the implementing Codex assistant; this remains a self-review.

- All twenty local tests passed. Added coverage for any-area matching, visible
  area labels, unique profiles, invalid/empty selections, one combined provider
  call, and keyword/CMU requirements. Earlier single-career requests still pass.
  JavaScript syntax and whitespace checks passed.
- Browser sample QA selected Finance and Sales and displayed four examples.
  Requiring CMU education reduced this to three; adding student athlete reduced
  it to one. Removing every career selection showed an inline error and retained
  the existing results rather than starting a search.
- Inspected the new checkbox controls at 1280 × 900 and 390 × 844. Both layouts
  fit without horizontal overflow. The viewport override was reset afterward.
- One live Finance + Business analytics / Dallas search returned five possible
  profiles in a single request. Cards identified evidence for either or both
  selected areas. No console errors were observed. The isolated QA server was
  stopped, leaving the user's original local server unchanged.

A combined search still asks for up to five suggestions overall and may favor
one area. It does not guarantee equal representation of each interest, verified
academic majors, current locations, or willingness to help. Local private data
remains excluded from Git. CI for this increment is checked after committing.

## Deployment preparation review — December 2, 2026

Reviewer: the implementing Codex assistant; this remains a self-review.

- Added Gunicorn 27.0.1, a Python version file, Render configuration, persistent
  data-directory configuration, and a health check. Gunicorn's configuration
  check passed and the production server started locally.
- All twenty-six tests passed. Six new tests check anonymous access restrictions,
  isolated practice profiles/contacts, owner login/logout, CSRF and foreign-origin
  rejection, secure cookies, no-store headers, cross-worker limits, and failure
  to start hosted mode without a session secret. One early test caught a secure
  cookie default not following a test configuration override; it was corrected.
- Browser QA through Gunicorn loaded the public fictional profile, ran sample
  search, saved a practice contact, and showed the session-specific storage label.
  The sign-in page displayed a clear incorrect-password error. No browser console
  errors were observed. The isolated QA server was stopped.
- Connected Render and inspected the existing workspace/services without changing
  them. The new service has not been created or billed at this preparation stage.
- The hosting proposal uses paid persistent storage because free local files
  are erased on service restarts. Infrastructure approval and production
  verification remain outstanding until recorded below.

### Free hosting selection

Render created an unapplied Blueprint (`exs-dc8esrnf3r2c73emva3g`) but refused
the paid plan with `need_payment_info`. No paid resources were approved. Takashi
then explicitly selected free hosting and accepted saved-data resets. The source
configuration was changed to free compute without a disk. An optional private
environment seed restores the owner's initial profile when storage is empty;
practice sessions never receive it. All twenty-seven tests passed, including
this seed isolation and preservation of newer saved edits while files exist.
The local workspace remains unchanged. Actual free-service creation and
production checks are recorded after they succeed.

## Confirmed Render deployment — December 2, 2026

- Created the free service `srv-dc8ev17lot8c73aingrg` in the existing Render
  workspace, without modifying the user's other services or approving paid
  resources. The unapplied paid Blueprint was not used for publication.
- Render reports deploy `dep-dc8ev1nlot8c73ainiv0` as live for source commit
  `df27ff710b6d663774b5afbd9b1be67a35fb44cf`.
- Public URL: https://first-connection-takashi.onrender.com.
- The homepage and `/healthz` returned HTTP 200. Public practice uses the example
  profile and successfully returned three fictional finance/analytics results.
  Anonymous live search was rejected with HTTP 401.
- Verified password sign-in using the ignored local credential file without
  displaying the password. The signed-in configuration enabled live search.
  A hosted Finance + Business analytics / Dallas query returned HTTP 200 and
  five possible profiles. Sign-out removed owner access.
- Render returned no recent error logs. GitHub Actions run `47035165547` passed
  all twenty-seven tests for the deployed source commit.
- The direct service creation uses Render's default TCP health check. The
  application HTTP health endpoint is available and verified; the optional
  Blueprint's HTTP health setting was not applied to this directly created service.
- Automatic approval review rejected exporting the complete saved professional
  profile without explicit permission. Deployment proceeded without that profile
  entry. It was not copied through another route. The public example and private
  owner workspace remain separate; the owner can edit the hosted profile manually.
- The workspace password, password hash, session secret, and OpenAI key are
  excluded from Git. `.env.render` is an ignored local credential file.
- Free hosting can reset profile edits, contacts, and usage counters on restart.
  The user explicitly accepted this limitation. No durable-storage claim is made.
- The user's unsaved README introduction was not saved, edited, or staged by the
  assistant. The code-contribution step is set aside at the user's request.

This completion record changes documentation only. Its commit uses `[skip render]`
to avoid restarting the already verified free service for a documentation update.
