# src/llm_client.py
from __future__ import annotations
import httpx
from typing import Any, Dict

from .config import (
    get_provider,
    get_api_key,
    get_model,
    get_base_url,
    get_timeout,
    get_default_headers,
)

class LLMClient:
    """
    Cliente minimalista para consumir OpenRouter (chat/completions).
    - Solo usa OpenRouter.
    - Manejo robusto de errores y timeouts.
    - Parámetros centralizados en src/config.py
    """

    def __init__(self, timeout: float | None = None) -> None:
        self.timeout = timeout if timeout is not None else get_timeout()
        self.provider = get_provider().lower()
        if self.provider != "openrouter":
            raise RuntimeError(
                "No hay proveedor LLM configurado. "
                "Verifica que OPENROUTER_API_KEY esté definido en tu .env."
            )
        if not get_api_key():
            raise RuntimeError(
                "Falta OPENROUTER_API_KEY. Define la variable en tu .env."
            )

    async def complete(self, prompt: str) -> str:
        """
        Envía un único turno de chat al modelo con un system prompt fijo
        (agente amable/empático) y el prompt del usuario.
        """
        url = f"{get_base_url().rstrip('/')}/chat/completions"
        headers = get_default_headers()
        payload: Dict[str, Any] = {
            "model": get_model(),
            "messages": [
                {"role": "system", "content": "Eres un agente de servicio al cliente amable, claro y empático."},
                {"role": "user", "content": prompt},
            ],
            # Valores conservadores para el taller; ajustables
            "temperature": 0.6,
            "max_tokens": 300,
        }

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                resp = await client.post(url, headers=headers, json=payload)
        except httpx.ReadTimeout:
            raise RuntimeError("Timeout consultando al proveedor LLM. Intenta de nuevo.")
        except httpx.ConnectError:
            raise RuntimeError("No fue posible conectar con OpenRouter. Revisa tu conexión a internet.")
        except Exception as e:
            raise RuntimeError(f"Error de red no controlado: {e}")

        # Manejo de estados HTTP
        if resp.status_code == 401:
            raise RuntimeError("No autorizado en OpenRouter. Verifica OPENROUTER_API_KEY.")
        if resp.status_code == 429:
            raise RuntimeError("Límite de tasa alcanzado en OpenRouter. Intenta nuevamente en unos segundos.")
        if resp.status_code >= 500:
            raise RuntimeError("OpenRouter presenta un error temporal (5xx). Intenta nuevamente.")

        # Otras respuestas no exitosas
        if resp.status_code != 200:
            try:
                detail = resp.json()
            except Exception:
                detail = resp.text
            raise RuntimeError(f"Error {resp.status_code} al llamar a OpenRouter: {detail}")

        # Parse de respuesta
        try:
            data = resp.json()
            content = (
                data.get("choices", [{}])[0]
                .get("message", {})
                .get("content", "")
            )
            content = (content or "").strip()
        except Exception as e:
            raise RuntimeError(f"Respuesta de OpenRouter no válida: {e}")

        if not content:
            # Mensaje claro si el proveedor no devolvió texto (raro, pero mejor cubrirlo)
            raise RuntimeError("El proveedor no devolvió contenido. Intenta nuevamente.")

        return content