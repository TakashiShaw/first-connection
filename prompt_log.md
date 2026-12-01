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
