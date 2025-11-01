import os

from dotenv import load_dotenv

from app.server.static import enums


def get_secret(secret_name: str, default_value: str = None) -> str:
    return os.getenv(secret_name, default_value)


ENVIRONMENT = get_secret('ENVIRONMENT', enums.Environment.PROD.value)

if ENVIRONMENT == enums.Environment.LOCAL.value:
    load_dotenv()

# App
APP_TITLE = 'MagSys AI Agent Service'
APP_VERSION = get_secret('APP_VERSION', '1.0.0')

# Settings
PROXY_API_PREFIX = get_secret('PROXY_API_PREFIX', '')
ALLOWED_ORIGINS = get_secret('ALLOWED_ORIGINS', '*')

# Swagger
DOC_USERNAME = get_secret('DOC_USERNAME', 'admin')
DOC_PASSWORD = get_secret('DOC_PASSWORD', 'admin')
