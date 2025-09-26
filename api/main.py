# api/main.py
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Literal
from src.flows import order_status_flow, return_policy_flow
from src.config import get_provider, get_api_key
import logging

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

app = FastAPI(
    title="EcoMarket - Taller 1 (Fase 3)",
    version="1.0.0",
    description=(
        "API de prototipo local para la Fase 3 del Taller: "
        "flujos de 'estado de pedido' y 'política de devoluciones' "
        "con ingeniería de prompts y OpenRouter."
    ),
    contact={"name": "Carlos Vélez"},
    license_info={"name": "Académico / Taller"},
    openapi_tags=[
        {"name": "health", "description": "Chequeos de salud del servicio."},
        {"name": "flows", "description": "Flujos de atención al cliente (Fase 3)."},
    ],
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------- Schemas ----------
class HealthOut(BaseModel):
    status: Literal["ok"]
    provider: str

class ErrorOut(BaseModel):
    detail: str

class OrderStatusIn(BaseModel):
    tracking_number: str = Field(
        ...,
        min_length=3,
        description="Número de seguimiento del pedido.",
        examples=["1003", "A12345"]
    )

class ReturnPolicyIn(BaseModel):
    product_name: str = Field(
        ...,
        min_length=2,
        description="Nombre del producto a consultar.",
        examples=["alimentos frescos", "cepillo de bambú"]
    )

class LLMResultOut(BaseModel):
    result: str = Field(description="Texto generado por el LLM.")

# ---------- Lifespan checks ----------
@app.on_event("startup")
async def _check_env():
    provider = get_provider()  # debería devolver "openrouter"
    api_key = get_api_key()    # lee OPENROUTER_API_KEY
    if provider.lower() != "openrouter":
        logger.warning("Proveedor configurado distinto a 'openrouter': %s", provider)
    if not api_key:
        # Lanzamos una excepción clara al arrancar si falta la API key
        msg = (
            "Falta OPENROUTER_API_KEY en el entorno (.env). "
            "Crea .env basado en .env.example y define OPENROUTER_API_KEY."
        )
        logger.error(msg)
        raise RuntimeError(msg)
    logger.info("Proveedor: %s | OPENROUTER_API_KEY detectada.", provider)

# ---------- Endpoints ----------
@app.get("/health", response_model=HealthOut, tags=["health"])
def health():
    return {"status": "ok", "provider": get_provider()}

@app.post(
    "/order-status",
    response_model=LLMResultOut,
    responses={400: {"model": ErrorOut}},
    tags=["flows"],
    summary="Consultar estado de pedido",
    description=(
        "Genera una respuesta amable con estado del pedido, ETA y enlace de rastreo. "
        "Usa contexto controlado de data/orders.json."
    ),
)
async def order_status(body: OrderStatusIn):
    try:
        text = await order_status_flow(body.tracking_number.strip())
        return {"result": text}
    except RuntimeError as e:
        # Errores previstos (p. ej., tracking inexistente) se devuelven como 400
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        # Cualquier otro error inesperado
        logger.exception("Error no controlado en /order-status")
        raise HTTPException(status_code=500, detail="Error interno procesando la solicitud.")

@app.post(
    "/return-policy",
    response_model=LLMResultOut,
    responses={400: {"model": ErrorOut}},
    tags=["flows"],
    summary="Consultar política de devoluciones",
    description=(
        "Clasifica si un producto es retornable según data/policies.md y responde con empatía. "
        "Devuelve pasos claros o alternativa si no es posible devolver."
    ),
)
async def return_policy(body: ReturnPolicyIn):
    try:
        text = await return_policy_flow(body.product_name.strip())
        return {"result": text}
    except RuntimeError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.exception("Error no controlado en /return-policy")
        raise HTTPException(status_code=500, detail="Error interno procesando la solicitud.")