from typing import TypedDict, Optional, List
import os
import json
import time
import logging

from langchain_huggingface import ChatHuggingFace, HuggingFaceEndpoint
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from langchain_classic.output_parsers import OutputFixingParser
from pydantic import BaseModel, Field
from langgraph.graph import StateGraph, START, END
from dotenv import load_dotenv

from tools import market_trend_search, competitor_search, ad_research, scrape_landing_page

load_dotenv()

HF_TOKEN = os.getenv("HUGGINGFACEHUB_API_TOKEN")
MODEL_ID = os.getenv("HF_MODEL", "deepseek-ai/DeepSeek-V3.2")

log = logging.getLogger("cofounder.agent")


def get_model(model_id: str = MODEL_ID, temperature: float = 0.7, max_tokens: int = 5000, timeout: int = 600):
    log.info(f"  [MODEL] Instantiating HuggingFaceEndpoint | model={model_id} | provider=novita | temp={temperature} | max_tokens={max_tokens} | timeout={timeout}s")
    llm = HuggingFaceEndpoint(
        repo_id=model_id,
        task="text-generation",
        provider="novita",
        max_new_tokens=max_tokens,
        temperature=temperature,
        timeout=timeout,
        huggingfacehub_api_token=HF_TOKEN,
    )
    return ChatHuggingFace(llm=llm)


class Opportunity(BaseModel):
    title: str = Field(description="Name of the opportunity")
    description: str = Field(description="Brief description of the opportunity")
    demand_score: float = Field(description="Demand signal score 0-1")
    competition_score: float = Field(description="Competition level 0-1, higher = more competition")
    overall_score: float = Field(description="Combined score 0-1")
    reasoning: str = Field(description="Why this opportunity was scored this way")


class OpportunityList(BaseModel):
    opportunities: List[Opportunity]


class ValidationDecision(BaseModel):
    feasible: bool = Field(description="Whether the opportunity is feasible")
    market_size: str = Field(description="Estimated market size")
    monetization_potential: str = Field(description="Monetization analysis")
    production_cost: str = Field(description="Content/production cost estimate")
    reasoning: str = Field(description="Why feasible or not")


class Competitor(BaseModel):
    name: str
    positioning: str
    pricing: str
    content_strategy: str
    strengths: str
    weaknesses: str


class CompetitorList(BaseModel):
    competitors: List[Competitor]


class LandingPage(BaseModel):
    hero_headline: str
    hero_subheadline: str
    value_props: List[str]
    cta_text: str
    pricing_section: Optional[str] = None
    testimonial_section: Optional[str] = None
    full_html: str = Field(description="Complete deployable HTML/React landing page code")


class AdVariant(BaseModel):
    platform: str
    headline: str
    primary_text: str
    cta: str
    variant_label: str = "A"


class AdCopyResult(BaseModel):
    variants: List[AdVariant]


class CalendarEntry(BaseModel):
    day: int
    platform: str
    format: str
    topic: str
    hook: str
    posting_time: str


class ContentCalendar(BaseModel):
    entries: List[CalendarEntry]


class State(TypedDict):
    niche: str
    target_audience: str

    market_data: str
    competitor_data: str
    ad_data: str

    opportunities: List[dict]
    selected_opportunity: Optional[dict]
    validation: Optional[dict]

    competitors: List[dict]

    landing_page: Optional[str]
    ad_copy: Optional[dict]
    content_calendar: Optional[dict]
    traction: Optional[dict]

    current_node: str
    error: Optional[str]
    retry_count: int


def _format_tool_results(results: list[dict]) -> str:
    lines = []
    for i, r in enumerate(results, 1):
        if "error" in r:
            lines.append(f"[Search {i}] Error: {r['error']}")
        else:
            lines.append(f"[Search {i}] {r.get('title', 'N/A')}\nURL: {r.get('url', '')}\n{r.get('snippet', '')}")
    return "\n\n".join(lines)


def market_researcher(state: State) -> dict:
    niche = state["niche"]
    log.info(f"▶ [MARKET_RESEARCHER] Searching market trends for: \"{niche}\"")
    t0 = time.time()
    results = market_trend_search.invoke({"niche": niche})
    elapsed = time.time() - t0
    valid = [r for r in results if "error" not in r]
    log.info(f"  [MARKET_RESEARCHER] DuckDuckGo returned {len(valid)} results in {elapsed:.1f}s")
    formatted = _format_tool_results(results)
    log.info(f"  [MARKET_RESEARCHER] Formatted research data ({len(formatted)} chars)")
    log.info(f"✔ [MARKET_RESEARCHER] Done ({time.time() - t0:.1f}s)")
    return {"market_data": formatted, "current_node": "market_researcher"}


