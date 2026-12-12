import httpx
from bs4 import BeautifulSoup

# Mapeamento de loja → termo de busca no Pelando
_STORE_SEARCH = {
    "Amazon": "amazon",
    "Shopee": "shopee",
    "Mercado Livre": "mercado livre",
}

_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "pt-BR,pt;q=0.9",
}


async def buscar_cupons(store_name: str) -> list[dict]:
    """
    Busca cupons ativos no Pelando para uma loja.
    Retorna lista de dicts com 'codigo' e 'descricao'.
    """
    termo = _STORE_SEARCH.get(store_name, store_name.lower())
    url = f"https://www.pelando.com.br/search?q={termo}+cupom"

    try:
        async with httpx.AsyncClient(timeout=10, headers=_HEADERS) as client:
            response = await client.get(url)
            if response.status_code != 200:
                return []

        soup = BeautifulSoup(response.text, "lxml")
        cupons = []

        # Pelando renderiza via JS; tentamos pegar snippets de texto com código
        for tag in soup.find_all(string=True):
            text = tag.strip().upper()
            # Heurística: strings curtas em maiúsculas sem espaços = provável código
            if 4 <= len(text) <= 20 and text.replace("-", "").replace("_", "").isalnum():
                parent = tag.parent
                descricao = parent.get_text(separator=" ", strip=True)[:80] if parent else text
                cupons.append({"codigo": text, "descricao": descricao})
                if len(cupons) >= 3:
                    break

        return cupons

    except Exception:
        return []
