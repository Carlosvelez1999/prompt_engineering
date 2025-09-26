# src/flows.py
from __future__ import annotations
import json
from pathlib import Path
from functools import lru_cache
from typing import Dict, Any

from .llm_client import LLMClient
from .prompt_templates import (
    ORDER_STATUS_TEMPLATE,
    ORDER_NOT_FOUND_TEMPLATE,
    RETURN_POLICY_TEMPLATE,
)

DATA_DIR = Path(__file__).resolve().parents[1] / "data"


# -------------------- Carga con caché --------------------
@lru_cache(maxsize=1)
def load_orders() -> Dict[str, Dict[str, Any]]:
    """
    Carga el archivo orders.json una sola vez (caché).
    Lanza RuntimeError con mensaje claro si no existe o está mal formado.
    """
    path = DATA_DIR / "orders.json"
    if not path.exists():
        raise RuntimeError(
            f"No se encontró {path}. Asegúrate de tener data/orders.json con al menos 10 pedidos."
        )
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict):
            raise RuntimeError("El archivo orders.json debe contener un objeto {tracking_number: {...}}.")
        return data
    except json.JSONDecodeError as e:
        raise RuntimeError(f"orders.json no es JSON válido: {e}") from e


@lru_cache(maxsize=1)
def load_policies() -> str:
    """
    Carga el archivo policies.md una sola vez (caché).
    Lanza RuntimeError si no existe.
    """
    path = DATA_DIR / "policies.md"
    if not path.exists():
        raise RuntimeError(
            f"No se encontró {path}. Asegúrate de tener data/policies.md con las reglas de devolución."
        )
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


# -------------------- Flujos Fase 3 --------------------
async def order_status_flow(tracking_number: str) -> str:
    """
    Si el tracking existe, consulta al LLM con un prompt estructurado.
    Si NO existe, devuelve respuesta determinística (sin LLM) para evitar alucinaciones.
    """
    tracking_number = tracking_number.strip()
    if not tracking_number:
        raise RuntimeError("Debes proporcionar un número de seguimiento válido.")

    orders = load_orders()
    if tracking_number not in orders:
        # No llamamos al LLM: respuesta determinística y segura
        return ORDER_NOT_FOUND_TEMPLATE.format(tracking_number=tracking_number)

    # Solo invocamos al LLM cuando existe el pedido
    o = orders[tracking_number]
    # Validación mínima de campos esperados
    estado = o.get("estado", "En proceso")
    fecha_entrega = o.get("fecha_entrega", "No disponible")
    link = o.get("link", "https://tracking.ecomarket.local")

    prompt = ORDER_STATUS_TEMPLATE.format(
        tracking_number=tracking_number,
        estado=estado,
        fecha_entrega=fecha_entrega,
        link=link,
    )

    llm = LLMClient()
    return await llm.complete(prompt)


async def return_policy_flow(product_name: str) -> str:
    """
    Inyecta reglas de policies.md y consulta al LLM para:
    - Clasificar si el producto es retornable.
    - Responder con empatía y pasos claros.
    """
    product_name = product_name.strip()
    if not product_name or len(product_name) < 2:
        raise RuntimeError("Debes proporcionar un nombre de producto válido.")

    policy_rules = load_policies()
    prompt = RETURN_POLICY_TEMPLATE.format(
        policy_rules=policy_rules,
        product_name=product_name,
    )

    llm = LLMClient()
    return await llm.complete(prompt)
