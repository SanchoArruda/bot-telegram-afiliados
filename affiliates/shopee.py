import httpx
from config import config


class ShopeeAffiliate:
    store_name = "Shopee"
    _DOMAINS = {"shopee.com.br", "s.shopee.com.br", "shope.ee"}
    _API_URL = "https://affiliate.shopee.com.br/api/v1/links/generate"

    def matches(self, domain: str) -> bool:
        return any(d in domain for d in self._DOMAINS)

    async def convert(self, url: str) -> str | None:
        if not config.SHOPEE_ACCESS_TOKEN:
            return None

        try:
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.post(
                    self._API_URL,
                    headers={
                        "Authorization": f"Bearer {config.SHOPEE_ACCESS_TOKEN}",
                        "Content-Type": "application/json",
                    },
                    json={"original_url": url, "sub_ids": ["telegram"]},
                )
                data = response.json()
                return data.get("data", {}).get("short_link")
        except Exception:
            return None