def competitor_researcher(state: State) -> dict:
    niche = state["niche"]
    log.info(f"▶ [COMPETITOR_RESEARCHER] Searching competitors for: \"{niche}\"")
    t0 = time.time()
    results = competitor_search.invoke({"niche": niche})
    valid = [r for r in results if "error" not in r and r.get("url")]
    log.info(f"  [COMPETITOR_RESEARCHER] Found {len(valid)} competitor URLs")

    top_urls = [r.get("url", "") for r in valid][:3]
    scraped = []
    for i, url in enumerate(top_urls, 1):
        log.info(f"  [COMPETITOR_RESEARCHER] Scraping [{i}/{len(top_urls)}]: {url}")
        try:
            text = scrape_landing_page.invoke({"url": url})
            if text and not text.startswith("Failed"):
                scraped.append(f"--- {url} ---\n{text[:2000]}")
                log.info(f"  [COMPETITOR_RESEARCHER] Scraped {len(text)} chars from {url}")
            else:
                log.warning(f"  [COMPETITOR_RESEARCHER] Scrape returned empty/error for {url}")
        except Exception as e:
            log.warning(f"  [COMPETITOR_RESEARCHER] Scrape failed for {url}: {e}")

    formatted = _format_tool_results(results)
    if scraped:
        formatted += "\n\n--- SCRAPED COMPETITOR PAGES ---\n" + "\n\n".join(scraped)
    elapsed = time.time() - t0
    log.info(f"✔ [COMPETITOR_RESEARCHER] Done — {len(scraped)} pages scraped ({elapsed:.1f}s)")
    return {"competitor_data": formatted, "current_node": "competitor_researcher"}


def ad_researcher(state: State) -> dict:
    niche = state["niche"]
    log.info(f"▶ [AD_RESEARCHER] Searching ad/marketing strategies for: \"{niche}\"")
    t0 = time.time()
    results = ad_research.invoke({"niche": niche})
    valid = [r for r in results if "error" not in r]
    log.info(f"  [AD_RESEARCHER] DuckDuckGo returned {len(valid)} results in {time.time() - t0:.1f}s")
    formatted = _format_tool_results(results)
    log.info(f"✔ [AD_RESEARCHER] Done ({time.time() - t0:.1f}s)")
    return {"ad_data": formatted, "current_node": "ad_researcher"}


def opportunity_finder(state: State) -> dict:
    model_id = MODEL_ID
    log.info(f"▶ [OPPORTUNITY_FINDER] Building chain | model={model_id} | temp=0.7")
    t0 = time.time()
    model = get_model(temperature=0.7)
    parser = OutputFixingParser.from_llm(
        parser=PydanticOutputParser(pydantic_object=OpportunityList),
        llm=model,
    )
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a market research expert. Use the provided web research data to find opportunities. Do NOT make up market data — rely on the research context below. {format_instructions}"),
        ("user", """Niche: {niche}
Target Audience: {target_audience}

=== MARKET RESEARCH DATA ===
{market_data}

Using ONLY the research data above, find 3-5 undersured sub-niches or opportunities within this vertical. Score each by demand signal vs competition. Be specific and cite the research when relevant."""),
    ]).partial(format_instructions=parser.get_format_instructions())

    chain = prompt | model | parser
    log.info(f"  [OPPORTUNITY_FINDER] ⏳ Calling LLM inference via HuggingFaceEndpoint (novita)...")
    result = chain.invoke({
        "niche": state["niche"],
        "target_audience": state.get("target_audience", "general"),
        "market_data": state.get("market_data", "No research data available."),
    })
    elapsed = time.time() - t0
    opportunities = [opp.model_dump() for opp in result.opportunities]
    best = max(opportunities, key=lambda x: x["overall_score"])
    log.info(f"  [OPPORTUNITY_FINDER] LLM returned {len(opportunities)} opportunities in {elapsed:.1f}s")
    for i, opp in enumerate(opportunities, 1):
        log.info(f"    Opportunity {i}: \"{opp['title']}\" — score={opp['overall_score']:.2f}")
    log.info(f"  [OPPORTUNITY_FINDER] Selected: \"{best['title']}\" (score={best['overall_score']:.2f})")
    log.info(f"✔ [OPPORTUNITY_FINDER] Done ({elapsed:.1f}s)")
    return {
        "opportunities": opportunities,
        "selected_opportunity": best,
        "current_node": "opportunity_finder",
    }


