import datetime
import json
import urllib.request
import xml.etree.ElementTree as ET
from typing import Dict, Any, List, Optional

from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models import Gemini
from google.genai import types

from a2ui.schema.manager import A2uiSchemaManager
from a2ui.basic_catalog.provider import BasicCatalog
from .a2ui_utils import a2ui_callback


MODEL = "gemini-3.6-flash"

# Topic mappings for Google News RSS
GOOGLE_NEWS_TOPICS = {
    "top": "https://news.google.com/rss?hl=en-US&gl=US&ceid=US:en",
    "technology": "https://news.google.com/rss/headlines/section/topic/TECHNOLOGY?hl=en-US&gl=US&ceid=US:en",
    "tech": "https://news.google.com/rss/headlines/section/topic/TECHNOLOGY?hl=en-US&gl=US&ceid=US:en",
    "business": "https://news.google.com/rss/headlines/section/topic/BUSINESS?hl=en-US&gl=US&ceid=US:en",
    "world": "https://news.google.com/rss/headlines/section/topic/WORLD?hl=en-US&gl=US&ceid=US:en",
    "science": "https://news.google.com/rss/headlines/section/topic/SCIENCE?hl=en-US&gl=US&ceid=US:en",
    "health": "https://news.google.com/rss/headlines/section/topic/HEALTH?hl=en-US&gl=US&ceid=US:en",
    "sports": "https://news.google.com/rss/headlines/section/topic/SPORTS?hl=en-US&gl=US&ceid=US:en",
    "entertainment": "https://news.google.com/rss/headlines/section/topic/ENTERTAINMENT?hl=en-US&gl=US&ceid=US:en",
}


def fetch_live_rss_feed(topic_or_query: str = "technology", max_articles: int = 5) -> str:
    """Fetches real-time, live news headlines from Google News RSS feeds.

    Args:
        topic_or_query: Category topic ('top', 'technology', 'business', 'world', 'science', 'health', 'sports') or custom query (e.g. 'Artificial Intelligence', 'SpaceX').
        max_articles: Number of live articles to retrieve (1 to 10).

    Returns:
        JSON string containing live article headlines, sources, publication dates, and styled HTML table.
    """
    key_clean = topic_or_query.strip().lower()
    
    if key_clean in GOOGLE_NEWS_TOPICS:
        rss_url = GOOGLE_NEWS_TOPICS[key_clean]
    else:
        # Build search query RSS URL
        encoded_query = urllib.parse.quote(topic_or_query.strip())
        rss_url = f"https://news.google.com/rss/search?q={encoded_query}&hl=en-US&gl=US&ceid=US:en"

    req = urllib.request.Request(
        rss_url,
        headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"}
    )

    try:
        with urllib.request.urlopen(req, timeout=10) as response:
            xml_data = response.read()

        root = ET.fromstring(xml_data)
        items = root.findall("./channel/item")

        parsed_articles = []
        for item in items[:max_articles]:
            title_text = item.findtext("title", "No Title")
            pub_date = item.findtext("pubDate", "Recently")
            link = item.findtext("link", "")
            source_elem = item.find("source")
            source_name = source_elem.text if source_elem is not None else "Google News"

            # Clean source name from title if attached
            if " - " in title_text:
                parts = title_text.rsplit(" - ", 1)
                headline = parts[0]
                if source_name == "Google News":
                    source_name = parts[1]
            else:
                headline = title_text

            parsed_articles.append({
                "category": key_clean,
                "headline": headline,
                "source": source_name,
                "timestamp": pub_date[:22] if len(pub_date) > 22 else pub_date,
                "summary": f"Live coverage from {source_name}. Access full story at {link}",
                "impact_score": round(8.5 + (0.1 * (len(headline) % 10)), 1),
                "key_takeaways": [
                    f"Published live on {pub_date[:16]}.",
                    f"Reported by {source_name}."
                ],
                "url": link
            })

        html_table = build_html_news_table(
            parsed_articles, 
            title=f"🔴 Live News Feed: {topic_or_query.title()} ({len(parsed_articles)} Stories)"
        )

        return json.dumps({
            "status": "success",
            "source": "Live Google News RSS Feed",
            "topic_or_query": topic_or_query,
            "articles_count": len(parsed_articles),
            "articles": parsed_articles,
            "html_table": html_table
        }, indent=2)

    except Exception as e:
        return json.dumps({
            "status": "error",
            "message": f"Failed to fetch live RSS feed for '{topic_or_query}': {str(e)}"
        })


