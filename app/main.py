from __future__ import annotations

import logging
import time
import uuid

from fastapi import FastAPI, HTTPException, Response
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
from pydantic import BaseModel, Field

from app.logging_conf import log_event, setup_logging
from app.metrics import INGEST_SECONDS, LAST_SUCCESS, ORDERS_TOTAL, STORE_SIZE
from app.transform import InvalidOrder, clean_order


logger = setup_logging()

app = FastAPI(
    title="orders-pipeline",
    version="1.0.0",
    description="Ingestion et nettoyage de commandes (fil rouge DOCE945).",
)

# Stockage en mémoire
STORE: dict[str, dict] = {}

# État du pipeline
STATE = {"paused": False}


# --- Contrat de données -------------------------------------------------------

class Item(BaseModel):
    sku: str = Field(examples=["SKU-001"])
    qty: int = Field(examples=[2])
    unit_price: float = Field(examples=[19.9])


class OrderIn(BaseModel):
    order_id: str = Field(examples=["ORD-1001"])
    customer_id: str = Field(examples=["CUST-42"])
    currency: str = Field(default="EUR", examples=["EUR"])
    items: list[Item]


# --- Routes -------------------------------------------------------------------

@app.get("/health", tags=["ops"], summary="Sonde de santé")
def health() -> dict:
    return {
        "status": "ok",
        "paused": STATE["paused"],
    }


@app.post(
    "/orders",
    status_code=201,
    tags=["orders"],
    summary="Ingérer une commande",
    description="Valide la commande avec les règles qualité, puis l'enregistre.",
    responses={
        422: {"description": "Commande rejetée (motif dans la réponse)"},
        503: {"description": "Pipeline en pause"},
    },
)
def ingest_order(order: OrderIn) -> dict:

    start = time.perf_counter()
    job_id = str(uuid.uuid4())

    # 1. Vérification de l'état du pipeline
    if STATE["paused"]:
        ORDERS_TOTAL.labels(status="skipped").inc()

        log_event(
            logger,
            logging.WARNING,
            "pipeline en pause",
            job_id=job_id,
        )

        raise HTTPException(
            status_code=503,
            detail="pipeline en pause",
        )

    # 2. Validation et nettoyage de la commande
    try:
        clean = clean_order(order.model_dump())

    except InvalidOrder as exc:
        ORDERS_TOTAL.labels(status="rejected").inc()

        log_event(
            logger,
            logging.ERROR,
            "commande rejetée",
            job_id=job_id,
            order_id=order.order_id,
            reason=str(exc),
        )

        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc

    # 3. Enregistrement de la commande
    STORE[clean.order_id] = clean.__dict__

    # 4. Mise à jour des métriques
    STORE_SIZE.set(len(STORE))
    ORDERS_TOTAL.labels(status="ok").inc()
    LAST_SUCCESS.set_to_current_time()
    INGEST_SECONDS.observe(time.perf_counter() - start)

    # 5. Journalisation
    log_event(
        logger,
        logging.INFO,
        "commande ingérée",
        job_id=job_id,
        order_id=clean.order_id,
        total=clean.total,
    )

    return {
        "job_id": job_id,
        **clean.__dict__,
    }


@app.get(
    "/orders/{order_id}",
    tags=["orders"],
    summary="Lire une commande",
)
def get_order(order_id: str) -> dict:

    if order_id not in STORE:
        raise HTTPException(
            status_code=404,
            detail="commande inconnue",
        )

    return STORE[order_id]


@app.post(
    "/admin/pause/{state}",
    tags=["ops"],
    summary="Simuler un arrêt du pipeline",
)
def pause(state: bool) -> dict:

    STATE["paused"] = state

    return {
        "paused": state,
    }


@app.get("/metrics", include_in_schema=False)
def metrics() -> Response:

    return Response(
        generate_latest(),
        media_type=CONTENT_TYPE_LATEST,
    )
