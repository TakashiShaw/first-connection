# First Connection

Status: discovery with multiple career areas, personalization, optional CMU
education filtering, and local contact tracking; not the finished submission.

## The problem

Takashi is a CMU business student exploring summer 2027 internships in finance,
consulting, business analytics, sales, and startups. Target locations are
Pittsburgh, Dallas, and remote. He wants to discover people automatically and
understand how and when to begin networking.

## Product goal

Help a student find relevant public professional profiles, understand the
evidence behind each match, and take a small, appropriate networking step.

## Session 1

- Establish readable, separate frontend, backend, search, and matching layers.
- Search public web results through OpenAI web search on the server.
- Show source links and clearly labeled AI-assisted summaries for possible contacts.
- Explain matches with explicit evidence; missing information stays unknown.
- Clearly distinguish live search from a fictional demonstration.
- Cover the core matching and input-validation rules with meaningful tests.
- Create the GitHub repository and push this first milestone.

Live discovery requires a configured search provider. The interface must say
when it is unavailable; sample contacts must never appear to be live results.
Provider setup and the outcome of any live trial will be recorded honestly.

## Matching rules for the first prototype

- Look for an individual professional profile rather than a job listing or
  company directory. Session 1 focuses on publicly indexed LinkedIn profiles.
- Prefer a relevant career area and explicit CMU education evidence.
- Treat location mentions as possible matches, not confirmed current locations.
- A mention of Carnegie Mellon alone does not establish alumni status.
- A profile's relevance does not establish willingness to help, hiring status,
  or the availability of a summer 2027 internship.
- Show the reasons behind ordering. Do not present a response probability.
- Deduplicate profile URLs and check each against the search tool's source URLs.
- Label summaries as AI-assisted and unverified; do not present them as quotations.

These rules are an initial proposal to review with Takashi. The matching module
is a planned opportunity for him to write or meaningfully modify code.

## Remaining milestones

1. Review live search quality and adjust the matching rules with Takashi.
2. Add grounded research briefs or editable outreach drafts if time permits.
3. Test the full workflow, deploy a public demo, and add a portfolio entry.
4. Takashi writes the required README content and reflection, records his demo,
   and completes the course submission.

## Boundaries

This prototype uses public search results. It does not log in to LinkedIn,
scrape LinkedIn pages, send messages, guess private contact details, or claim
complete coverage of LinkedIn. External search excerpts are untrusted data.
The public demo will use sample data until personal saved records have an
appropriate access design.

## Definition of the first milestone

The app runs locally, its layers can be inspected in VS Code, automated tests
pass, live search either works or reports its missing configuration accurately,
and the repository contains a truthful record of this session. Database-backed
contact management and final deployment are outside this milestone.

This specification was organized with Codex assistance from Takashi's requests.

## Personalization increment — December 1, 2026

Takashi liked the initial results and requested a version catered to his resume,
with keyword searches such as a particular company or student-athlete background.

- Save a structured professional profile locally and allow review and editing.
- Provide reusable, editable keyword suggestions from that profile.
- With an explicit keyword, broaden beyond the original mandatory CMU filter.
- Support student-athlete terminology variants and disambiguate organization names.
- Match the selected focus against returned summaries, with source-verification language.
- Use background term overlaps locally to explain ordering, without inventing shared facts.
- Send only the search query to OpenAI; the full professional profile stays local.
- Keep the raw resume, contact details, and personal profile outside the public repository.
- Preserve explicitly incoming experience as incoming; do not claim completed work.
- Add meaningful regression tests, verify the interface, and push this real increment.

Automated PDF upload, resume synchronization, contact saving, and a database are
outside this increment. The initial professional profile was organized from the
user's local resume; new edits can be made through the profile form.

## Contact-tracking increment — December 1, 2026

Takashi reported that the existing version worked and asked to add the next steps.
This increment completes the planned database-backed contact workflow:

- Save a public search result with its source and original search context.
- Preserve notes and progress when the same canonical profile is saved again.
- Track Saved, Contacted, Connected, Replied, Chat scheduled, Met, Followed up,
  or Paused status, with editable contact and next-step dates.
