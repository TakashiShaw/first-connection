# First Connection

Status: session 2 — personalized discovery prototype, not the finished submission.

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

## Later milestones

1. Review live search quality and adjust the matching rules with Takashi.
2. Save contacts, notes, outreach status, and follow-up dates in a database.
3. Add grounded research briefs or editable outreach drafts if time permits.
4. Test the full workflow, deploy a public demo, and add a portfolio entry.
5. Takashi writes the required README content and reflection, records his demo,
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