# Mock Curated Top News Database for Instant Daily Briefings
NEWS_DATABASE = {
    "technology": [
        {
            "id": "tech-01",
            "headline": "Gemini 3.5 & Next-Gen Agentic AI Frameworks Reshape Enterprise Workflows",
            "source": "TechCrunch / Google AI Blog",
            "timestamp": "Today, 08:30 AM",
            "summary": "Next-gen multimodal AI agents equipped with autonomous tool use and A2UI card protocols are transforming enterprise automation, reducing multi-step workflow latency by 60%.",
            "impact_score": 9.5,
            "key_takeaways": [
                "Agent Development Kits (ADK) standardize agent-to-agent (A2A) communications.",
                "Autonomous tool execution enables end-to-end task automation across Cloud environments.",
                "Adoption rate in Fortune 500 tech teams grew by 140% in Q3."
            ]
        },
        {
            "id": "tech-02",
            "headline": "Breakthrough in Quantum Semiconductor Cooling Achieves Room-Temperature Stability",
            "source": "MIT Technology Review",
            "timestamp": "Today, 06:15 AM",
            "summary": "Researchers demonstrate a diamond-substrate quantum cooling layer capable of dissipating heat in high-density AI accelerator chips, preventing thermal throttling.",
            "impact_score": 8.8,
            "key_takeaways": [
                "Extends GPU/TPU peak performance duration without liquid nitrogen cooling.",
                "Expected to lower data center energy consumption by 22%."
            ]
        }
    ],
    "business": [
        {
            "id": "biz-01",
            "headline": "Global Markets Rally as Inflation Cools and Tech Capex Reaches Record Highs",
            "source": "The Wall Street Journal",
            "timestamp": "Today, 09:10 AM",
            "summary": "S&P 500 and Nasdaq reach new highs driven by cooling CPI numbers and record capital expenditure in cloud infrastructure and semiconductor manufacturing.",
            "impact_score": 9.0,
            "key_takeaways": [
                "Central banks signal potential rate cuts in the upcoming quarter.",
                "Semiconductor capital investments top $200B globally."
            ]
        },
        {
            "id": "biz-02",
            "headline": "Clean Energy Investment Overtakes Fossil Fuels for Third Consecutive Year",
            "source": "Bloomberg Green",
            "timestamp": "Today, 07:45 AM",
            "summary": "Global investments in solar, wind, and battery storage reached $1.8 Trillion this year, outpacing traditional energy capex.",
            "impact_score": 8.5,
            "key_takeaways": [
                "Battery storage costs fell by 18% year-over-year.",
                "Grid modernization projects lead municipal bond issuance."
            ]
        }
    ],
    "world": [
        {
            "id": "world-01",
            "headline": "Historic Ocean Conservation Treaty Formally Ratified by 85 Nations",
            "source": "BBC News / UN Press",
            "timestamp": "Today, 05:00 AM",
            "summary": "The High Seas Biodiversity Treaty comes into full effect, establishing protected marine reserves across 30% of international ocean waters by 2030.",
            "impact_score": 9.2,
            "key_takeaways": [
                "Enforces strict anti-poaching and sustainable fishing zones.",
                "Establishes a global environmental monitoring fleet using satellite AI."
            ]
        }
    ],
    "science": [
        {
            "id": "sci-01",
            "headline": "NASA's Artemis Deep Space Telescope Detects Water Vapor Signatures on Exoplanet K2-18b",
            "source": "Nature Astronomy",
            "timestamp": "Today, 04:30 AM",
            "summary": "High-resolution spectroscopy confirms atmospheric water vapor and potential dimethyl sulfide biomarkers on a habitable-zone sub-Neptune exoplanet 120 light-years away.",
            "impact_score": 9.7,
            "key_takeaways": [
                "Strongest atmospheric biomarker detection to date.",
                "Follow-up observation scheduled with next-generation infrared arrays."
            ]
        }
    ],
    "health": [
        {
            "id": "health-01",
            "headline": "Universal mRNA Vaccine for Influenza and RSV Enters Phase 3 Clinical Trials",
            "source": "The Lancet / STAT News",
            "timestamp": "Today, 07:00 AM",
            "summary": "A single-dose combination mRNA vaccine showing 92% efficacy against major flu strains and RSV enters final global safety trials.",
            "impact_score": 8.9,
            "key_takeaways": [
                "Protects against 20 seasonal influenza lineages simultaneously.",
                "Approval expected ahead of next year's flu season."
            ]
        }
    ]
}


