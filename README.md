# Advocacy Copilot

Agente conversacional para programas de **employee advocacy en LinkedIn**, construido con
**Google Agent Development Kit (ADK) + Gemini** y conectado a **MongoDB Atlas** a través del
**MongoDB MCP Server**.

El gestor habla con el agente en lenguaje natural y este consulta y actúa sobre los datos de
embajadores, campañas y publicaciones (vía MCP), usa búsqueda semántica (Atlas Vector Search)
sobre publicaciones anteriores, y redacta borradores personalizados con Gemini.

> Proyecto presentado al **Google Cloud Rapid Agent Hackathon** (track MongoDB).

## Stack

- **Agente**: Google ADK + Gemini 2.5 Flash (Vertex AI)
- **Datos / herramientas**: MongoDB Atlas + MongoDB MCP Server
- **Despliegue**: Cloud Run

## Puesta en marcha (local)

Requisitos: Python 3.10+, Node 18+ (para el MCP), gcloud con ADC
(`gcloud auth application-default login`).

```bash
# 1. Crear el entorno e instalar dependencias
python -m venv .venv
# Windows:  .\.venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

# 2. Configurar variables
cp copiloto_teampulse/.env.example copiloto_teampulse/.env
#   y rellenar GOOGLE_CLOUD_PROJECT y (en el Paso 2) MDB_MCP_CONNECTION_STRING

# 3. Lanzar el agente con la UI de desarrollo de ADK
adk web
```

## Estado

- [x] Paso 1 — Esqueleto + agente Gemini básico
- [ ] Paso 2 — MongoDB Atlas + datos demo
- [ ] Paso 3 — Conexión del MCP (lectura de datos)
- [ ] Paso 4 — Búsqueda semántica (RAG)
- [ ] Paso 5 — Acciones (generar/guardar borradores)
- [ ] Paso 6 — UI de chat + despliegue en Cloud Run
- [ ] Paso 7 — Vídeo + entrega en Devpost

## Licencia

MIT — ver [LICENSE](./LICENSE).
