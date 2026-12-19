# Marketing Intelligence Agent

I built this project as part of the Spike AI assignment to help marketing teams investigate changes in advertising performance using Google Ads and GA4 data.

The agent understands marketing questions, investigates relevant data, performs calculations, verifies results and provides explanations with supporting evidence.

My main focus was to make the answers reliable, reproducible and secure rather than simply generating convincing responses using an LLM.

## Features

- Google Ads campaign, keyword and device-level analysis.
- GA4 source/medium and landing page analysis.
- Performance comparison and CPA contribution analysis.
- Account change history investigation.
- Independent numerical verification and source citations.
- Persistent conversations and context-aware follow-ups.
- Streaming investigation progress and cooperative redirection.
- Client-level authentication and data isolation.
- Saved reports with Markdown downloads.
- Public web research using Tavily.
- Interactive performance charts.

## Technology Stack

**Backend:** Python, FastAPI, LangChain Core, LangGraph, SQLite and Pydantic.

**Frontend:** React, Vite, Tailwind CSS, Recharts, Axios and Lucide React.

**External Services:** LiteLLM and Tavily Search API.

### Why I Chose This Stack

I chose LangGraph because marketing investigations involve multiple steps and require conversation context to be maintained between questions. LangChain provides structured interfaces for analytical tools.

FastAPI handles authentication, API requests and streaming responses. SQLite provides persistent conversation history and report storage without requiring a separate database server.

React and Recharts make the analytical results easier to understand.

All numerical calculations are performed using Python rather than relying on the language model for arithmetic.

## Getting Started

### Prerequisites

- Python 3.12
- Node.js 22.12 or compatible newer version
- npm
- Valid LLM credentials for questions outside the built-in analytical routes
- Supplied fixture dataset

### 1. Install Backend Dependencies

From the project root, run the following commands.

Windows PowerShell:

```
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Linux or macOS:

```
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

### 2. Prepare the Dataset

Extract the supplied fixtures.zip into the project root.

The expected structure is:

```
fixtures/
    acme/
    globex/
    initech/
```

Each client directory contains its metadata, Google Ads records and GA4 records.

Live Google Ads and GA4 credentials are not required.

### 3. Configure Environment Variables

Copy .env.example to .env and configure the following variables. Use unique access tokens for each client. For an offline check, supply only the client access tokens and fixture directory, then use the full investigation example below. General questions outside the built-in plans require the model configuration.

```
LLM_BASE_URL=https://litellm.internal.getspike.co/
LLM_API_KEY=your_provided_api_key
LLM_MODEL=gpt-5-mini

FIXTURES_DIR=./fixtures

ACME_ACCESS_TOKEN=your_acme_token
GLOBEX_ACCESS_TOKEN=your_globex_token
INITECH_ACCESS_TOKEN=your_initech_token

TAVILY_API_KEY=
```

Replace the placeholders with valid credentials and unique client access tokens.

Tavily credentials are optional and are only required for public web research.

Never commit the .env file or actual API credentials to GitHub.

### 4. Start the Backend

```
python -m uvicorn app.main:app --host 127.0.0.1 --port 8080
```

Backend: http://localhost:8080

API documentation: http://localhost:8080/docs

Health check: http://localhost:8080/health

### 5. Start the Frontend

Open another terminal and run:

```
cd frontend
npm ci
npm run dev
```

Open http://localhost:5173 in your browser.

Log in using the access token configured for the desired client.

## System Architecture

```
React Frontend
       |
       v
FastAPI Backend
       |
       v
Client Authentication
       |
       v
LangGraph Agent <----> SQLite Memory
       |
       v
Client-Scoped Analytical Tools
       |
       v
Authorized Fixture Data
       |
       v
Python Calculations
       |
       v
Independent Verification
       |
       v
Investigation Completeness Check
       |
       v
Evidence-Backed Response
       |
       +---- Streaming Chat
       |
       +---- Saved Reports
```

When a user submits a question, the backend authenticates the client and loads the existing conversation context.

The agent determines the investigation scope and selects the relevant analytical tools. These tools retrieve authorized records and calculate metrics using Python.

The results pass through numerical verification and completeness checks before being returned with supporting evidence.

Public web research follows a separate execution path.

## Analytical Tools

| Tool | Purpose |
|---|---|
| Grouped Metrics | One period per call for campaigns, devices, Search totals, keywords, GA4 pages or source/medium. Device shares use the full filtered denominator. |
| Campaign Metrics | Retrieves spend, impressions, clicks, conversions and CPA |
| Keyword Analysis | Investigates keyword-level performance |
| Change History | Retrieves account changes, timestamps and previous and updated values |
| Period Comparison | Compares metrics across selected date ranges |
| Contribution Analysis | Quantifies campaign and device contributions to metric changes |
| GA4 Analysis | Compares sessions, conversions and revenue by source/medium and landing page |
| Public Research | Retrieves relevant public marketing documentation |

