# First Connection

Personalized networking workspace for the CMU final project. This is a development
milestone, not the completed course submission.

## Student-written project description

To be written by Takashi: describe the problem, how to use the project, and the
features you are most proud of. The personal AI-use summary and citations also
remain to be written. These placeholders do not satisfy the final README requirement.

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
- Hosted mode with a protected owner workspace and isolated public practice sessions.
- Twenty-seven meaningful automated tests and a GitHub Actions workflow.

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

Only the search query goes to OpenAI. The full professional profile stays in the app's storage
and is used to rank results and explain term overlap. Student-athlete searches
include related phrases and football. `FAST` expands to Financial Analyst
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
progress. Notes and contact records are not sent to OpenAI. Local runs use this
computer's files; hosted runs use the configured private server storage.
Reminders appear inside the app; no messages or calendar notifications are sent.
The due-date calculation uses America/New_York calendar dates.

Sample results have a **Save practice contact** button and a separate practice
list. They do not count toward your real saved contacts. Unsaved contact edits
block list refreshes and filter changes so those actions do not discard a draft.

### Tests

```sh
python -m unittest discover -s tests -v
```

### Hosted deployment

`render.yaml` prepares a free Python web service with Gunicorn and a `/healthz`
endpoint. The production server uses
one process and four threads, with a timeout longer than the search API timeout.
The user chose free hosting and accepted that saved server data resets on restart.
A local build or planned Blueprint is not proof that the app is publicly live.

Set `DEPLOYMENT_MODE=hosted`, `APP_DATA_DIR`, `APP_SECRET_KEY`,
`WORKSPACE_PASSWORD_HASH`, and `OPENAI_API_KEY` in Render's environment settings.
The session secret must be strongly random; the password hash is generated with
Werkzeug. Secret values belong in hosting configuration, never source or this file.
The `.python-version` file selects Python 3.14; Gunicorn's configuration reads
the host's `PORT`. Start with `gunicorn --config gunicorn.conf.py app:app`.

The public URL starts with a fictional profile and sample discovery. Each
browser's signed session has separate practice files; clearing its cookie loses
access to that practice session. Opening the private workspace requires the
owner password and reveals only the owner's profile and contacts. Anonymous
visitors cannot use live discovery or save real contacts. Hosted live search is
capped at three attempts per minute and twenty per UTC day across workers.
The owner password is shared-workspace access, not a multi-user account system.

Persistent storage would be required to retain server-side records across restarts.
Render's free filesystem does not provide this persistence. The local resume
profile and database are excluded from Git and are not automatically included
in source. The owner's initial professional profile can be supplied separately
through the private `BOOTSTRAP_PROFILE_JSON` environment entry; edits still reset
on a free-server restart. Contact imports use the protected workspace API.

### Limits of this version

Search summaries are generated text, not verified quotations. Matching a URL to
search sources does not independently validate every statement about the person.
A CMU mention may mean employment rather than education, and a city mention may
refer to a past role. A professional's location does not establish remote
internship availability. Relevance is not a prediction that someone will reply.

The app includes hosted access and usage controls; its actual deployment state
is recorded in the deployment review. It does not send outreach or implement
LinkedIn login or automated profile fetching. Search accuracy and source review
remain the user's responsibility.

### AI contribution and sources

The initial implementation, specification organization, technical documentation,
and tests were generated with Codex assistance. Takashi selected the problem,
automatic-discovery requirement, locations, target timing, and API account.
No code is currently claimed as independently written by Takashi. The prompt log
records actual user prompts; his own substantial code contribution remains ahead.

- [OpenAI web search](https://developers.openai.com/api/docs/guides/tools-web-search)
- [OpenAI structured outputs](https://developers.openai.com/api/docs/guides/structured-outputs)
- [Flask documentation](https://flask.palletsprojects.com/en/stable/)
- [CMU informational interview guide](https://www.cmu.edu/career/documents/quick-tips/informational_interview_guide_24.pdf)
- [Render Flask deployment](https://render.com/docs/deploy-flask)
- [Render persistent disks](https://render.com/docs/disks)

The personal reflection has not been generated or drafted.