def validator(state: State) -> dict:
    opp = state["selected_opportunity"]
    log.info(f"▶ [VALIDATOR] Validating opportunity: \"{opp.get('title', 'unknown')}\" | model={MODEL_ID} | temp=0.3")
    t0 = time.time()
    model = get_model(temperature=0.3)
    parser = OutputFixingParser.from_llm(
        parser=PydanticOutputParser(pydantic_object=ValidationDecision),
        llm=model,
    )
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a business feasibility analyst. Use the market research data to validate. {format_instructions}"),
        ("user", """Opportunity: {opportunity}
Niche: {niche}

=== MARKET RESEARCH DATA ===
{market_data}

Evaluate feasibility based on this research: market size, monetization potential, content/production cost. Be realistic."""),
    ]).partial(format_instructions=parser.get_format_instructions())

    chain = prompt | model | parser
    log.info(f"  [VALIDATOR] ⏳ Calling LLM inference via HuggingFaceEndpoint (novita)...")
    result = chain.invoke({
        "opportunity": state["selected_opportunity"],
        "niche": state["niche"],
        "market_data": state.get("market_data", "No research data available."),
    })
    elapsed = time.time() - t0
    feasible = result.feasible
    log.info(f"  [VALIDATOR] Result: feasible={feasible} | market_size={result.market_size}")
    log.info(f"  [VALIDATOR] Reasoning: {result.reasoning[:150]}...")
    log.info(f"✔ [VALIDATOR] Done ({elapsed:.1f}s)")
    return {"validation": result.model_dump(), "current_node": "validator"}


def route_after_validation(state: State) -> str:
    v = state["validation"]
    retry = state.get("retry_count", 0)
    if v["feasible"] and retry < 3:
        log.info(f"  [ROUTE] Validation passed → proceeding to competitor research")
        return "proceed"
    elif retry >= 3:
        log.warning(f"  [ROUTE] Max retries ({retry}) reached → proceeding anyway")
        return "proceed_anyway"
    else:
        log.warning(f"  [ROUTE] Validation rejected → retrying (attempt {retry + 1}/3)")
        return "retry"


def competitor_finder(state: State) -> dict:
    opp = state["selected_opportunity"]
    log.info(f"▶ [COMPETITOR_FINDER] Analyzing competitors for: \"{opp.get('title', 'unknown')}\" | model={MODEL_ID} | temp=0.5")
    t0 = time.time()
    model = get_model(temperature=0.5)
    parser = OutputFixingParser.from_llm(
        parser=PydanticOutputParser(pydantic_object=CompetitorList),
        llm=model,
    )
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a competitive intelligence analyst. Use the competitor research data and scraped pages to analyze real competitors. Do NOT invent competitors — use only what the research found. {format_instructions}"),
        ("user", """Niche: {niche}
Opportunity: {opportunity}
Target Audience: {target_audience}

=== COMPETITOR RESEARCH DATA ===
{competitor_data}

Using ONLY the research data and scraped pages above, identify 3-5 top competitors. For each, describe their positioning, pricing, content strategy, strengths, and weaknesses based on what you found."""),
    ]).partial(format_instructions=parser.get_format_instructions())

    chain = prompt | model | parser
    log.info(f"  [COMPETITOR_FINDER] ⏳ Calling LLM inference via HuggingFaceEndpoint (novita)...")
    result = chain.invoke({
        "niche": state["niche"],
        "opportunity": state["selected_opportunity"],
        "target_audience": state.get("target_audience", "general"),
        "competitor_data": state.get("competitor_data", "No competitor data available."),
    })
    elapsed = time.time() - t0
    competitors = [c.model_dump() for c in result.competitors]
    log.info(f"  [COMPETITOR_FINDER] LLM returned {len(competitors)} competitors in {elapsed:.1f}s")
    for i, c in enumerate(competitors, 1):
        log.info(f"    Competitor {i}: \"{c['name']}\"")
    log.info(f"✔ [COMPETITOR_FINDER] Done ({elapsed:.1f}s)")
    return {"competitors": competitors, "current_node": "competitor_finder"}


