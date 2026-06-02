"""Herramientas de escritura controlada para el agente.

Mantenemos el MCP de MongoDB en SOLO LECTURA y exponemos aquí la única vía de
escritura: crear borradores de publicación (estado "draft"). Así el agente nunca
puede borrar ni modificar datos existentes.
"""

import uuid
from datetime import datetime, timezone

from .vector_search import get_db


def guardar_borrador(
    title: str,
    body: str,
    campaign_id: str = "",
    ambassador_id: str = "",
) -> dict:
    """Guarda un borrador de publicación en la base de datos (estado 'draft').

    Úsalo cuando, tras redactar una propuesta de publicación para LinkedIn, la
    persona quiera guardarla. Crea SIEMPRE el borrador en estado "draft" (no se
    publica ni se distribuye automáticamente).

    Args:
        title: título interno breve del borrador.
        body: texto completo de la publicación.
        campaign_id: id de la campaña a la que pertenece (opcional).
        ambassador_id: id de la persona embajadora destinataria (opcional).

    Returns:
        Diccionario con ok=True, el id creado y un resumen.
    """
    if not body.strip():
        return {"ok": False, "error": "El cuerpo del borrador está vacío."}

    doc = {
        "_id": f"pub_ai_{uuid.uuid4().hex[:8]}",
        "title": title.strip() or "Borrador sin título",
        "body": body.strip(),
        "campaignId": campaign_id or None,
        "ambassadorId": ambassador_id or None,
        "status": "draft",
        "source": "ai",
        "createdAt": datetime.now(timezone.utc),
    }
    get_db()["publications"].insert_one(doc)

    return {
        "ok": True,
        "id": doc["_id"],
        "title": doc["title"],
        "status": "draft",
        "mensaje": "Borrador guardado en estado 'draft'.",
    }
