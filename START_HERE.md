# Open this folder in VS Code

Open **the entire `15-113 Final Project` folder**, then start with this file.
The code is intentionally split into small layers so you can follow a search.

The deployed app is **https://first-connection-takashi.onrender.com**.
Its Render dashboard is https://dashboard.render.com/web/srv-dc8ev17lot8c73aingrg.
The confirmed service is on the free plan. Public visitors can try fictional
searches and practice contact tracking. **Open my workspace** signs in to private
data and live discovery. Your password is the `WORKSPACE_PASSWORD` value in the
ignored local `.env.render` file; never add that file to Git or show it on video.
Saved server changes can reset when the free service restarts. The original
local profile was not automatically copied to Render; the hosted profile editor
can be used after signing in. Deployment identifiers and verification results
are recorded in `deployment/render.json`.

## Follow the layers

```text
templates/index.html       The page: form, explanation, and results area
        |
static/app.js              Collect choices and send a request to Python
        |
app.py                    Flask routes: validate input and choose live or sample
        |
services/search.py         OpenAI web search and checks on returned source URLs
        |
services/matching.py       Your matching rules: career, CMU evidence, location
        |
static/app.js              Turn the returned JSON into readable result cards
```

`static/styles.css` controls the appearance. `data/demo_profiles.json` contains
only fictional people for a demonstration without API calls.

`services/profile.py` validates and saves the professional profile.
`GET /api/profile` and `PUT /api/profile` serve the editor. The actual background
lives in the ignored `instance/profile.json`, outside the public source code.

For contact saving, follow a second path:

```text
static/contacts.js         Save a result, edit notes/status/dates, filter the list
        |
app.py                    GET/POST /api/contacts and PATCH /api/contacts/<id>
        |
services/contacts.py       SQLite persistence and explainable next-step rules
        |
instance/contacts.sqlite3  Local records; excluded from the public repository
```

`static/dom.js` provides a shared plain-text rendering helper for search results
and personal notes.

## Run the prototype

In the VS Code terminal, from this project folder:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Open **http://127.0.0.1:5002**. Keep the terminal running while you use the app.
For later runs, you only need to activate `.venv` and run `python app.py`.
Stop the server with Control-C. Restart it after editing Python files.

## Live discovery setup

The local `.env` file is ignored by Git. During this session, the existing key
from your finance project's local configuration was copied here after you chose
to reuse your OpenAI account. The old project was left unchanged.

On a different computer, copy `.env.example` to `.env` and set `OPENAI_API_KEY`.
The default model is `gpt-5-mini`. A key being present does not prove the account
has available API credit or access to that model. Live requests use the API
account's billing. Sample mode uses no API calls.

Keep real keys out of source files, screenshots, chat, and GitHub. The config
endpoint returns only whether a key is configured, never the key itself.

## Check the core rules

```sh
python -m unittest discover -s tests -v
```

These twenty-seven tests run on GitHub for every push, without real credentials or API
charges. They cover CMU education versus employment, safe unique profile URLs,
remote-search meaning, invented URLs, API errors and sample/live separation,
keyword focus, profile persistence, keeping the full background out of API calls,
contact persistence, duplicate saves, invalid edits, calendar boundaries,
practice/live separation, unavailable storage, searches without hidden school
requirements, and explanations for the different empty-result cases.
They also cover the explicit CMU education filter, keyword combinations,
independence from background ranking, and employment/uncertainty exclusions.
Multiple-area tests cover matching any selected area, duplicate profile removal,
input validation, and one provider request with keyword and CMU requirements.
Hosted-mode tests cover owner/visitor isolation, password login/logout, secure
cookies, CSRF checks, cross-worker usage caps, and startup without a session secret.

## Hosting configuration

The app still runs locally as before. `render.yaml` prepares the hosted service,
and `gunicorn.conf.py` is its production startup configuration. `services/hosting.py`
separates public practice sessions from the private owner workspace. The hosted
server needs a session secret, the owner password hash, and the existing OpenAI
key in Render's private environment settings. The chosen free service has no
persistent disk; saved server changes can reset when it restarts.

