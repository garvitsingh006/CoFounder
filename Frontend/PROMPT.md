# Project: Cofounder — Autonomous Business Builder Agent

## Overview
Build a multi-agent system that takes a business idea/niche as input (any vertical — fitness, SaaS, e-commerce, local services, etc.) and produces actual deployable business assets — not just suggestions. The system should research opportunities, generate a landing page, write ad copy, build a content calendar, identify competitors, and surface traction metrics on a dashboard.

Use **LangGraph** to orchestrate the agent workflow as a stateful graph, **LangChain** for tools/retrieval/prompt management, and `langchain_huggingface` with `HuggingFaceEndpoint` for model inference — the same pattern used in the PrecisionRAG and Research Paper Writer projects in this directory. Reuse that inference setup pattern (HuggingFaceEndpoint client config, env var handling, model selection) rather than reinventing it.

## Tech Stack
**Backend:**
- FastAPI (REST API + async endpoints)
- LangGraph (agent orchestration / state graph)
- LangChain (tools, prompt templates, output parsers)
- langchain_huggingface + HuggingFaceEndpoint (LLM inference — match the config pattern from PrecisionRAG/Research Paper Writer)
- Pydantic v2 (schemas/state typing)
- SQLAlchemy + PostgreSQL (persist generated assets, runs, history)
- Celery + Redis (optional — background/async jobs for longer-running nodes like competitor scraping)
- Tavily Search API or DuckDuckGo search tool (market/opportunity research, competitor discovery)
- Playwright (scrape competitor landing pages/ad libraries when needed)

**Frontend:**
- React + Vite + TypeScript
- TailwindCSS + shadcn/ui (dashboard UI components)
- React Query (data fetching/caching against FastAPI)
- Recharts (traction/metrics visualizations)
- React Hook Form + Zod (input forms for niche/business parameters)

## Agent Graph Design (LangGraph)
Model this as a `StateGraph` with a shared `BusinessState` (niche, target audience, generated assets, research findings, run status) passed between nodes:

1. **Opportunity Finder Node** — searches market/trend data and underserved sub-niches within the chosen vertical, scores opportunities by demand signal vs. competition.
2. **Validator Node** — sanity-checks the opportunity against feasibility criteria (market size, monetization potential, content/production cost) before proceeding.
3. **Competitor Finder Node** — searches and scrapes top competitors for the chosen niche, extracts positioning, pricing, and content strategy.
4. **Landing Page Generator Node** — produces a deployable HTML/React landing page (hero, value prop, CTA, pricing/signup) informed by the opportunity + competitor findings.
5. **Ad Copy Generator Node** — produces platform-specific ad variants (Meta, Google, TikTok) with headlines, primary text, and CTAs, A/B variant options.
6. **Content Calendar Generator Node** — produces a 30-day content calendar (platform, format, topic, hook, posting cadence) aligned to the niche and audience.
7. **Traction Tracker Node** — (mocked by default) ingests metrics either via manual entry or optional real integrations (Google Analytics, Meta Ads API, Stripe) and surfaces them on the dashboard. Flag clearly in the UI when data is simulated vs. live.

Use conditional edges so the graph can loop back (e.g., if the Validator rejects an opportunity, route back to the Opportunity Finder with feedback) rather than a strictly linear pipeline.

## API Endpoints (FastAPI)
- `POST /runs` — kick off a new business-build run for a given idea/niche
- `GET /runs/{run_id}` — poll run status + current state
- `GET /runs/{run_id}/assets` — fetch generated landing page, ad copy, content calendar, competitor report
- `POST /runs/{run_id}/traction` — manually log traction metrics (or webhook endpoint for real integrations)
- `GET /runs/{run_id}/traction` — fetch traction dashboard data

## Frontend Pages
- **New Run** — form to input business idea/niche/target audience, kicks off the graph run
- **Run Dashboard** — live status of each agent node (running/done/failed), with generated assets shown as they complete
- **Landing Page Preview** — rendered preview + downloadable/export option
- **Ad Copy** — variant cards per platform, copy-to-clipboard
- **Content Calendar** — calendar/grid view, exportable to CSV
- **Competitors** — list/table of identified competitors with key findings
- **Traction Dashboard** — charts (Recharts) for whatever metrics are connected, with a clear "simulated data" badge if no real integration is connected

## Deliverables
1. LangGraph agent graph with the 7 nodes above, fully wired with conditional routing
2. FastAPI backend exposing the endpoints above, backed by Postgres for run persistence
3. React frontend implementing all six pages, calling the backend via React Query
4. `.env.example` with required keys (HuggingFace endpoint/token, search API key, DB url, Redis url)
5. README documenting setup, how to swap the HuggingFace model, and which traction integrations are real vs. mocked