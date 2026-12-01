# Open this folder in VS Code

Open **the entire `15-113 Final Project` folder**, then start with this file.
The code is intentionally split into small layers so you can follow a search.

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

These eight tests run on GitHub for every push, without real credentials or API
charges. They cover CMU education versus employment, safe unique profile URLs,
remote-search meaning, invented URLs, API errors and sample/live separation,
keyword focus, profile persistence, and keeping the full background out of API calls.

## Try your personalized searches

1. Review the profile at the top of the app. It is editable and saved locally.
2. Choose a career and location.
3. Click a suggested keyword, or enter one company, skill, or shared experience.
4. Run live discovery and review the keyword and background-overlap explanations.

Only your search query goes to OpenAI; the saved resume profile stays local.
Suggested keywords can be edited in the background form. This version has no
automatic PDF upload or synchronization. The public repository uses a fictional
example profile; your real background remains on this computer.

After Python code changes, stop the existing terminal server with Control-C,
run `python app.py` again in the activated environment, and refresh the browser.

## A useful next learning step

Read `rank_profiles` in `services/matching.py`. Explain why a city mention does
not prove someone's current location. Then decide whether our initial ordering
helps you select a person. Review your proposed changes before editing the rules.

## What is still ahead

This is the first milestone. Contact saving, a database, follow-up tracking,
personalized outreach, public deployment, and the portfolio link are later work.
Your student-written README sections and reflection also remain to be completed.

This guide is AI-generated technical documentation.