def landing_page_generator(state: State) -> dict:
    opp = state["selected_opportunity"]
    log.info(f"▶ [LANDING_PAGE] Generating landing page for: \"{opp.get('title', 'unknown')}\" | model={MODEL_ID} | temp=0.7 | max_tokens=8000 | timeout=600s")
    t0 = time.time()
    model = get_model(temperature=0.7, max_tokens=8000, timeout=600)
    parser = OutputFixingParser.from_llm(
        parser=PydanticOutputParser(pydantic_object=LandingPage),
        llm=model,
    )
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a landing page copywriter and developer. Create a complete, deployable landing page. Use competitor pages as reference for what works in this niche. {format_instructions}"),
        ("user", """Create a landing page for this business:
Niche: {niche}
Opportunity: {opportunity}
Target Audience: {target_audience}

=== COMPETITOR PAGES (for reference) ===
{competitor_data}

Requirements:
- Hero section with compelling headline and subheadline
- 3-4 value propositions
- Clear CTA
- Optional pricing/signup section
- The full_html field must contain a COMPLETE, deployable HTML file with inline CSS (use Tailwind CDN). Include all sections.
- Study the competitor pages above for layout inspiration, but differentiate this brand."""),
    ]).partial(format_instructions=parser.get_format_instructions())

    chain = prompt | model | parser
    log.info(f"  [LANDING_PAGE] ⏳ Calling LLM inference — this generates full HTML, may take a while...")
    result = chain.invoke({
        "niche": state["niche"],
        "opportunity": state["selected_opportunity"],
        "target_audience": state.get("target_audience", "general"),
        "competitor_data": state.get("competitor_data", "No competitor data available."),
    })
    elapsed = time.time() - t0
    log.info(f"  [LANDING_PAGE] Generated HTML: {len(result.full_html)} chars | headline: \"{result.hero_headline}\"")
    log.info(f"✔ [LANDING_PAGE] Done ({elapsed:.1f}s)")
    return {"landing_page": result.full_html, "current_node": "landing_page_generator"}


def ad_copy_generator(state: State) -> dict:
    opp = state["selected_opportunity"]
    log.info(f"▶ [AD_COPY] Generating ad variants for: \"{opp.get('title', 'unknown')}\" | model={MODEL_ID} | temp=0.8")
    t0 = time.time()
    model = get_model(temperature=0.8)
    parser = OutputFixingParser.from_llm(
        parser=PydanticOutputParser(pydantic_object=AdCopyResult),
        llm=model,
    )
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are an advertising copywriter. Use the ad research data to inform your copy. Do NOT copy ads — learn from patterns and create original variants. {format_instructions}"),
        ("user", """Create ad copy for this business:
Niche: {niche}
Opportunity: {opportunity}
Target Audience: {target_audience}

=== AD & MARKETING RESEARCH ===
{ad_data}

Using insights from the research above, create 2 variants (A/B) for each platform: Meta (Facebook/Instagram), Google Ads, TikTok.
Each variant needs: headline, primary text, and CTA. Make them punchy and conversion-focused."""),
    ]).partial(format_instructions=parser.get_format_instructions())

    chain = prompt | model | parser
    log.info(f"  [AD_COPY] ⏳ Calling LLM inference via HuggingFaceEndpoint (novita)...")
    result = chain.invoke({
        "niche": state["niche"],
        "opportunity": state["selected_opportunity"],
        "target_audience": state.get("target_audience", "general"),
        "ad_data": state.get("ad_data", "No ad research data available."),
    })
    elapsed = time.time() - t0
    variants = [v.model_dump() for v in result.variants]
    platforms = set(v["platform"] for v in variants)
    log.info(f"  [AD_COPY] Generated {len(variants)} ad variants across {platforms} in {elapsed:.1f}s")
    for v in variants:
        log.info(f"    [{v['platform']}] Variant {v['variant_label']}: \"{v['headline']}\"")
    log.info(f"✔ [AD_COPY] Done ({elapsed:.1f}s)")
    return {"ad_copy": {"variants": variants}, "current_node": "ad_copy_generator"}


