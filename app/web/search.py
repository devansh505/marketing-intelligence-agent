
import os
import re

from html import unescape
from urllib.parse import urlparse, urlunparse, quote

from dotenv import load_dotenv
from tavily import TavilyClient

from app.web.security import get_public_query


load_dotenv()


ALLOWED_DOMAINS = (
    "support.google.com",
    "developers.google.com"
)


def valid_source(url):

    try:
        parsed = urlparse(url)

        return (
            parsed.scheme == "https"
            and parsed.hostname in ALLOWED_DOMAINS
            and parsed.username is None
            and parsed.password is None
            and parsed.port in (None, 443)
        )

    except (ValueError, TypeError):
        return False


def normalize_url(url):

    parsed = urlparse(unescape(url))

    path = quote(
        parsed.path.rstrip("/") or "/",
        safe="/%:@-._~"
    )

    return urlunparse((
        "https",
        parsed.hostname,
        path,
        "",
        "",
        ""
    ))


def clean_text(value, limit):

    value = unescape(str(value or ""))

    value = re.sub(
        r"[\x00-\x1f\x7f]",
        " ",
        value
    )

    value = re.sub(
        r"(?<!\S)#{1,6}\s+",
        "",
        value
    )

    value = re.sub(r"\s+", " ", value).strip()

    if len(value) <= limit:
        return value

    excerpt = value[:limit]

    endings = list(
        re.finditer(r"[.!?](?:\s|$)", excerpt)
    )

    if endings and endings[-1].end() > limit // 2:
        excerpt = excerpt[:endings[-1].end()]
    else:
        excerpt = excerpt.rsplit(" ", 1)[0]

    return excerpt.strip() + " …"


def search_public(topic):

    query = get_public_query(topic)

    key = os.getenv("TAVILY_API_KEY")

    if not key:
        return {
            "status": "unavailable",
            "message": "Public search is not configured."
        }

    try:

        client = TavilyClient(api_key=key)

        response = client.search(
            query=query,
            search_depth="basic",
            max_results=5,
            include_answer=False,
            include_raw_content=False,
            include_domains=list(ALLOWED_DOMAINS)
        )

    except Exception:

        return {
            "status": "unavailable",
            "message": "Public search is temporarily unavailable."
        }

    sources = []
    seen = set()

    for item in response.get("results", []):

        url = item.get("url", "")

        if not valid_source(url):
            continue

        url = normalize_url(url)

        if url in seen:
            continue

        seen.add(url)

        content = clean_text(
            item.get("content"),
            800
        )

        if not content:
            continue

        sources.append({
            "title": clean_text(
                item.get("title"),
                200
            ) or "Google documentation",
            "url": url,
            "content": content
        })

        if len(sources) >= 3:
            break

    return {
        "status": "success",
        "source_type": "public_web",
        "query": query,
        "results": sources
    }


def escape_markdown(value):

    return re.sub(
        r"([\\`*_\[\]{}()#!<>|])",
        r"\\\1",
        str(value)
    )


def render_public_research(result):

    if result["status"] != "success":
        return result["message"]

    lines = [
        "## Public web research",
        "",
        "**Source type:** External public information",
        "",
        "**Search query:** "
        + escape_markdown(result["query"]),
        "",
        f"**Unique sources found:** {len(result['results'])}",
        ""
    ]

    if not result["results"]:

        lines.append(
            "No approved public sources were found."
        )

    for index, item in enumerate(
        result["results"],
        start=1
    ):

        lines.extend([
            f"### Source {index}",
            "",
            "**" + escape_markdown(
                item["title"]
            ) + "**",
            "",
            "**Search excerpt:**",
            "",
            escape_markdown(item["content"]),
            "",
            f"[Read official documentation]({item['url']})",
            "",
            "---",
            ""
        ])

    lines.extend([
        "**Evidence limitation:** These are public "
        "search excerpts, not independently verified "
        "client findings. They do not establish the "
        "cause of changes in your account.",
        "",
        "Search excerpts may be incomplete. "
        "Consult the original documentation.",
        "",
        "No private client metrics or conversation "
        "history were included in the search query."
    ])

    return "\n".join(lines)
