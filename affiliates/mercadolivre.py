from urllib.parse import urlparse, urlencode, urlunparse
from config import config


class MercadoLivreAffiliate:
    store_name = "Mercado Livre"
    _DOMAINS = {"mercadolivre.com.br", "mercadolibre.com", "ml.com.br", "meli.la"}

    def matches(self, domain: str) -> bool:
        return any(d in domain for d in self._DOMAINS)

    async def convert(self, url: str) -> str | None:
        if not config.ML_TOOL_ID:
            return None

        parsed = urlparse(url)

        # Remove parâmetros e fragmentos originais, mantém só o caminho limpo
        params = {
            "matt_tool": config.ML_TOOL_ID,
            "matt_word": "skylabs",
            "matt_source": "telegram",
        }

        clean_url = urlunparse(parsed._replace(query=urlencode(params), fragment=""))
        return clean_url