Opening the hosted URL without signing in shows a fictional practice profile.
The **Open my workspace** link opens password sign-in for private data and live
search. A hosted deployment does not automatically upload files from `instance/`.
The free deployment is live. Public requests, owner sign-in, one real hosted
search, and sign-out have been verified. Render currently uses its default TCP
health checks; the app's `/healthz` endpoint was also verified over HTTPS.
Usage counters are stored with the server's other files and can reset too when
the free instance restarts. No new paid resources were approved.

## Try your personalized searches

1. Review the profile at the top of the app. It is editable and saved locally.
2. Check one or more career areas, then choose a location.
3. Click a suggested keyword, or enter one company, skill, or shared experience.
4. Run live discovery and review the keyword and background-overlap explanations.

Several selected career areas broaden the same search: a person may match any
one of them. Cards show the matching areas. The search still uses one provider
request, with up to five suggestions overall; it does not run one search per area.
At least one area must be selected. The earlier single-area API requests remain
supported, but the new interface sends a `careers` list.

Without a keyword, the app searches the chosen career and city across schools.
Your background affects ranking only. The search scope appears above the result
cards. Business analytics includes related business analyst, data analyst, and
business intelligence titles. If the result is empty, the message distinguishes
no suggestions, unconfirmed source links, and nonmatching summaries.

For a school-focused search, check **CMU education only** below the background
ranking option. It is off by default. You can combine it with a keyword such as
student athlete. It requires a CMU/Tepper education mention in the summary;
employment at the university alone does not qualify. Verify the education in
the source profile. Uncheck it and run another search to include all schools.

Only your search query goes to OpenAI; the saved resume profile stays local.
Suggested keywords can be edited in the background form. This version has no
automatic PDF upload or synchronization. The public repository uses a fictional
example profile; your real background remains on this computer.

After Python code changes, stop the existing terminal server with Control-C,
run `python app.py` again in the activated environment, and refresh the browser.

## Turn a result into a next step

1. Run a search and choose **Save contact** on someone you want to learn from.
2. Open **Saved contacts**, then **Notes, status, and dates** on their card.
3. Record what interests you, choose the status, and add relevant dates.
4. Save the changes. The card now shows a next action and its timing.
5. Use **Only due or overdue** or the status filter to focus your list.

After initial outreach, choose Contacted and record Last contacted. The app
suggests allowing two weeks before one follow-up, based on CMU's guide. You can
set your own next-step date. After following up, change the status to Followed up;
no new automatic follow-up date is generated. Paused contacts leave the due list.
After arranging a conversation, choose Chat scheduled and enter the agreed date.

These reminders appear in the app only. Sending a message and confirming meeting
details remain your actions. Your notes and contact database stay local and do
not go to OpenAI or GitHub. Due dates use America/New_York calendar dates.

To practice, save a fictional sample result and use **Practice contacts**. This
list stays separate from real contacts. Saving the same profile again preserves
your existing notes and progress. Save any unfinished edits before refreshing
the contact list or changing its filters.

## A useful next learning step

Read `rank_profiles` in `services/matching.py`. Explain why a city mention does
not prove someone's current location. Then decide whether our initial ordering
helps you select a person. Review your proposed changes before editing the rules.

You can also read `next_step` in `services/contacts.py`: trace how the status,
last-contact date, and chosen date change the next action. These are substantial
rules you could meaningfully revise yourself and explain during the oral exam.

## What is still ahead

Discovery, personalization, and local contact tracking are implemented.
Focus the remaining work in this order:

1. Make your own substantial code contribution. Review a matching or next-step
   rule, choose how you want to change it, implement your change, and be ready
   to explain it. Record your actual work in the prompt log and Git history.
2. Deploy a working web demo and test it at its public URL. Protect private
   profiles/contact records and paid live search before hosting. Confirm saved
   data survives the hosting setup and that errors are handled clearly.
3. Add the deployed project to the Projects section of your portfolio.
4. Write your required main README sections and personal reflection yourself,
   review the factual prompt log, and record a short demo of the deployed app
   that explains its architecture and your own code contribution.
5. Check CI on the final commit and submit the repository and viewable video
   links through the course form. Prepare to explain the project in person.

Editable outreach drafts remain an optional later feature if time permits.

This guide is AI-generated technical documentation.
