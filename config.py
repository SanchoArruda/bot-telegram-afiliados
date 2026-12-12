import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    TELEGRAM_TOKEN: str = os.getenv("TELEGRAM_TOKEN", "")
    AMAZON_TAG: str = os.getenv("AMAZON_TAG", "")
    SHOPEE_ACCESS_TOKEN: str = os.getenv("SHOPEE_ACCESS_TOKEN", "")
    ML_TOOL_ID: str = os.getenv("ML_TOOL_ID", "")
    ENABLE_COUPONS: bool = os.getenv("ENABLE_COUPONS", "true").lower() == "true"


config = Config()