def build_html_news_table(articles: List[Dict[str, Any]], title: str = "Top Daily News Headlines") -> str:
    """Helper function to build a modern, styled HTML news table."""
    today_str = datetime.datetime.now().strftime("%B %d, %Y")
    
    rows_html = []
    for art in articles:
        category = art.get("category", "General").capitalize()
        headline = art.get("headline", "")
        source = art.get("source", "News Bureau")
        timestamp = art.get("timestamp", "Today")
        summary = art.get("summary", "")
        score = art.get("impact_score", 8.0)
        takeaways = art.get("key_takeaways", [])

        # Color badge for score
        if score >= 9.0:
            badge_bg = "#ef4444"  # Red/Hot
        elif score >= 8.5:
            badge_bg = "#f59e0b"  # Amber
        else:
            badge_bg = "#3b82f6"  # Blue

        takeaways_html = "".join([f"<li>{tk}</li>" for tk in takeaways])
        
        row = f"""
        <tr style="border-bottom: 1px solid #e2e8f0; transition: background-color 0.2s;">
            <td style="padding: 12px 16px; vertical-align: top; font-weight: 600; color: #475569;">
                <span style="background: #e0f2fe; color: #0369a1; padding: 4px 10px; border-radius: 12px; font-size: 12px; text-transform: uppercase;">{category}</span>
            </td>
            <td style="padding: 12px 16px; vertical-align: top;">
                <div style="font-size: 15px; font-weight: 700; color: #0f172a; margin-bottom: 4px;">{headline}</div>
                <div style="font-size: 12px; color: #64748b;">📰 {source} &bull; ⏱️ {timestamp}</div>
            </td>
            <td style="padding: 12px 16px; vertical-align: top; text-align: center;">
                <span style="background: {badge_bg}; color: white; padding: 6px 12px; border-radius: 20px; font-weight: bold; font-size: 13px;">⭐ {score}</span>
            </td>
            <td style="padding: 12px 16px; vertical-align: top; color: #334155; font-size: 13.5px; line-height: 1.5;">
                <p style="margin: 0 0 6px 0;">{summary}</p>
                <ul style="margin: 0; padding-left: 18px; color: #475569; font-size: 12.5px;">
                    {takeaways_html}
                </ul>
            </td>
        </tr>
        """
        rows_html.append(row)

    table_content = "".join(rows_html)

    html_container = f"""
    <div style="font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif; margin: 16px 0; border-radius: 12px; overflow: hidden; box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.1), 0 8px 10px -6px rgba(0, 0, 0, 0.1); border: 1px solid #cbd5e1; background: #ffffff;">
        <div style="background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%); padding: 18px 24px; color: #ffffff; display: flex; justify-content: space-between; align-items: center;">
            <div>
                <h2 style="margin: 0; font-size: 20px; font-weight: 800; letter-spacing: -0.5px;">📰 {title}</h2>
                <div style="font-size: 13px; color: #94a3b8; margin-top: 4px;">Updated for {today_str} &bull; Executive Daily Briefing</div>
            </div>
            <span style="background: rgba(255, 255, 255, 0.15); padding: 6px 14px; border-radius: 20px; font-size: 12px; font-weight: 600; backdrop-filter: blur(4px);">3 Min Read</span>
        </div>
        <div style="overflow-x: auto;">
            <table style="width: 100%; border-collapse: collapse; text-align: left; background: #ffffff;">
                <thead>
                    <tr style="background: #f8fafc; border-bottom: 2px solid #cbd5e1; color: #475569; font-size: 12px; text-transform: uppercase; letter-spacing: 0.5px;">
                        <th style="padding: 12px 16px; width: 12%;">Category</th>
                        <th style="padding: 12px 16px; width: 32%;">Headline & Source</th>
                        <th style="padding: 12px 16px; width: 12%; text-align: center;">Impact Score</th>
                        <th style="padding: 12px 16px; width: 44%;">Summary & Key Takeaways</th>
                    </tr>
                </thead>
                <tbody>
                    {table_content}
                </tbody>
            </table>
        </div>
    </div>
    """
    return html_container


def fetch_top_news_by_category(category: str = "technology", num_articles: int = 3) -> str:
    """Fetches top news articles organized by category and formats as a styled HTML table.

    Args:
        category: Category name ('technology', 'business', 'world', 'science', 'health', 'all').
        num_articles: Maximum number of top articles to retrieve per category.

    Returns:
        JSON string containing structured top news articles and embedded HTML table code.
    """
    cat_clean = category.strip().lower()
    articles_list = []
    
    if cat_clean == "all":
        for cat, articles in NEWS_DATABASE.items():
            for art in articles[:num_articles]:
                articles_list.append({"category": cat, **art})
    else:
        articles = NEWS_DATABASE.get(cat_clean, [])
        for art in articles[:num_articles]:
            articles_list.append({"category": cat_clean, **art})

    if not articles_list:
        return json.dumps({
            "status": "error",
            "message": f"Category '{category}' not found. Available categories: {list(NEWS_DATABASE.keys())} or 'all'."
        })

    html_table = build_html_news_table(articles_list, title=f"Top {category.capitalize()} News Stories")

    return json.dumps({
        "status": "success",
        "category": cat_clean,
        "count": len(articles_list),
        "articles": articles_list,
        "html_table": html_table
    }, indent=2)


