# First Connection

Session 1 discovery prototype for the CMU final project. This is a development
milestone, not the completed course submission.

## Student-written project description

To be written by Takashi: describe the problem, how to use the project, and the
features you are most proud of. The personal AI-use summary and citations also
remain to be written. These placeholders do not satisfy the final README requirement.

## AI-generated technical documentation

### Current behavior

- A Flask web interface with separate HTML, CSS, JavaScript, search, and matching layers.
- Career filters for finance, consulting, analytics, sales, and startups.
- Pittsburgh, Dallas, or location-independent exploration for remote interests.
- OpenAI Responses API web search of public professional profile results.
- Returned profile URLs checked against the search tool's source URLs.
- Visible match reasons and AI-assisted summaries labeled as unverified.
- An explicitly fictional sample mode that works without credentials or API calls.
- Five meaningful automated tests and a GitHub Actions workflow.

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

### Tests

```sh
python -m unittest discover -s tests -v
```

### Limits of this version

Search summaries are generated text, not verified quotations. Matching a URL to
search sources does not independently validate every statement about the person.
A CMU mention may mean employment rather than education, and a city mention may
refer to a past role. A professional's location does not establish remote
internship availability. Relevance is not a prediction that someone will reply.

The current app is a local development prototype. It has no saved-contact
database, authentication, outreach sending, or public deployment. Before a public
live-search deployment, add appropriate access and usage controls to the paid
API endpoint. No LinkedIn login or automated profile fetching is implemented.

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

The personal reflection has not been generated or drafted.
