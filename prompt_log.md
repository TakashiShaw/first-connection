# First Connection — prompt log

## Tools and authorship

- Date: December 1, 2026, America/New_York.
- Codex desktop assistant: planning, source review, initial implementation,
  documentation, tests, and GitHub setup. The exact deployed Codex model ID is
  not independently exposed in this workspace, so it is not guessed here.
- OpenAI API: selected by Takashi for the app's live web search; the configured
  default is `gpt-5-mini`.
- Local tools: Python, Flask, Git, GitHub CLI, and VS Code.
- Student decisions: automatic discovery, help with beginning networking,
  summer 2027, Pittsburgh/Dallas/remote, broad business interests, 6–8 hours.
- Student-written or meaningfully modified code so far: none claimed.

This log records real prompts and observed work. It does not claim eight hours
of completed effort or distribute today's work across invented dates.

## Important user prompts, verbatim

### Initial request (the supplied assignment screenshots are separate references)

```text
this is all the information reguarding my final project for this class. I am a business major and dont really know what direction to go in for this project. also he told us to have multiple comits into github so we know we did not do it all in one day, so i am just working incrementally towards the goal right now. ask me any quesitons that would help you give me ideas on what to build. also look into my interaction portfolio, my github folder, and my chatgpt folder so see what projects i have build already
```

### Choosing the problem

```text
question. would we be able to build something that helps research people through linked in? i dont know how realiztic that is but i am trying to network and find internships right now which is mt most pressing concern
```

### Clarifying the core feature

```text
1. all the above. 2. i dont really even know how to connect with people and when i should be doing so. 3. automaticlaly discovering poeple
```

### Answers to the location and time questions

```text
Summer 2027 — Pittsburgh, Dallas, and remote
```

```text
About 6–8 hours
```

### Authorizing the first session and repository

```text
okay. go ahead and start working on the first session. first create a file. i am going to open in in VS code to see all the layers easier. once that i created, create a github repo and push the very first version of it. from there we'll keep improving it and pushing it out.
```

### Selecting the live-search provider

```text
I already use the OpenAI API and want to reuse that account
```

## Session 1 development record (AI-generated factual notes)

- Reviewed the assignment and local portfolio, finance dashboard, PackCheck,
  Movie Night Matchmaker, Crossy Road, and Tartan Up sources/documentation.
- Tested public web queries during planning. Observed misleading school and
  location matches, motivating explicit verification language in the design.
- Created `SPEC.md` first, followed by the separate app layers.
- Initially prepared a Brave Search adapter. Before the first commit, Takashi
  chose OpenAI, so the adapter was replaced with OpenAI web search.
- Configured an existing local API key without printing its value or changing
  the earlier project. The new `.env` is ignored and excluded from publication.
- Kept fictional examples separate from live discovery and rejected generated
  URLs absent from the search tool's sources.
- Validation and remaining limitations are recorded in `REVIEW.md`.
- One real OpenAI-backed finance/Dallas request returned five possible profiles.
  The five local tests passed, and the sample workflow was inspected at desktop
  and phone widths. These checks do not establish all profiles' factual accuracy.

The in-app search instructions are preserved verbatim in `services/search.py`.
Future sessions should append their actual prompts and observed results here.

## Personalization increment — December 1, 2026

### User feedback, verbatim

```text
i like the results. in the final result i definantly want it ot be more catered to the user. in this case i want to cater it to me specifically. it would be good for me to be able to key word search certain words maybe. but since this is for me, id want it to already know everything thats on my resume and keyword search from there, for exmaple. pharos capital group, or student athlete
```

### Answer confirming the resume's incoming-role status, verbatim

```text
Yes, keep the incoming-intern status
```

### Implementation and observed decisions (AI-generated factual notes)

- Read and visually inspected the most recent located local resume. Organized
  professional information into an ignored local profile; omitted contact details.
- Added a profile editor, reusable keyword suggestions, optional focused searches,
  local background-overlap explanations, and atomic local profile saving.
