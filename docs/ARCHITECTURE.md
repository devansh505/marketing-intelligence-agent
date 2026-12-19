# Marketing Intelligence Agent

## Request and data flow

React sends an authenticated chat message to FastAPI. Server-sent events carry progress, the answer and completion. FastAPI validates the request and derives the client from a bearer token. LangGraph coordinates the investigation and checkpoints messages in SQLite under the client and session ID. SQLite keeps the local demo durable without a database service. A newer instruction signals cancellation, waits for the current step and continues with the saved context.

Python plans common questions using the requested metrics, dates and dimensions. The latest complete Monday-to-Sunday week comes from fixture metadata. Follow-ups can reuse prior tool arguments. For other questions the model selects LangChain tools through typed schemas. LangGraph adds checks between tool rounds, including extra page queries after URL edits.

## Calculations and evidence

- The loader checks client identity, account metadata and allowed paths under `FIXTURES_DIR`. All tools capture the authenticated client. No model-generated code runs.
- Ads tools sum cost, impressions, clicks and conversions. CPA is total spend divided by conversions. Device spending share divides the selected device cost by cost across all matching devices.
- GA4 tools separate source/medium pairs and individual pages. Search comparisons use Google CPC, which may include other paid campaigns. Differences between Ads conversions and GA4 key events need analyst review.
- For spend S and conversions C, a group's CPA effect is `(Sg1 - Sg0) / C0 - S1 * (Cg1 - Cg0) / (C0 * C1)`. The remainder equals the overall CPA change less summed effects. Campaign and device views overlap. Keyword totals are checked against Search coverage.

## Trust boundaries

**Enforced in code.** The completeness checker matches required calls and filters. The verifier replays results and independently recomputes supported figures from rows. The guard withholds failures. Python renders figures, query parameters, formulas and record IDs. Drafts reuse checked investigations and are stored in SQLite and Markdown. Public search sends predefined queries and lists allowed sources separately.

**Guided by prompts.** The fallback model interprets ambiguous requests, chooses relevant tools and resolves context. A valid calculation can still reflect an ambiguous interpretation. The agent has no campaign write tools.

## Human review and next steps

Confirmed events and mathematical drivers do not establish business causation. Analysts should review competing explanations, tracking changes and client drafts before acting. Cancellation and rate limits are process-local. Next steps include shared coordination for multiple workers and controlled comparisons for stronger causal evidence.
