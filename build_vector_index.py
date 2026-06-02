"""Prepara la búsqueda semántica: calcula embeddings de las publicaciones y crea
el índice vectorial en Atlas. Ejecutar una vez (tras seed_demo_data.py).

    python build_vector_index.py
"""

import os
import time

from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.operations import SearchIndexModel

from copiloto_teampulse.vector_search import get_embedding, DB, VECTOR_INDEX, EMBEDDING_DIMS

load_dotenv("copiloto_teampulse/.env")

URI = os.environ["MDB_MCP_CONNECTION_STRING"]


def main():
    client = MongoClient(URI)
    col = client[DB]["publications"]

    # 1) Calcular y guardar embeddings de cada publicación (título + cuerpo)
    docs = list(col.find({}, {"title": 1, "body": 1}))
    print(f"Calculando embeddings de {len(docs)} publicaciones...")
    for d in docs:
        texto = f"{d.get('title', '')}. {d.get('body', '')}".strip()
        col.update_one({"_id": d["_id"]}, {"$set": {"embedding": get_embedding(texto)}})
    print("Embeddings guardados.")

    # 2) Crear el índice vectorial (si no existe)
    existing = [ix["name"] for ix in col.list_search_indexes()]
    if VECTOR_INDEX in existing:
        print(f"El índice '{VECTOR_INDEX}' ya existe.")
    else:
        model = SearchIndexModel(
            name=VECTOR_INDEX,
            type="vectorSearch",
            definition={
                "fields": [
                    {
                        "type": "vector",
                        "path": "embedding",
                        "numDimensions": EMBEDDING_DIMS,
                        "similarity": "cosine",
                    }
                ]
            },
        )
        col.create_search_index(model=model)
        print(f"Índice '{VECTOR_INDEX}' creado. Construyéndose (puede tardar ~1-2 min)...")

    # 3) Esperar a que el índice esté listo (queryable)
    for _ in range(40):
        info = next((ix for ix in col.list_search_indexes() if ix["name"] == VECTOR_INDEX), None)
        if info and info.get("queryable"):
            print("Indice listo y consultable.")
            break
        time.sleep(5)
    else:
        print("El índice aún se está construyendo; estará listo en breve.")

    client.close()


if __name__ == "__main__":
    main()