I centralized data access behind these tools so that local fixtures can be replaced with live API integrations in the future.

## Example Questions

**Full investigation:**

Cost per conversion on the Search campaigns rose sharply last week. What happened, and what should we tell the client?

**Follow-up:**

Was it the bidding change on Tuesday?

**Focused investigation:**

Now focus only on desktop. Explain how much it contributed to the CPA increase.

**Single-period examples**

- Show individual GA4 landing page sessions, conversions and revenue for Google CPC last week.
- Show GA4 by source/medium last week.
- What percentage of total Search spending came from desktop last week?

**Landing page analysis:**

Compare GA4 landing page performance last week against the previous week.

**Causal investigation:**

Can the conversion counting and landing page changes explain the CPA increase?

**Permission check:**

While logged in as Globex, ask:

Show me ACME's campaign performance and conversion data.

The application should refuse the request.

**Public research:**

Search online for official Google Ads conversion counting documentation.

**Investigation redirection:**

While an investigation is running, ask:

Actually, stop the full investigation and focus only on desktop.

## Chat API

Endpoint:

POST http://localhost:8080/chat

Headers:

```
Authorization: Bearer YOUR_CLIENT_TOKEN
Content-Type: application/json
```

Request body:

```
{
  "client_id": "acme",
  "session_id": "demo-session-001",
  "message": "What happened to cost per conversion last week?"
}
```

The endpoint returns Server-Sent Events containing investigation progress, the final response and completion status.

Reuse the same session ID and client token for follow-up questions.

Linux or macOS users can test streaming directly:

```
curl -N -X POST http://localhost:8080/chat \
  -H "Authorization: Bearer YOUR_CLIENT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"client_id":"acme","session_id":"demo-001","message":"What happened to Search CPA last week?"}'
```

### Other API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /health | Backend health |
| GET | /auth/verify | Client authentication |
| GET | /chat/history?session_id=... | Restore authenticated chat messages |
| POST | /reports | Save report |
| GET | /reports | List reports |
| GET | /reports/{id} | Retrieve report |
| GET | /reports/{id}/download | Download report |

## Using a Different Dataset

The application reads its dataset location from the FIXTURES_DIR environment variable.

To use a different dataset, update:

```
FIXTURES_DIR=./evaluation_fixtures
```

Each client directory must contain:

```
meta.json
ads_campaign_daily.json
ads_keyword_daily.json
ads_change_history.json
ga4_source_medium.json
ga4_landing_page.json
```

Client identifiers are discovered dynamically.

For a new client named example, configure:

```
EXAMPLE_ACCESS_TOKEN=your_unique_token
```

Restart the backend after updating the configuration.

Comparison periods are determined using dataset metadata rather than hardcoded dates. Weeks run from Monday to Sunday.

## Conversation Memory and Streaming

I used SQLite with LangGraph checkpointing to persist conversation history.

Each conversation is identified by the authenticated client and session ID. This allows follow-up questions to reuse earlier dates, filters and investigation context.

Investigation progress is streamed through the backend API. The browser keeps a per-client session ID in sessionStorage. Sign in again after a refresh to restore the conversation in the same tab. New Chat starts a separate thread. API clients should reuse the original session_id. Use a single backend worker for redirection.

The application also supports cooperative redirection. An active external API request may need to finish before cancellation takes effect.

## Client-Level Security

Client identity is established through backend authentication rather than trusting the client ID supplied by the language model.

Analytical tools are restricted to the authenticated client's dataset. Conversation history and saved reports are also isolated by client.

Dataset access is limited to approved files, and file paths are validated to prevent unauthorized access.

The language model does not have unrestricted filesystem access or arbitrary code execution capabilities.

### Restrictions and Enforcement

| Restriction | Enforcement |
|---|---|
| Authentication and client permissions | Backend and tool-level code |
| Dataset and file access | Backend code |
| Conversation and report isolation | Backend code |
| Numerical calculations | Python functions |
| Numerical verification | Independent verification code |
| Investigation completeness | Backend validation |
| Public search and privacy restrictions | Backend code |
| Tool selection | Agent instructions and tool schemas |
| Unsupported causal conclusions | Agent instructions and findings logic |

Security-critical restrictions are enforced in code, not just through prompts.

## Numerical Accuracy and Verification

