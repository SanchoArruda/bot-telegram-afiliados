import re
import httpx

URL_PATTERN = re.compile(
    r"https?://[^\s<>\"']+",
    re.IGNORECASE,
)


def extract_urls(text: str) -> list[str]:
    return URL_PATTERN.findall(text)


async def expand_url(url: str) -> str:
    """Segue redirecionamentos para obter a URL final."""
    try:
        async with httpx.AsyncClient(follow_redirects=True, timeout=10) as client:
            response = await client.head(url)
            # Alguns encurtadores (a.co) retornam 404 no HEAD; tenta GET
            if response.status_code >= 400:
                response = await client.get(url)
            return str(response.url)
    except Exception:
        return url


def get_domain(url: str) -> str:
    match = re.search(r"https?://(?:www\.)?([^/]+)", url)
    return match.group(1).lower() if match else ""