- An attempted live validation with full professional context was blocked by
  automatic review before execution. Revised the design to keep the complete
  profile local and send only the selected search query to OpenAI.
- Two subsequent keyword-only live tests returned HTTP 200 and five possible
  profiles each: one company-focused query and one student-athlete query.
- Browser checks verified suggestion selection, filtered sample results, profile
  saving, and persistence on reload. Added tests for this increment.
- A new FAST regression test caught the query builder still using the short
  acronym when there was one expanded alias. Corrected it to search the full
  organization name before committing.
- No code in this increment is claimed as independently written by Takashi. The
  feature direction and confirmation of the incoming status are his contributions.

## Contact-tracking increment — December 1, 2026

### User request, verbatim

```text
please add the next steps. i checked that everything works
```

### Implementation and observed decisions (AI-generated factual notes)

- Took the user's successful trial as feedback on the previous increment and
  implemented the next planned milestone: saved contacts and networking progress.
- Added local SQLite persistence, notes, eight outreach statuses, editable dates,
  next-action guidance, due filtering, and a separate fictional practice list.
- Used CMU's informational interview guide for the initial two-week follow-up
  suggestion. An explicit date overrides it; paused records are not due, and
  recording a follow-up does not create another automatic reminder date.
- Preserved the original search context, notes, and progress on duplicate saves.
  Added guards against discarding unsaved contact edits through list controls.
- Kept all contact records and notes local and excluded from Git and search
  requests. No messages or calendar notifications are sent by this version.
- Fourteen local tests and JavaScript syntax checks passed. Browser QA used an
  isolated practice database and verified save/edit/reload, dates, filtering,
  duplicate recognition, practice separation, and desktop/mobile layouts.
- No implementation in this increment is claimed as independently written by
  Takashi. His user trial and direction remain recorded separately from AI work.

## Search-scope correction — December 1, 2026

### User questions, verbatim (screenshot supplied separately)

```text
does this mean no one was found?
```

```text
all i did was business analytics in dallas
```

### Investigation and correction (AI-generated factual notes)

- Found that the background-ranking option silently added the saved school to a
  no-keyword search. Business analytics used only business analyst in the query.
- Retried the old query once: five profiles were generated, passed source-link
  checks, and displayed. The exact original zero-result cause was not reproduced.
- Removed the hidden school restriction; background and school now affect local
  ranking only. Expanded analytics title terminology and displayed the scope.
- Added explanations separating no suggestions, unconfirmed profile links, and
  nonmatching summaries. Preserved source validation and one paid request per
  explicit search rather than adding automatic retries.
- All sixteen local tests and the JavaScript syntax check passed. An updated live
  browser search for Business analytics / Dallas returned five possible profiles.
  Source claims still require the user's review. No personal contact data was
  published or sent with the search, and no student code authorship is claimed.

## Optional CMU education filter — December 1, 2026

### User request, verbatim

```text
am i still able to have the cmu education add able?
```

### Implementation and verification (AI-generated factual notes)

- Added an optional CMU education only checkbox, off by default, separate from
  background ranking. It combines with career, location, and keyword filters.
- Added CMU education terms to the query only when explicitly selected. Required
  a CMU/Tepper education mention locally, excluding employment-only, negated,
  and unverified education descriptions. Preserved source-link checks.
- Showed the selected school scope and kept broad searches available by
  unchecking the option. Empty narrow searches explain how to broaden again.
- All eighteen tests and JavaScript syntax checks passed. Sample browser checks
  verified the toggle and keyword combination independently of background ranking.
  One live Business analytics / Dallas query with the filter on displayed two
  possible profiles. Their education claims still require source verification.
- No student implementation authorship is claimed for this increment. The
  request to retain optional CMU education filtering was Takashi's contribution.

## Multiple career areas — December 1, 2026

### User request, verbatim

```text
okay everything works great. i would want to be able to broaden search by allowing me to select multiple majors at once, but if that would be a lot of work than it is not neccasary. what are next steps
```

### Implementation and verification (AI-generated factual notes)