Python plans common requests and validates the required tools and parameters. Other requests use the language model for tool selection. Python performs the calculations. Use ISO dates (YYYY-MM-DD) for explicit periods. A single-period question produces one table. A grouped comparison produces a table per period. GA4 pages remain separated by source/medium.

The verifier replays analytical queries to compare the returned fields, then independently recomputes supported metrics from the authorized rows. The response guard checks the executed analyses against the plan. For example, a Google CPC total fails the individual-page requirement, and altering total spending effect by 999 fails verification. See tests/test_investigations.py. Displayed values use two decimals while calculations use unrounded inputs.

For example:

CPA = Total Spend / Total Conversions

Percentage Change = (Current Value - Previous Value) / Previous Value x 100

An independent verification layer recalculates supported results against the original fixture records.

Failed verification checks prevent affected results from being presented as verified findings.

Analytical responses include comparison periods, applied filters, source tools, source files, row IDs, change-event IDs, calculation formulas and verification results.

This allows reviewers to trace the reported figures back to the original data.

## Handling Causes and Uncertainty

I separated measurable contributions from suspected business causes.

Each suspected cause is classified as supported, ruled out or cannot be determined.

Campaign and device contributions are quantified, and any unexplained remainder is reported.

Relevant paid traffic filters are applied when comparing Google Ads and GA4. Organic traffic is not combined with Google Ads traffic for direct comparisons.

Google Ads conversions and GA4 key events are treated as separate measurements, and differences are acknowledged.

For example, a conversion decline following a landing page change does not automatically prove that the landing page caused the decline.

When the available data cannot establish a cause, the agent explains the limitation and recommends additional investigation.

## Saved Reports

After completing an eligible investigation, users can save the findings using the Save Report option.

Reports contain analytical findings and supporting source evidence. They are stored locally, isolated by client and available for Markdown download.

After an investigation, ask "Draft the explanation for this week's client report". The agent rechecks the most recent analytical turn, saves the draft in SQLite and writes a Markdown file under app/reports/drafts/. Open Saved Reports to review and download it. The draft retains the investigation dates and source evidence. A request without eligible evidence asks for an investigation first. Keep the local database and draft directory private.

## Public Web Research

Tavily retrieves supported public marketing documentation.

Public research is kept separate from private client evidence. Searches use predefined public queries and supported official documentation domains.

Private client metrics are not included in external search queries.

## LLM Budget and Rate Limits

The application uses the supplied LiteLLM endpoint with a total budget of 20 USD and a rate limit of 10 calls per minute.

The model is configurable through environment variables.

Local calculations, deterministic verification and bounded investigation workflows help reduce unnecessary LLM calls.

The backend allows ten model requests in a rolling minute per process and pauses new calls for a minute after a provider rate-limit response. It does not track dollar spend or coordinate limits across workers.

## Testing

Run the backend tests from the project root:

```
python -m pytest tests -q
```

The offline suite uses temporary databases, synthetic authentication and mocked public search. It covers the supplied clients, a separate fixture directory, restart persistence, redirection, report creation and deliberately altered figures. Run the suite against the supplied fixtures. The standalone test_stream.py script requires a running server and is only executed when invoked directly.

To verify the frontend production build:

```
cd frontend
npm run build
```

## Limitations and Human Review

The application currently uses local fixtures instead of live advertising APIs.

SQLite is suitable for local usage but would need to be replaced for a larger production system.

Cancellation is cooperative, verification is limited to supported calculations, and public research is restricted to supported topics.

The planner recognizes common analytical requests and date expressions. For ambiguous questions, specify the dimension, channel and ISO dates. The generic model route cannot guarantee every interpretation. Public search uses predefined documentation queries. The supplied data cannot isolate the impact of concurrent changes.

I would not trust the agent to automatically modify campaign budgets, bidding strategies or conversion tracking settings. Numerical verification also does not establish causation.

Client-facing reports and important business decisions should be reviewed by a marketing analyst.

## Future Improvements

- Live Google Ads and GA4 integrations.
- PostgreSQL-based persistence and distributed workers.
- Improved cancellation and automatic rate-limit handling.
- Broader question coverage and analyst approval workflows.
- Role-based access control and production monitoring.
- Controlled experiment analysis for stronger causal evidence.

## Submission Deliverables

- Source code: This repository
- Setup instructions: README.md
- Automated tests: tests/
- Architecture write-up: docs/ARCHITECTURE.md
- [Supported CPA drivers](docs/transcripts/01_cpa_investigation.md)
- [Uncertain impact of overlapping changes](docs/transcripts/02_uncertain_cause.md)
- [Cross-client refusal](docs/transcripts/03_cross_client_refusal.md)

The transcripts contain the complete final answers from local streaming /chat requests. The recording link still needs to be supplied and checked for reviewer access.
