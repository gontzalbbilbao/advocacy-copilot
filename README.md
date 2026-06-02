# Copiloto de TeamPulse · TeamPulse Kopilotua

Agente conversacional para programas de **personas embajadoras en LinkedIn**, construido con
**Google Agent Development Kit (ADK) + Gemini** y conectado a **MongoDB Atlas** a través del
**MongoDB MCP Server**.

Un equipo de Personas, Marca Empleadora, Marketing o Comunicación **habla con el agente en
lenguaje natural** (castellano o euskera) y este:
- **consulta** datos de personas embajadoras, campañas y publicaciones (vía MCP de MongoDB),
- hace **búsqueda semántica** sobre publicaciones anteriores (Atlas Vector Search) para
  inspirarse y no repetir,
- **redacta** borradores personalizados con Gemini y los **guarda** en estado `draft`.

> Proyecto para el **Google Cloud Rapid Agent Hackathon** — track **MongoDB**.

## Arquitectura

```
Persona ⇄ UI de chat (ADK web)
            │
        Agente ADK + Gemini 2.5 Flash (Vertex AI)
            ├─ Herramientas MongoDB (MCP, solo lectura): find / aggregate / count …
            ├─ buscar_publicaciones_similares  → Atlas Vector Search (embeddings Vertex)
            └─ guardar_borrador                → escritura controlada (solo crea "draft")
            │
        MongoDB Atlas (BD "teampulse"): ambassadors · campaigns · publications · deliveries
```

- **Agente**: Google ADK + Gemini 2.5 Flash (Vertex AI), auth por ADC.
- **Datos / herramientas**: MongoDB Atlas + MongoDB MCP Server (`npx mongodb-mcp-server`).
- **RAG**: embeddings `text-multilingual-embedding-002` + índice `vectorSearch` en Atlas.
- **Despliegue**: Cloud Run (ver [DEPLOY.md](./DEPLOY.md)).

## Modelo de datos (BD `teampulse`)

| Colección | Campos principales |
|-----------|--------------------|
| `ambassadors` | fullName, department, position, segments[], status, notes |
| `campaigns` | title, objective, briefing, status, startDate, endDate |
| `publications` | campaignId, title, body, status, source, createdAt, embedding[] |
| `deliveries` | publicationId, ambassadorId, status, points, sentAt |

Puntos de engagement: viewed=10, copied=25, scheduled_by_ambassador=15, published=50.

## Puesta en marcha (local)

Requisitos: Python 3.10+, Node 18+ (para el MCP), `gcloud` con ADC
(`gcloud auth application-default login`), y un cluster MongoDB Atlas.

```bash
# 1. Entorno y dependencias
python -m venv .venv
# Windows:  .\.venv\Scripts\activate   |   macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

# 2. Variables (copia y rellena)
cp copiloto_teampulse/.env.example copiloto_teampulse/.env
#   GOOGLE_CLOUD_PROJECT, GOOGLE_CLOUD_LOCATION y MDB_MCP_CONNECTION_STRING

# 3. Cargar datos demo y preparar la búsqueda semántica
python seed_demo_data.py        # personas embajadoras, campañas, publicaciones, entregas
python build_vector_index.py    # embeddings + índice vectorial en Atlas

# 4. Lanzar la UI del agente
adk web      # abre http://127.0.0.1:8000 y elige "copiloto_teampulse"
```

Ejemplos para probar: *"¿Quién tiene más puntos de engagement?"*, *"¿Qué hemos publicado
sobre innovación?"*, *"Genera un borrador para la Semana de la Innovación dirigido a
operaciones, sin repetir lo ya publicado, y guárdalo."*

## Estado del proyecto

- [x] Paso 1 — Esqueleto + agente Gemini
- [x] Paso 2 — MongoDB Atlas + datos demo
- [x] Paso 3 — Conexión del MCP (lectura de datos reales)
- [x] Paso 4 — Búsqueda semántica (Atlas Vector Search)
- [x] Paso 5 — Acciones: generar y guardar borradores
- [x] Paso 6 — Empaquetado para Cloud Run **(preparado; sin desplegar por seguridad/coste)**
- [ ] Paso 7 — Vídeo (≤3 min) + descripción + entrega en Devpost

## Pasos pendientes

1. **Desplegar a Cloud Run** cuando vayamos a presentar (ver [DEPLOY.md](./DEPLOY.md)).
   Mantener **privado** hasta la ventana de evaluación; hacer público solo entonces; vigilar
   coste con `--max-instances` y alertas de presupuesto.
2. **Repo público + OSS**: crear el repositorio en GitHub (público) con la licencia MIT ya
   incluida, y subir este código.
3. **Vídeo de demostración** (≤3 min, YouTube/Vimeo, en inglés o con subtítulos en inglés):
   mostrar el agente consultando datos, búsqueda semántica y generación/guardado de borradores.
4. **Descripción en Devpost**: resumen, tecnologías (Google Cloud + ADK + Gemini + MongoDB MCP),
   datos usados y aprendizajes. Adjuntar URL de la demo + URL del repo + vídeo.
5. (Opcional, post-hackathon) Integrar el copiloto dentro de TeamPulse como feature de producto.

## Licencia

MIT — ver [LICENSE](./LICENSE).
