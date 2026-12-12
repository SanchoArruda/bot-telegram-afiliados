from .amazon import AmazonAffiliate
from .shopee import ShopeeAffiliate
from utils import expand_url, get_domain

_converters = [
    AmazonAffiliate(),
    ShopeeAffiliate(),
]

# Domínios que reconhecemos mas ainda não estão ativos
_PENDING = {"mercadolivre.com.br", "mercadolibre.com", "ml.com.br", "meli.la"}


async def convert_link(url: str) -> tuple[str | None, str | None]:
    """
    Retorna (link_afiliado, nome_da_loja) ou (None, None) se não reconhecido.
    Expande URLs curtas antes de tentar converter.
    """
    domain = get_domain(url)

    # Verifica se já reconhece o domínio sem expandir (evita bot detection)
    for converter in _converters:
        if converter.matches(domain):
            result = await converter.convert(url)
            return result, converter.store_name

    # Domínio não reconhecido — expande e tenta novamente
    expanded = await expand_url(url)
    domain = get_domain(expanded)

    for converter in _converters:
        if converter.matches(domain):
            result = await converter.convert(expanded)
            return result, converter.store_name

    # Verifica se é uma loja pendente de API
    if any(d in domain for d in _PENDING):
        return None, "Mercado Livre"

    return None, None