- Interpreted multiple majors as selecting several of the app's existing career
  areas. Replaced the dropdown with labeled checkboxes and any-area matching.
- Combined the chosen areas with OR in one provider request; retained keyword,
  location, CMU education, background ranking, and source-link behavior. Added
  visible matched-area explanations and preserved earlier single-career requests.
- All twenty local tests and JavaScript syntax checks passed. Sample browser QA
  verified multiple areas, CMU/keyword combinations, and an empty-selection error.
- Desktop and phone widths had no horizontal overflow. One live combined
  Finance + Business analytics / Dallas search displayed five possible profiles.
- Updated the remaining-work guide to prioritize the student's own substantial
  code contribution, public deployment, portfolio link, and course deliverables.
  Takashi's main README sections and reflection remain for him to write.
- No student code authorship is claimed for this AI-implemented increment.

## Deployment preparation — December 2, 2026

### User request, verbatim

```text
deploy it now
```

### Preparation and observed checks (AI-generated factual notes)

- Read Sites hosting guidance and found its Worker runtime differs from the
  existing Python app. Selected Render to retain the existing stack. Discovered
  and requested its connection, then verified access to the existing workspace.
- Prepared a Render service and persistent disk configuration, Gunicorn startup,
  public fictional practice sessions, and a password-protected owner workspace.
- Restricted live paid search and real contacts to the owner, added durable
  usage caps and password-attempt throttling, and configured hosted cookie,
  CSRF/origin, cache, and content-security protections.
- All twenty-six tests passed. The production startup check and browser public
  practice/save workflow passed; the sign-in error was handled clearly.
- No private profile, contact records, credentials, or resume files were included
  in source. Paid infrastructure approval and actual publication are recorded
  separately from preparation. No student code authorship is claimed here.

### Hosting choice, verbatim

```text
Free hosting — accept saved-data resets
```

Render's paid persistence plan stopped with `need_payment_info` before any
resources were applied. Takashi chose free hosting after its reset limitation
was explained. Removed the disk and paid plan from the hosting configuration.
Added an optional private initial-profile seed and a regression test proving it
is not served to public practice sessions. All twenty-seven tests passed.

## Render publication and verification — December 2, 2026

### User steering, verbatim

```text
i think it owuld be faster if you give me the directions to do it.
```

```text
please finish the tasks in render, for now ignore the part i have to edit code myself. i also did edit the introduction and just didnt hit save
```

### Observed completion (AI-generated factual notes)

- Created the approved free Render web service with the existing OpenAI account
  key and protected workspace settings. A generated workspace password is saved
  in the ignored local `.env.render`; no secret values were displayed or committed.
- Automatic approval review blocked inclusion of the full private profile in the
  Render environment because its export was not explicitly authorized. Retried
  service creation without that entry rather than moving it through another route.
- Render deploy `dep-dc8ev1nlot8c73ainiv0` became live. Verified the public demo,
  anonymous access restrictions, private sign-in, one real hosted search with
  five results, and sign-out. Recent Render error logs were empty, and GitHub CI
  passed all twenty-seven tests for the deployed source.
- Recorded the actual service URL and deployment identifiers in technical notes.
  Did not save or edit the user's unsaved README introduction. Set aside the
  student code-contribution work as requested, without changing authorship claims.

## README and supplied reflection edits — December 3, 2026

### User request, verbatim

```text
remove the claim that there is no public deployment, change the tests to 27. i used chatgpt in desktop and codex in CS code. proofreed the itroduction i wrote. make a reflections file. in it put, i often underestimete the amount of work ill personally have to do for these projects because my image of AI being magic and super fast is in my head. this class has tuaght me that that is simpitly not the case. this project combined back end and front end; the use of a database; th4e use of render for the public weblink; and the use of third party API use that is secured.edit that last part slightly to be good grammer and no typos. also add this part in the specific part  i stored the secret key that connects to my Open AI accound in my env file in render,  i use the workspace password hash as the password  wihtout storing the actual pasword on r4dner. render does not actually recieve my open ai api key
```

