import os
import time
import asyncio
import logging
from duckduckgo_search import DDGS
from langchain_core.tools import tool
from playwright.async_api import async_playwright

log = logging.getLogger("cofounder.tools")


@tool
def web_search(query: str, max_results: int = 5) -> list[dict]:
    """Search the web using DuckDuckGo. Returns a list of results with title, url, and snippet."""
    log.info(f"  [TOOL:web_search] Query: \"{query}\" | max_results={max_results}")
    t0 = time.time()
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=max_results))
            log.info(f"  [TOOL:web_search] {len(results)} results in {time.time() - t0:.1f}s")
            return [{"title": r.get("title", ""), "url": r.get("href", ""), "snippet": r.get("body", "")} for r in results]
    except Exception as e:
        log.error(f"  [TOOL:web_search] Error: {e}")
        return [{"error": str(e)}]


@tool
def scrape_landing_page(url: str) -> str:
    """Scrape a landing page URL and return the visible text content. Use this to analyze competitor websites."""
    log.info(f"  [TOOL:scrape] Launching Playwright Chromium → {url}")
    t0 = time.time()
    try:
        result = asyncio.run(_scrape_page(url))
        log.info(f"  [TOOL:scrape] Done in {time.time() - t0:.1f}s — {len(result)} chars")
        return result
    except RuntimeError:
        loop = asyncio.new_event_loop()
        try:
            result = loop.run_until_complete(_scrape_page(url))
            log.info(f"  [TOOL:scrape] Done in {time.time() - t0:.1f}s — {len(result)} chars")
            return result
        finally:
            loop.close()


async def _scrape_page(url: str) -> str:
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        try:
            log.info(f"  [TOOL:scrape] Navigating to {url} (timeout=15s)...")
            await page.goto(url, timeout=15000, wait_until="domcontentloaded")
            text = await page.inner_text("body")
            log.info(f"  [TOOL:scrape] Extracted {len(text)} chars of visible text from {url}")
            return text[:5000]
        except Exception as e:
            log.warning(f"  [TOOL:scrape] Failed to scrape {url}: {e}")
            return f"Failed to scrape {url}: {e}"
        finally:
            await browser.close()


@tool
def competitor_search(niche: str, max_results: int = 5) -> list[dict]:
    """Search for top competitors in a given niche. Returns competitor names, URLs, and snippets."""
    queries = [
        f"best {niche} startups companies",
        f"top {niche} businesses 2024 2025",
        f"{niche} market leaders competitors",
    ]
    log.info(f"  [TOOL:competitor_search] Running {len(queries)} DuckDuckGo queries for \"{niche}\"")
    t0 = time.time()
    try:
        all_results = []
        with DDGS() as ddgs:
            for q in queries:
                try:
                    log.info(f"  [TOOL:competitor_search] Query: \"{q}\"")
                    results = list(ddgs.text(q, max_results=max_results))
                    for r in results:
                        all_results.append({
                            "title": r.get("title", ""),
                            "url": r.get("href", ""),
                            "snippet": r.get("body", ""),
                        })
                    log.info(f"  [TOOL:competitor_search]   → {len(results)} results")
                except Exception as e:
                    log.warning(f"  [TOOL:competitor_search]   → query failed: {e}")
                    continue
        seen = set()
        unique = []
        for r in all_results:
            key = r.get("url", "")
            if key and key not in seen:
                seen.add(key)
                unique.append(r)
        log.info(f"  [TOOL:competitor_search] {len(unique)} unique URLs in {time.time() - t0:.1f}s")
        return unique[:max_results * 2]
    except Exception as e:
        log.error(f"  [TOOL:competitor_search] Error: {e}")
        return [{"error": str(e)}]


@tool
def market_trend_search(niche: str) -> list[dict]:
    """Search for market trends, demand signals, and growth data for a given niche."""
    queries = [
        f"{niche} market size growth trend",
        f"{niche} demand signal consumer interest",
        f"{niche} underserved sub-niches opportunities",
    ]
    log.info(f"  [TOOL:market_trend] Running {len(queries)} DuckDuckGo queries for \"{niche}\"")
    t0 = time.time()
    try:
        all_results = []
        with DDGS() as ddgs:
            for q in queries:
                try:
                    log.info(f"  [TOOL:market_trend] Query: \"{q}\"")
                    results = list(ddgs.text(q, max_results=3))
                    for r in results:
                        all_results.append({
                            "title": r.get("title", ""),
                            "url": r.get("href", ""),
                            "snippet": r.get("body", ""),
                        })
                    log.info(f"  [TOOL:market_trend]   → {len(results)} results")
                except Exception as e:
                    log.warning(f"  [TOOL:market_trend]   → query failed: {e}")
                    continue
        log.info(f"  [TOOL:market_trend] {len(all_results)} total results in {time.time() - t0:.1f}s")
        return all_results[:9]
    except Exception as e:
        log.error(f"  [TOOL:market_trend] Error: {e}")
        return [{"error": str(e)}]


@tool
def ad_research(niche: str) -> list[dict]:
    """Research existing ad copy, campaigns, and marketing strategies for a niche."""
    queries = [
        f"best {niche} ad copy examples Facebook Instagram",
        f"{niche} social media marketing strategy examples",
        f"{niche} content marketing calendar strategy",
    ]
    log.info(f"  [TOOL:ad_research] Running {len(queries)} DuckDuckGo queries for \"{niche}\"")
    t0 = time.time()
    try:
        all_results = []
        with DDGS() as ddgs:
            for q in queries:
                try:
                    log.info(f"  [TOOL:ad_research] Query: \"{q}\"")
                    results = list(ddgs.text(q, max_results=3))
                    for r in results:
                        all_results.append({
                            "title": r.get("title", ""),
                            "url": r.get("href", ""),
                            "snippet": r.get("body", ""),
                        })
                    log.info(f"  [TOOL:ad_research]   → {len(results)} results")
                except Exception as e:
                    log.warning(f"  [TOOL:ad_research]   → query failed: {e}")
                    continue
        log.info(f"  [TOOL:ad_research] {len(all_results)} total results in {time.time() - t0:.1f}s")
        return all_results[:9]
    except Exception as e:
        log.error(f"  [TOOL:ad_research] Error: {e}")
        return [{"error": str(e)}]


ALL_TOOLS = [web_search, scrape_landing_page, competitor_search, market_trend_search, ad_research]