def content_calendar_generator(state: State) -> dict:
    opp = state["selected_opportunity"]
    log.info(f"▶ [CONTENT_CALENDAR] Generating 30-day calendar for: \"{opp.get('title', 'unknown')}\" | model={MODEL_ID} | temp=0.7")
    t0 = time.time()
    model = get_model(temperature=0.7, max_tokens=6000, timeout=600)
    parser = OutputFixingParser.from_llm(
        parser=PydanticOutputParser(pydantic_object=ContentCalendar),
        llm=model,
    )
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a content strategist. Use the market and competitor research to create an informed content calendar. {format_instructions}"),
        ("user", """Create a 30-day content calendar for:
Niche: {niche}
Opportunity: {opportunity}
Target Audience: {target_audience}

=== MARKET RESEARCH ===
{market_data}

Using insights from the research, create 30 entries:
- Mix of platforms: Instagram, TikTok, LinkedIn, Twitter/X, YouTube
- Variety of formats: Reels, Stories, Carousels, Threads, Shorts, Posts
- Each entry needs: platform, format, topic, hook (first line), posting_time
- Follow a content pillar strategy with educational, entertaining, and promotional content"""),
    ]).partial(format_instructions=parser.get_format_instructions())

    chain = prompt | model | parser
    log.info(f"  [CONTENT_CALENDAR] ⏳ Calling LLM inference — generating 30 entries, may take a while...")
    result = chain.invoke({
        "niche": state["niche"],
        "opportunity": state["selected_opportunity"],
        "target_audience": state.get("target_audience", "general"),
        "market_data": state.get("market_data", "No research data available."),
    })
    elapsed = time.time() - t0
    entries = [e.model_dump() for e in result.entries]
    platform_dist = {}
    for e in entries:
        p = e["platform"]
        platform_dist[p] = platform_dist.get(p, 0) + 1
    log.info(f"  [CONTENT_CALENDAR] Generated {len(entries)} entries in {elapsed:.1f}s | Platforms: {platform_dist}")
    log.info(f"✔ [CONTENT_CALENDAR] Done ({elapsed:.1f}s)")
    return {"content_calendar": {"entries": entries}, "current_node": "content_calendar_generator"}


def traction_tracker(state: State) -> dict:
    log.info("▶ [TRACTION] Initializing simulated traction dashboard (no real data connected)")
    log.info("✔ [TRACTION] Done")
    return {
        "traction": {
            "impressions": 0,
            "clicks": 0,
            "conversions": 0,
            "revenue": 0.0,
            "simulated": True,
            "message": "Simulated data. Connect real integrations (Google Analytics, Meta Ads API, Stripe) for live metrics.",
        },
        "current_node": "traction_tracker",
    }


def route_validation_retry(state: State) -> dict:
    new_count = state.get("retry_count", 0) + 1
    log.info(f"  [RETRY] Validation failed — retrying (attempt {new_count}/3)")
    return {"retry_count": new_count, "current_node": "opportunity_finder"}


def build_graph(checkpointer=None):
    log.info("Building LangGraph StateGraph with 10 nodes...")
    g = StateGraph(State)

    g.add_node("market_researcher", market_researcher)
    g.add_node("opportunity_finder", opportunity_finder)
    g.add_node("validator", validator)
    g.add_node("competitor_researcher", competitor_researcher)
    g.add_node("competitor_finder", competitor_finder)
    g.add_node("landing_page_generator", landing_page_generator)
    g.add_node("ad_researcher", ad_researcher)
    g.add_node("ad_copy_generator", ad_copy_generator)
    g.add_node("content_calendar_generator", content_calendar_generator)
    g.add_node("traction_tracker", traction_tracker)
    g.add_node("validation_retry", route_validation_retry)

    g.add_edge(START, "market_researcher")
    g.add_edge("market_researcher", "opportunity_finder")
    g.add_edge("opportunity_finder", "validator")
    g.add_conditional_edges("validator", route_after_validation, {
        "proceed": "competitor_researcher",
        "proceed_anyway": "competitor_researcher",
        "retry": "validation_retry",
    })
    g.add_edge("validation_retry", "market_researcher")
    g.add_edge("competitor_researcher", "competitor_finder")
    g.add_edge("competitor_finder", "landing_page_generator")
    g.add_edge("landing_page_generator", "ad_researcher")
    g.add_edge("ad_researcher", "ad_copy_generator")
    g.add_edge("ad_copy_generator", "content_calendar_generator")
    g.add_edge("content_calendar_generator", "traction_tracker")
    g.add_edge("traction_tracker", END)

    log.info("Graph compiled successfully" + (" with PostgresSaver checkpointer" if checkpointer else ""))
    return g.compile(checkpointer=checkpointer)
