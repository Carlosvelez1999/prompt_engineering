# src/config.py
from __future__ import annotations
import os
from dotenv import load_dotenv

# Carga variables del .env (si existe)
load_dotenv()

# -------- Settings básicas --------
# API key obligatoria para usar OpenRouter
OPENROUTER_API_KEY: str = os.getenv("OPENROUTER_API_KEY", "").strip()

# Modelo por defecto (puede ser cambiado en el .env)
OPENROUTER_MODEL: str = os.getenv(
    "OPENROUTER_MODEL",
    "mistralai/mistral-7b-instruct:free",
).strip()

# Endpoint base de OpenRouter (no suele cambiar)
OPENROUTER_BASE_URL: str = os.getenv(
    "OPENROUTER_BASE_URL",
    "https://openrouter.ai/api/v1",
).strip()

# Timeout por defecto para peticiones (segundos)
OPENROUTER_TIMEOUT: float = float(os.getenv("OPENROUTER_TIMEOUT", "30"))

# -------- Funciones de acceso --------
def get_provider() -> str:
    """Proveedor activo (solo openrouter en este proyecto)."""
    return "openrouter" if OPENROUTER_API_KEY else "none"

def get_api_key() -> str:
    """Devuelve la API key de OpenRouter (vacía si no está configurada)."""
    return OPENROUTER_API_KEY

def get_model() -> str:
    """Devuelve el modelo configurado para OpenRouter."""
    return OPENROUTER_MODEL

def get_base_url() -> str:
    """Devuelve la URL base para la API de OpenRouter."""
    return OPENROUTER_BASE_URL

def get_timeout() -> float:
    """Devuelve el timeout en segundos para llamadas HTTP a OpenRouter."""
    return OPENROUTER_TIMEOUT

def get_default_headers() -> dict:
    """Headers estándar para llamadas a OpenRouter."""
    api_key = get_api_key()
    return {
        "Authorization": f"Bearer {api_key}" if api_key else "",
        "HTTP-Referer": "http://localhost",   # opcional (buenas prácticas de OpenRouter)
        "X-Title": "EcoMarket Taller 1 - Fase 3",
        "Content-Type": "application/json",
    }