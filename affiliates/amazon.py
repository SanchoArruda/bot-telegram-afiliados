from urllib.parse import urlparse, urlencode, parse_qs, urlunparse
from config import config


class AmazonAffiliate:
    store_name = "Amazon"
    _DOMAINS = {"amazon.com.br", "amazon.com", "amzn.to", "amzn.com", "a.co"}

    def matches(self, domain: str) -> bool:
        return any(d in domain for d in self._DOMAINS)

    async def convert(self, url: str) -> str | None:
        if not config.AMAZON_TAG:
            return None

        parsed = urlparse(url)
        params = parse_qs(parsed.query, keep_blank_values=True)

        # Remove tags de outros afiliados e adiciona a nossa
        for key in list(params.keys()):
            if key.lower() in {"tag", "ascsubtag", "linkcode", "linkid", "ref_"}:
                params.pop(key, None)
        params["tag"] = [config.AMAZON_TAG]

        new_query = urlencode({k: v[0] for k, v in params.items()})
        new_url = urlunparse(parsed._replace(query=new_query))
        return new_url
