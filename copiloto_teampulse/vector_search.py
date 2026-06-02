"""Búsqueda semántica (RAG) sobre publicaciones en MongoDB Atlas.

Expone `buscar_publicaciones_similares`, una herramienta que el agente usa para
encontrar publicaciones anteriores parecidas a un texto (para inspirarse o evitar
repetir). Calcula el embedding de la consulta con Vertex AI y ejecuta una
agregación `$vectorSearch` sobre la colección "publications".
"""

import os
from functools import lru_cache

from dotenv import load_dotenv
from google import genai
from pymongo import MongoClient

load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

DB = "teampulse"
EMBEDDING_MODEL = "text-multilingual-embedding-002"
VECTOR_INDEX = "vector_index"
EMBEDDING_DIMS = 768


@lru_cache(maxsize=1)
def _genai_client() -> genai.Client:
    return genai.Client(
        vertexai=True,
        project=os.environ["GOOGLE_CLOUD_PROJECT"],
        location=os.environ.get("GOOGLE_CLOUD_LOCATION", "us-central1"),
    )


@lru_cache(maxsize=1)
def _mongo() -> MongoClient:
    return MongoClient(os.environ["MDB_MCP_CONNECTION_STRING"])


def get_db():
    """Devuelve la base de datos 'teampulse' (cliente reutilizado)."""
    return _mongo()[DB]


def get_embedding(text: str) -> list[float]:
    """Devuelve el vector de embedding (768 dims) de un texto."""
    resp = _genai_client().models.embed_content(model=EMBEDDING_MODEL, contents=[text])
    return list(resp.embeddings[0].values)


def buscar_publicaciones_similares(consulta: str) -> dict:
    """Busca publicaciones anteriores semánticamente parecidas a la consulta.

    Úsalo cuando la persona quiera saber qué se ha publicado sobre un tema, o antes
    de redactar un borrador, para inspirarse y no repetir contenido ya compartido.

    Args:
        consulta: tema o texto a buscar (ej. "innovación e inteligencia artificial").

    Returns:
        Un diccionario con la lista "resultados": cada uno con title, body, campaignId,
        status y score (similitud, mayor = más parecido).
    """
    qvec = get_embedding(consulta)
    pipeline = [
        {
            "$vectorSearch": {
                "index": VECTOR_INDEX,
                "path": "embedding",
                "queryVector": qvec,
                "numCandidates": 50,
                "limit": 3,
            }
        },
        {
            "$project": {
                "_id": 1,
                "title": 1,
                "body": 1,
                "campaignId": 1,
                "status": 1,
                "score": {"$meta": "vectorSearchScore"},
            }
        },
    ]
    docs = list(_mongo()[DB]["publications"].aggregate(pipeline))
    return {"resultados": docs}