- Show simple next-action guidance and due/overdue filters. Suggest one follow-up
  after two weeks for initial outreach, based on CMU's informational interview
  guide; do not generate an ongoing series of reminders after a follow-up.
- Keep practice records separate from live contacts in the interface and counts.
- Store records in ignored local SQLite storage; keep notes out of search calls.
- Preserve unsaved contact edits during list refreshes and filter changes.
- Cover persistence, duplicate saves, validation, calendar rules, practice
  separation, and storage failure with meaningful tests. Check the browser flow.

The app suggests actions; it does not send messages or calendar notifications.
Dates are interpreted in America/New_York. Authentication and a design for safe
public hosting remain outside this local increment. The project now includes
frontend/backend communication and use of a database, two of the assignment's
listed technical components. The student's own substantial code work and final
submission deliverables remain required.

## Search-scope correction — December 1, 2026

Takashi reported an empty Business analytics / Dallas search with no keyword.
The old query builder silently added his school when background ranking was on.
A live retry returned five results, so the exact original empty response was not
reproduced. The hidden restriction still contradicted the apparent form scope.

- Search the selected career and city without an implicit school requirement.
- Keep school and background evidence as local ranking preferences.
- Include common analytics titles rather than only business analyst.
- Display the actual search scope in plain language.
- Distinguish no suggestions, unsupported profile links, and nonmatching summaries
  when a completed search displays no profiles. Retain source-link validation.
- Keep one paid request per explicit live search; do not add automatic retries.
- Cover these behaviors with regression tests and verify a live browser search.

## Optional CMU education filter — December 1, 2026

Takashi asked to retain CMU education as an optional addition to a search.

- Add an unchecked-by-default CMU education only checkbox.
- Make this requirement independent of background ranking and compatible with
  career, city, and keyword choices. Do not silently add or remove it.
- Target CMU in the query and require an education mention in the returned
  summary. CMU employment alone and uncertain or negated education do not qualify.
- Show the selected school scope and suggest turning it off when a narrow search
  is empty. Retain source-link checks and source-verification language.
- Check the combined behavior in tests and the browser, then push the increment.

Education filtering uses conservative text evidence from search summaries. It
does not independently verify a degree or distinguish alumni from current
students in every case. Missing public education evidence can exclude valid
connections; the broader option remains available.

## Multiple career areas — December 1, 2026

Takashi confirmed the previous version worked and requested broader searching
through selecting several areas at once, if manageable. The current categories
are career interests rather than verified academic majors.

- Replace the single career dropdown with accessible checkboxes. Require at
  least one selection and preserve the familiar initial Finance selection.
- Combine selected career alternatives with OR in one live provider request.
- Accept a profile matching any selected area. Explain those matches and display
  a profile only once. Do not increase its score simply for covering more areas.
- Keep keyword, city, optional CMU education, background ranking, sample/live
  separation, and source provenance behavior intact.
- Validate the new careers list while retaining earlier single-career requests.
- Verify combinations, empty selection, responsive controls, and a live query.

The next priorities are student code ownership, public deployment with appropriate
access controls, a portfolio link, and the remaining submission materials.

## Deployment preparation — December 2, 2026

Takashi requested deployment. Preserve the existing Python stack and prepare
Render hosting rather than replacing the backend to fit another runtime.

- Run the app through Gunicorn with a health endpoint and Python version selection.
- Use a persistent disk for profile, SQLite contacts, and usage-limit records.
- Separate public fictional practice data by signed browser session.
- Require owner password access for real contacts, private profile, and live search.
- Keep secret values outside source, use secure cookies in hosted mode, reject
  foreign origins for mutations, protect sign-in with a CSRF token, and prevent
  caching private API responses.
- Bound hosted live searches across workers and throttle password attempts.
- Verify the production startup and public practice flow before publishing.
- Prepare the actual infrastructure plan for review before starting a new paid
  hosting subscription. Do not claim a planned service is a deployed service.

The private local profile/database remain excluded from deployment source. Any
authorized import to the owner's hosted workspace is a separate verified step.
