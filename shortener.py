import httpx
from urllib.parse import quote


async def shorten(url: str) -> str:
    """Encurta a URL via TinyURL. Retorna a original se falhar."""
    try:
        async with httpx.AsyncClient(timeout=8) as client:
            response = await client.get(
                f"https://tinyurl.com/api-create.php?url={quote(url, safe=':/?=&')}"
            )
            if response.status_code == 200 and response.text.startswith("http"):
                return response.text.strip()
    except Exception:
        pass
    return url
