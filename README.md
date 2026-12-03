# First Connection

Personalized networking workspace for the CMU final project.

[Open First Connection](https://first-connection-takashi.onrender.com)

## Student-written project description

This project is one I expect to use personally in the future, along with the
interactive portfolio I made. For context, I am a business major. This website
helps me research LinkedIn profiles that match the criteria I select. I am
especially excited that I can search for CMU alumni who live in Dallas, Texas,
where I am from. I focused mainly on the website's features rather than the UI
and visuals, so at the moment of submission it still has an AI-generated look.

I have been struggling to find meaningful connections through LinkedIn and feel
behind my peers. To use this website, select your search criteria and run a
search. You can then save the contacts you find in a list. The website does not
connect to your actual LinkedIn account; it searches for public profiles. It is
tailored specifically to me, with the filters and criteria I wanted.

### AI tools I used

I used ChatGPT in the desktop app and Codex in VS Code. The
[prompt log](prompt_log.md) records the prompts, tools, and development process.

### Secret setup

I stored the API key that connects to my OpenAI account in my local `.env` file
and in Render's environment settings for the deployed app. Render receives the
key so the server can make OpenAI requests, but the key is not included in the
public GitHub code or sent to visitors' browsers. Render stores a
`WORKSPACE_PASSWORD_HASH` to check the password I enter when signing in, rather
than storing the actual workspace password. I sign in with my password, not
with the hash.

## AI-generated technical documentation

### Current behavior

- A Flask web interface with separate HTML, CSS, JavaScript, search, and matching layers.
- One or more career filters for finance, consulting, analytics, sales, and startups.
- Pittsburgh, Dallas, or location-independent exploration for remote interests.
- OpenAI Responses API web search of public professional profile results.
- Returned profile URLs checked against the search tool's source URLs.
- Visible match reasons and AI-assisted summaries labeled as unverified.
- An explicitly fictional sample mode that works without credentials or API calls.
- A locally saved professional profile with an editor and keyword suggestions.
- Keyword/company focus that can discover relevant people outside your school.
- Local explanations of keyword overlap with your background.
- A local SQLite contact book with notes, outreach status, and editable dates.
- Suggested next actions, a due list, and separate fictional practice contacts.
- Hosted mode with a password-protected owner workspace and public practice sessions.
- 27 meaningful automated tests and a GitHub Actions workflow.

### Run locally

Use Python 3.14, create a virtual environment, and install the dependencies:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5002. See [START_HERE.md](START_HERE.md) for the layer map
and [SPEC.md](SPEC.md) for the agreed first-session scope.

For live search, set `OPENAI_API_KEY` in a local `.env` file, using
`.env.example` as the template. `OPENAI_MODEL` defaults to `gpt-5-mini`.
Secrets remain server-side and `.env` is ignored. No keys are needed for tests
or fictional demonstrations. Actual API access and billing must be available.

### Personalization

Check one or more **Career areas**. The search looks for people matching any
selected area, and cards explain which areas appear in their summaries. Selecting
several areas combines them into one live request, with up to five profile
suggestions overall. It does not launch a separate paid request for each area.
These are career interests, not verified academic majors.

Open **Review or edit your background** to save education, experience, incoming
roles, activities, projects, skills, and up to 16 suggested keyword phrases.
The app saves this professional profile to `instance/profile.json`, which is
ignored by Git. A new checkout starts with a clearly labeled fictional example.
The actual local resume file and the personal profile are not published.

Click a suggested keyword or type your own. A focus adds that company, skill,
or shared experience to the chosen career and location. Without a focus, the
search covers your career and location across schools. **Use my background to
rank results** adds local school and background-overlap bonuses; it does not
restrict the search to your school. Turning it off removes those bonuses.

Check **CMU education only** to add an explicit education requirement. It is off
by default and works independently of background ranking, including alongside a
keyword. The query targets CMU, and returned summaries must mention CMU or Tepper
education. Employment at CMU alone, negated education claims, and unverified
education phrases do not qualify. The filter can miss people whose education
is absent from search summaries; every apparent education match still needs
verification in the source profile. Turn it off to search broadly again.

Business analytics covers business analyst, business analytics, data analyst,
and business intelligence terminology. The results show a readable search scope.
If no profiles display, the app distinguishes no suggestions from unconfirmed
source links and summaries that do not establish the requested career or keyword.
No automatic extra paid search is triggered by an empty result.

Only the search query goes to OpenAI. The full professional profile stays in
the app's storage and is used to rank results and explain term overlap.
Student-athlete searches include related phrases and football. `FAST` expands to Financial Analyst
Student Training, avoiding matches on the ordinary word “fast.” All result
claims and apparent shared experiences still need source verification.

The initial profile was organized from a local resume during development. This
version does not automatically parse new PDF uploads or synchronize resume edits.
Use the profile editor to keep the saved background and suggestions current.

### Save contacts and plan your next step

Choose **Save contact** on a live search result, then open **Saved contacts**.
Under **Notes, status, and dates**, record your notes, outreach status, last
contact date, and next action or conversation date. Save the changes to update
the guidance on the card. Use the status and due filters to decide what to do next.

The statuses are Saved, Contacted, Connected, Replied, Chat scheduled, Met,
Followed up, and Paused. A Contacted record with a last-contact date gets a
suggested follow-up date two weeks later, following CMU's informational interview
guide. An explicit next-step date overrides the suggestion. Paused contacts do
not appear in the due list; marking Followed up does not create another automatic
follow-up date. Guidance is a starting point, and every date remains editable.

Records are stored in `instance/contacts.sqlite3`, excluded from Git. Saving the
same profile again preserves its original search snapshot, notes, dates, and
progress. Notes and contact records are not sent to OpenAI. Local runs store
records on this computer; hosted runs store them on the Render server.
Reminders appear inside the app; no messages or calendar notifications are sent.
The due-date calculation uses America/New_York calendar dates.

Sample results have a **Save practice contact** button and a separate practice
list. They do not count toward your real saved contacts. Unsaved contact edits
block list refreshes and filter changes so those actions do not discard a draft.

### Tests

```sh
python -m unittest discover -s tests -v
```

### Public deployment

The app is deployed at https://first-connection-takashi.onrender.com. Public
visitors can use fictional practice searches. The private workspace requires
the owner password and provides live discovery and the owner's saved contacts.
The free Render service uses temporary storage, so saved contacts and profile
edits can reset when the service restarts. The original local profile and
contact database were not automatically uploaded to Render.

### Limits of this version

Search summaries are generated text, not verified quotations. Matching a URL to
search sources does not independently validate every statement about the person.
A CMU mention may mean employment rather than education, and a city mention may
refer to a past role. A professional's location does not establish remote
internship availability. Relevance is not a prediction that someone will reply.

The hosted app includes password-protected owner access and live-search usage
limits. It does not send outreach or implement LinkedIn login or automated
profile fetching. Search accuracy and source review remain the user's
responsibility.

### AI contribution and sources

The initial implementation, specification organization, technical documentation,
and tests were generated with Codex assistance. Takashi selected the problem,
automatic-discovery requirement, locations, target timing, and API account.
Takashi reports using ChatGPT in the desktop app and Codex in VS Code. AI also
proofread his supplied introduction and reflection text and corrected the
secret-setup explanation. These edits are recorded in [prompt_log.md](prompt_log.md).
No code is currently claimed as independently written by Takashi. The prompt log
records actual user prompts; his own substantial code contribution remains ahead.

- [OpenAI web search](https://developers.openai.com/api/docs/guides/tools-web-search)
- [OpenAI structured outputs](https://developers.openai.com/api/docs/guides/structured-outputs)
- [Flask documentation](https://flask.palletsprojects.com/en/stable/)
- [CMU informational interview guide](https://www.cmu.edu/career/documents/quick-tips/informational_interview_guide_24.pdf)

The separate [REFLECTION.md](REFLECTION.md) contains a short draft based on
Takashi's supplied text, with AI-assisted proofreading and technical corrections.