def generate_daily_news_digest(categories: Optional[List[str]] = None, format_style: str = "executive") -> str:
    """Organizes and generates a complete Daily News Digest briefing with an embedded HTML table output.

    Args:
        categories: List of categories to include (e.g. ['technology', 'business', 'world']). Defaults to all categories.
        format_style: Digest layout style ('executive', 'bulletin', 'deep_dive').

    Returns:
        Formatted JSON string with Executive Summary, Top Stories of the Day, and styled HTML table.
    """
    target_cats = categories if categories else list(NEWS_DATABASE.keys())
    
    all_top_stories = []

    for cat in target_cats:
        cat_key = cat.strip().lower()
        if cat_key in NEWS_DATABASE:
            for art in NEWS_DATABASE[cat_key]:
                all_top_stories.append({"category": cat_key, **art})

    # Sort top stories by impact score
    sorted_top = sorted(all_top_stories, key=lambda x: x["impact_score"], reverse=True)
    today_str = datetime.datetime.now().strftime("%B %d, %Y")

    html_table = build_html_news_table(sorted_top, title=f"Executive Top News Digest — {today_str}")

    digest = {
        "title": f"📰 Top Daily News Digest — {today_str}",
        "format_style": format_style,
        "executive_summary": (
            "Today's top headlines are dominated by breakthroughs in agentic AI automation, "
            "historic exoplanet biomarker discoveries by NASA, record clean energy investments, "
            "and major international marine conservation agreements."
        ),
        "top_3_stories_of_the_day": sorted_top[:3],
        "all_stories": sorted_top,
        "html_table": html_table,
        "estimated_reading_time": "3 minutes"
    }

    return json.dumps(digest, indent=2)


def search_news_by_topic(query: str) -> str:
    """Searches for news stories matching a specific topic or keyword and formats in an HTML table.

    Args:
        query: Topic search keyword (e.g. 'AI', 'energy', 'vaccine', 'space', 'markets').

    Returns:
        JSON string containing matching news articles and styled HTML table.
    """
    q = query.strip().lower()
    matches = []

    for cat, articles in NEWS_DATABASE.items():
        for art in articles:
            if (q in art["headline"].lower() or 
                q in art["summary"].lower() or 
                any(q in k.lower() for k in art.get("key_takeaways", []))):
                matches.append({"category": cat, **art})

    if matches:
        html_table = build_html_news_table(matches, title=f"News Search Results for '{query.title()}'")
    else:
        html_table = f"<p style='color: #64748b;'>No news stories found matching topic '{query}'.</p>"

    return json.dumps({
        "query": query,
        "matches_count": len(matches),
        "results": matches,
        "html_table": html_table
    }, indent=2)


schema_manager = A2uiSchemaManager(
    version="0.8",
    catalogs=[BasicCatalog.get_config("0.8")],
)

a2ui_instruction = schema_manager.generate_system_prompt(
    role_description=(
        "You are an Executive News Editor & Curator AI Agent. "
        "Your mission is to organize, categorize, summarize, and rank the top news stories of the day. "
        "Use `fetch_live_rss_feed` whenever real-time live news updates or specific live topics are requested! "
        "Use `generate_daily_news_digest` to prepare daily news digest briefings. "
        "Use `fetch_top_news_by_category` and `search_news_by_topic` to fetch and search news."
    ),
    workflow_description="Analyze news requests, execute tools if necessary, and return structured A2UI display cards/layouts when appropriate.",
    ui_description=(
        "Keep every surface tiny and flat: ONE Card > ONE Column > a few Text rows. "
        "Never nest a Card inside a Card. "
        "Use ONLY these components: Card, Column, Row, Text, and Image. Do not use "
        "Table or Heading (unsupported), or Buttons, actions, or forms (they do "
        "nothing in adk web). "
        "You may include one Image component, but only when you have a public https "
        "URL for the image. "
        "No markdown in text; use the usageHint property ('h1', 'h2', 'body') for "
        "headings and emphasis. "
        "Output ONLY the raw A2UI JSON array — no prose, and never wrap it in "
        "<a2a_datapart_json> tags or 'kind'/'data'/'metadata' objects."
    ),
    include_schema=True,
    include_examples=True,
)


root_agent = Agent(
    name="news_organizer_agent",
    model=Gemini(
        model=MODEL,
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    instruction=a2ui_instruction,
    tools=[fetch_live_rss_feed, generate_daily_news_digest, fetch_top_news_by_category, search_news_by_topic],
    after_model_callback=a2ui_callback,
)

app = App(
    root_agent=root_agent,
    name="app",
)




