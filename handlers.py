import asyncio
from telegram import Update
from telegram.ext import ContextTypes
from telegram.constants import ParseMode
from html import escape

from config import config
from utils import extract_urls
from affiliates import convert_link
from coupons import buscar_cupons
from shortener import shorten

_WELCOME = (
    "👋 Olá! Manda aqui o link do produto que você quer comprar.\n\n"
    "Eu converto pra link de afiliado e ainda procuro cupons pra você! 🎁\n\n"
    "Funciona com: *Amazon*, *Shopee* e *Mercado Livre*."
)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(_WELCOME, parse_mode=ParseMode.MARKDOWN)


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = update.message.text or ""
    urls = extract_urls(text)

    if not urls:
        await update.message.reply_text(
            "Manda o link do produto! 🔗\n"
            "Exemplo: https://www.amazon.com.br/dp/..."
        )
        return

    await update.message.reply_text("🔍 Processando o link...")

    for url in urls[:3]:  # processa no máximo 3 links por mensagem
        affiliate_url, store_name = await convert_link(url)

        if not affiliate_url:
            if store_name in ("Shopee", "Mercado Livre"):
                await update.message.reply_text(
                    f"⏳ <b>{store_name}</b> ainda não está disponível.\n\n"
                    "Estamos aguardando a aprovação da API deles. Em breve! 🚀",
                    parse_mode=ParseMode.HTML,
                )
            elif store_name:
                await update.message.reply_text(
                    f"⚠️ <b>{store_name}</b> ainda não está configurado.",
                    parse_mode=ParseMode.HTML,
                )
            else:
                await update.message.reply_text(
                    "❌ Loja não reconhecida. Suporte atual: Amazon e Mercado Livre.\n"
                    "⏳ Shopee em breve!"
                )
            continue

        short_url = await shorten(affiliate_url)
        lines = [f"✅ <b>Link de afiliado — {store_name}</b>\n{escape(short_url)}"]

        if config.ENABLE_COUPONS:
            cupons = await buscar_cupons(store_name)
            if cupons:
                lines.append("\n🏷️ <b>Cupons encontrados:</b>")
                for c in cupons:
                    lines.append(f"• <code>{escape(c['codigo'])}</code> — {escape(c['descricao'])}")
            else:
                lines.append("\n<i>Nenhum cupom ativo encontrado no momento.</i>")

        lines.append("\n😊 Obrigado! Se quiser, pode enviar mais links.")

        await update.message.reply_text(
            "\n".join(lines),
            parse_mode=ParseMode.HTML,
            disable_web_page_preview=False,
        )


async def status(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    linhas = ["*Status das integrações:*\n"]
    linhas.append(f"{'✅' if config.AMAZON_TAG else '❌'} Amazon — tag: `{config.AMAZON_TAG or 'não configurado'}`")
    linhas.append(f"{'✅' if config.SHOPEE_ACCESS_TOKEN else '❌'} Shopee — token: {'configurado' if config.SHOPEE_ACCESS_TOKEN else 'não configurado'}")
    linhas.append(f"{'✅' if config.ML_TOOL_ID else '❌'} Mercado Livre — tool_id: `{config.ML_TOOL_ID or 'não configurado'}`")
    linhas.append(f"{'✅' if config.ENABLE_COUPONS else '❌'} Busca de cupons")
    await update.message.reply_text("\n".join(linhas), parse_mode=ParseMode.MARKDOWN)
