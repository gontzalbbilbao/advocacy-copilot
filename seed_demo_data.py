"""Carga datos demo en MongoDB Atlas (base de datos: teampulse).

Crea colecciones de ejemplo de un programa de personas embajadoras en LinkedIn:
- ambassadors  (personas embajadoras)
- campaigns     (campañas)
- publications  (publicaciones / borradores)
- deliveries    (entregas con su estado de engagement y puntos)

Uso:
    python seed_demo_data.py
Lee la cadena de conexión de copiloto_teampulse/.env (MDB_MCP_CONNECTION_STRING).
"""

import os
from datetime import datetime, timezone

from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv("copiloto_teampulse/.env")

URI = os.environ.get("MDB_MCP_CONNECTION_STRING")
if not URI:
    raise SystemExit("Falta MDB_MCP_CONNECTION_STRING en copiloto_teampulse/.env")

DB = "teampulse"


def dt(y, m, d):
    return datetime(y, m, d, tzinfo=timezone.utc)


ambassadors = [
    {"_id": "amb_001", "fullName": "Maialen Etxeberria", "department": "Marketing", "position": "Responsable de Marketing", "segments": ["Marketing"], "status": "active", "notes": "Muy activa, tono cercano e inspirador."},
    {"_id": "amb_002", "fullName": "Iker Mendoza", "department": "Operaciones", "position": "Jefe de Operaciones", "segments": ["Operaciones"], "status": "active", "notes": "Enfoque en eficiencia y datos."},
    {"_id": "amb_003", "fullName": "Nerea Aguirre", "department": "Personas", "position": "Técnica de RRHH", "segments": ["Personas"], "status": "active", "notes": "Habla de cultura e impacto humano."},
    {"_id": "amb_004", "fullName": "Jon Garmendia", "department": "Ventas", "position": "Account Manager", "segments": ["Ventas"], "status": "active", "notes": "Orientado a resultados y clientes."},
    {"_id": "amb_005", "fullName": "Ane Lizarralde", "department": "I+D", "position": "Ingeniera de Datos", "segments": ["I+D", "Marketing"], "status": "active", "notes": "Le gusta divulgar sobre innovación."},
    {"_id": "amb_006", "fullName": "Unai Sánchez", "department": "Comunicación", "position": "Responsable de Comunicación", "segments": ["Comunicación", "Marketing"], "status": "active", "notes": ""},
    {"_id": "amb_007", "fullName": "Leire Fernández", "department": "Marketing", "position": "Especialista en Contenidos", "segments": ["Marketing"], "status": "active", "notes": "Creativa, buen storytelling."},
    {"_id": "amb_008", "fullName": "Mikel Ortega", "department": "Ventas", "position": "Director Comercial", "segments": ["Ventas"], "status": "inactive", "notes": "De baja temporal en el programa."},
]

campaigns = [
    {"_id": "camp_001", "title": "Semana de la Innovación", "objective": "Mostrar cómo aplicamos IA en producto", "briefing": "Tono cercano, foco en aprendizajes reales del equipo.", "status": "active", "startDate": dt(2026, 5, 4), "endDate": dt(2026, 5, 11)},
    {"_id": "camp_002", "title": "Marca Empleadora Q2", "objective": "Atraer talento mostrando cultura interna", "briefing": "Historias de personas, día a día, valores.", "status": "active", "startDate": dt(2026, 4, 1), "endDate": dt(2026, 6, 30)},
    {"_id": "camp_003", "title": "Lanzamiento Producto X", "objective": "Dar a conocer la nueva herramienta", "briefing": "Beneficios concretos para el cliente.", "status": "closed", "startDate": dt(2026, 3, 1), "endDate": dt(2026, 3, 31)},
]