### Changes (AI-generated factual notes)

- Proofread Takashi's supplied README introduction, preserving its meaning.
- Recorded his reported use of ChatGPT desktop and Codex in VS Code.
- Updated the test count to 27, added the live URL, removed the outdated claim
  that authentication and public deployment were absent, and clarified hosted
  storage and free-service reset behavior.
- Corrected the supplied secret explanation: Render receives the API key through
  environment settings; the browser does not receive it. The password hash
  verifies the entered password and is not itself the login password.
- Created `REFLECTION.md` using only the supplied reflection ideas, with spelling,
  grammar, and technical wording edits. Labeled it as an AI-proofread draft;
  did not invent additional personal experiences or answers to missing questions.
- Left the user's existing edits to `templates/index.html` untouched.

## Expanded reflection from supplied words — December 3, 2026

### User request, verbatim

```text
i didnt have an i I didn't have an initial idea at first. I used AI to help idealize. And then once I realized that I could make something that like scrapes the web or like LinkedIn to be able to find accounts that helps me through my connections, then I asked AI how like plausible it was. And if it was like complex enough. And it agreed that it was. And so I just used Codex through VS Code and through desktop app to help create that. I chose Codex and ChatGPT mainly just because it's free. I don't have access to Claude because I don't want to pay for Claude when I have free Codex. And it's done really well for me throughout the year. And I like how I could have basically two agents working on it at the same time through VS Code and then through the desktop app. But usually I use the desktop app to give me like steps on what to do in VS Code. And then I use VS Code to actually do the steps, like Codex through VS Code. AI, we didn't like directly, it made a lot of decisions I didn't agree with when it made it to where I could only search through accounts that were like came from CMU, CMU educated, which obviously narrows down all the accounts I could find by a lot. And so I made sure that that wasn't like a necessary detail. Like I could choose on and off if I want to search through CMU alumni or if I just want to search through any education. And so I had it fix that. And then I made it to where I could select multiple criteria instead of just having one at a time. Future improvements if I had more time, I would definitely just make the UI look less like AI. I wasn't focused on that right now because of the fact that I just wanted to make it work and I'm going to be the only one using this. And so there's that. And then also I catered the criteria to be for me because it's my app. And so like the only two locations I have on there is Pittsburgh and Dallas because those are the only two locations I'm interested in. And then the criteria being all like different business majors because that's my, that's my field. And then question five. I'm definitely better equipped now because I understand how to work through VS Code and like Codex through VS Code and open all different files where I could like use the terminal and things like that. I didn't know how to do any of that before this class. And then also the desktop app, being able to access different files. It helped me search through my past projects in GitHub. And it like already knew I had access to my resume, which helped me faster create the criteria I wanted to in the app. And all these things were, all of these were things I did not know I could do with AI before taking this class. And so it just helped me be more efficient and make things more accurately tailored to me. those are my raw words. clean it up and add it
```

### Changes (AI-generated factual notes)

- Expanded `REFLECTION.md` from Takashi's supplied words, removing speech fillers
  and correcting grammar while preserving his examples, decisions, and opinions.
- Retained his earlier paragraph about underestimating the personal work involved.
- Clarified that the app uses public web search for LinkedIn profile results;
  it does not scrape LinkedIn. Used career areas for the selectable business
  interests and distinguished the two city options from remote exploration.
- Kept the AI-assisted proofreading disclosure. No personal experiences or
  independently authored code claims were invented.
- Updated the README reference so it no longer calls the reflection a short draft.

## Homepage publication and portfolio request — December 3, 2026

### User request, verbatim

```text
push this to github i realdy did video and turned it all in. they allow to edit after turn it. after pushing add this to my portfolio
```

### Changes (AI-generated factual notes)

- Takashi reported completing the video and submitting the project, and authorized
  pushing the remaining homepage edit and then adding the app to his portfolio.
- Preserved his new homepage introduction. Restored the missing closing `div`
  before the coach panel and normalized indentation before publication.