publications = [
    {"_id": "pub_001", "campaignId": "camp_001", "title": "La IA en producción", "body": "Esta semana hemos llevado la inteligencia artificial del laboratorio a producción real. La mayor lección: el impacto está en las personas.", "status": "published", "source": "ai", "createdAt": dt(2026, 5, 5)},
    {"_id": "pub_002", "campaignId": "camp_001", "title": "3 aprendizajes de innovar", "body": "Iterar rápido vence a la perfección. Compartir lo que aprendes te hace mejor profesional.", "status": "published", "source": "ai", "createdAt": dt(2026, 5, 6)},
    {"_id": "pub_003", "campaignId": "camp_002", "title": "Un día en Personas", "body": "Detrás de cada proceso hay personas cuidando la cultura. Hoy os cuento cómo trabajamos el onboarding.", "status": "published", "source": "manual", "createdAt": dt(2026, 4, 10)},
    {"_id": "pub_004", "campaignId": "camp_002", "title": "Por qué elegí quedarme", "body": "Llevo 5 años aquí y sigo aprendiendo. La clave: equipo y propósito.", "status": "sent", "source": "ai", "createdAt": dt(2026, 5, 2)},
    {"_id": "pub_005", "campaignId": "camp_003", "title": "Presentamos Producto X", "body": "Producto X ayuda a reducir tareas repetitivas y ganar tiempo para lo que importa.", "status": "published", "source": "manual", "createdAt": dt(2026, 3, 5)},
    {"_id": "pub_006", "campaignId": "camp_001", "title": "Borrador: colaboración transversal", "body": "La colaboración entre equipos multiplica resultados. Un ejemplo real de esta semana.", "status": "draft", "source": "ai", "createdAt": dt(2026, 5, 7)},
]

# Estados y puntos (espejo de TeamPulse): viewed 10, copied 25, scheduled 15, published 50
POINTS = {"sent": 0, "viewed": 10, "copied": 25, "scheduled_by_ambassador": 15, "published": 50}

def delivery(_id, pub, amb, status, day):
    return {"_id": _id, "publicationId": pub, "ambassadorId": amb, "status": status,
            "points": POINTS[status], "sentAt": dt(2026, 5, day), "updatedAt": dt(2026, 5, day)}

deliveries = [
    # Maialen (Marketing) — top performer
    delivery("del_001", "pub_001", "amb_001", "published", 5),
    delivery("del_002", "pub_002", "amb_001", "published", 6),
    delivery("del_003", "pub_004", "amb_001", "copied", 3),
    # Leire (Marketing) — también fuerte
    delivery("del_004", "pub_001", "amb_007", "published", 5),
    delivery("del_005", "pub_002", "amb_007", "copied", 6),
    # Ane (I+D/Marketing)
    delivery("del_006", "pub_001", "amb_005", "published", 5),
    delivery("del_007", "pub_002", "amb_005", "viewed", 6),
    # Iker (Operaciones)
    delivery("del_008", "pub_002", "amb_002", "viewed", 6),
    delivery("del_009", "pub_004", "amb_002", "sent", 2),
    # Nerea (Personas)
    delivery("del_010", "pub_003", "amb_003", "published", 10),
    delivery("del_011", "pub_004", "amb_003", "copied", 3),
    # Jon (Ventas)
    delivery("del_012", "pub_005", "amb_004", "published", 5),
    delivery("del_013", "pub_004", "amb_004", "viewed", 3),
    # Unai (Comunicación/Marketing)
    delivery("del_014", "pub_003", "amb_006", "copied", 10),
    delivery("del_015", "pub_001", "amb_006", "scheduled_by_ambassador", 5),
]


def main():
    client = MongoClient(URI)
    db = client[DB]
    for name, docs in [("ambassadors", ambassadors), ("campaigns", campaigns),
                       ("publications", publications), ("deliveries", deliveries)]:
        db[name].drop()
        db[name].insert_many(docs)
        print(f"  {name}: {db[name].count_documents({})} documentos")
    print(f"Datos demo cargados en la base '{DB}'.")
    client.close()


if __name__ == "__main__":
    main()
