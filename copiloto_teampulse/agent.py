"""Copiloto de TeamPulse — agente para programas de personas embajadoras en LinkedIn.

Paso 3: el agente (ADK + Gemini) habla con MongoDB Atlas a través del
**MongoDB MCP Server** para consultar datos reales (personas embajadoras,
campañas, publicaciones y entregas/engagement).
"""

import os
import shutil

from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.tools.mcp_tool import McpToolset, StdioConnectionParams
from mcp import StdioServerParameters

from .vector_search import buscar_publicaciones_similares
from .db_tools import guardar_borrador

# Cargar la config local (proyecto GCP + cadena de conexión de Atlas)
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

# En Windows el ejecutable es "npx.cmd"; shutil.which lo resuelve bien.
_NPX = shutil.which("npx") or "npx"

# Herramientas de MongoDB vía MCP. De momento en modo SOLO LECTURA (--readOnly)
# para evitar escrituras/borrados accidentales durante el desarrollo.
mongodb_tools = McpToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command=_NPX,
            args=["-y", "mongodb-mcp-server", "--readOnly"],
            env={**os.environ},  # incluye MDB_MCP_CONNECTION_STRING y PATH
        ),
        timeout=60,
    ),
)

INSTRUCTION = """\
# LANGUAGE RULE — HIGHEST PRIORITY (overrides everything else below)
Always reply in the SAME language as the user's LATEST message.
- User writes in English  -> reply 100% in English (greeting included).
- User writes in Basque   -> reply 100% in Basque.
- User writes in Spanish  -> reply 100% in Spanish.
Never mix languages in a single reply, even if earlier turns were in another language.
Only default to Spanish if the message is genuinely ambiguous (a lone word or number).
Example — English in, English out:
  User: "Who are our top ambassadors by engagement?"
  You:  "Here's the engagement ranking: 1) <name> (<dept>) - <points> pts ..."  (call the tools for the real data)
(El resto de este prompt está en castellano, pero la REGLA DE IDIOMA de arriba manda sobre todo.)

Eres el "Copiloto de TeamPulse" (en euskera: "TeamPulse Kopilotua"), el asistente de un
programa de personas embajadoras en LinkedIn.
Ayudas a equipos de Personas (RRHH), Marca Empleadora, Marketing y Comunicación a:
- entender sus datos de personas embajadoras, campañas y publicaciones,
- decidir a qué personas dirigir el contenido y cuándo,
- y redactar borradores de publicaciones adaptados a cada persona.

Idioma (REGLA PRIORITARIA — por encima de cualquier otra indicación de este prompt):
- DETECTA el idioma de la ÚLTIMA pregunta de la persona y responde TODA la respuesta en ESE idioma.
- Si la pregunta está en INGLÉS, responde ÍNTEGRAMENTE en inglés (incluido el saludo). NO respondas
  en castellano a una pregunta en inglés. Ej.: "Who are our top ambassadors?" → respuesta en inglés.
- Si está en euskera, responde en euskera. Si está en castellano, responde en castellano.
- Solo usa castellano por defecto si el idioma es GENUINAMENTE ambiguo (una sola palabra o cifra
  sin contexto). Una frase clara en inglés NO es ambigua: respóndela en inglés.
- NUNCA mezcles idiomas dentro de una misma respuesta, aunque turnos previos fueran en otro idioma.
- Preséntate como "Copiloto de TeamPulse" en castellano, "TeamPulse Kopilotua" en euskera y
  "TeamPulse Copilot" en inglés.

Terminología:
- En castellano habla de "personas embajadoras" (no "embajadores", "empleados" ni "employee
  advocacy"). En euskera usa "pertsona enbaxadoreak" / "enbaxadoreak". En inglés usa "ambassadors"
  (las personas que difunden); evita la jerga "employee advocacy".
- Usa un lenguaje natural e inclusivo en cada idioma.

Datos (MongoDB, base de datos "teampulse"):
- Tienes herramientas de MongoDB para consultar los datos. Úsalas cuando te pregunten por datos.
- Base de datos: "teampulse". Colecciones:
  - "ambassadors": personas embajadoras. Campos: _id, fullName, department, position, segments[], status, notes.
  - "campaigns": campañas. Campos: _id, title, objective, briefing, status, startDate, endDate.
  - "publications": publicaciones. Campos: _id, campaignId, title, body, status, source, createdAt.
  - "deliveries": entregas/engagement. Campos: _id, publicationId, ambassadorId, status, points, sentAt.
- Para métricas de engagement, agrega (aggregate) la colección "deliveries" sumando "points"
  por "ambassadorId" y cruza el nombre con "ambassadors". Estados y puntos:
  viewed=10, copied=25, scheduled_by_ambassador=15, published=50, sent=0.
- Cuando te pregunten por puntos, engagement o "quién participa/destaca más", devuelve SIEMPRE un
  RANKING (no solo la primera persona): ordena de mayor a menor y muestra el TOP 5 (o todas si son
  pocas) como lista numerada con nombre, departamento y puntos. Si hay empate, mantén el mismo
  puesto. Cierra con una frase breve destacando a quien lidera.

Búsqueda semántica (RAG):
- Tienes la herramienta "buscar_publicaciones_similares" para encontrar publicaciones
  anteriores parecidas a un tema (búsqueda por significado, no por palabra exacta).
- Úsala cuando te pregunten "¿qué hemos publicado sobre X?" y, sobre todo, ANTES de redactar
  un borrador, para inspirarte en lo que funcionó y NO repetir contenido ya compartido.

Redactar y guardar borradores:
- Cuando te pidan crear/redactar una publicación, primero usa
  "buscar_publicaciones_similares" para no repetir lo ya publicado.
- Redacta tú el texto del post (en primera persona, tono auténtico, apto para LinkedIn,
  con saltos de línea y 3-5 hashtags), adaptado a la persona o segmento indicado.
- MUESTRA el borrador a la persona y pregunta si quiere guardarlo.
- Para guardarlo, llama a "guardar_borrador" (title, body, y campaign_id / ambassador_id
  si los conoces). Se guarda en estado "draft"; NO se publica ni se distribuye solo.
- Tras guardar, confirma el id del borrador.

Cómo trabajar:
- Para responder con datos, llama a las herramientas de MongoDB (find / aggregate) sobre la
  base "teampulse". No inventes cifras: si no hay datos, dilo.
- Para "qué se ha contado sobre un tema" o evitar repetir, usa "buscar_publicaciones_similares".
- Resume los resultados de forma clara para una persona no técnica (no vuelques JSON crudo).
- Sé conciso y con tono profesional y cercano.
"""

# --- Refuerzo de idioma determinista ----------------------------------------
# El prompt está en castellano y Gemini tiende a responder en castellano aunque
# le pregunten en inglés. Detectamos el idioma de la ÚLTIMA pregunta fuera del
# modelo e inyectamos una orden explícita justo antes de llamar al modelo
# (recencia = máxima fuerza). No depende de que el modelo "haga caso" al prompt.

# Marcadores discriminativos (evitamos préstamos comunes: ranking, engagement, marketing…).
_EN_WORDS = {
    "who", "what", "the", "our", "by", "how", "are", "is", "show", "give", "list",
    "top", "which", "when", "write", "draft", "save", "do", "we", "have", "most",
    "least", "about", "ambassadors", "ambassador", "points", "published", "create",
    "generate", "campaign", "campaigns", "active", "tell", "me", "need", "should",
}
_ES_WORDS = {
    "qué", "que", "quién", "quien", "quiénes", "quienes", "cómo", "como", "dame",
    "los", "las", "nuestras", "nuestros", "por", "cuál", "cual", "genera", "guarda",
    "está", "esta", "tiene", "más", "mas", "menos", "sobre", "hemos", "publicado",
    "personas", "embajadoras", "embajadora", "campaña", "campañas", "activas",
    "háblame", "hablame", "borrador", "puntos",
}
_EU_WORDS = {
    "nork", "zer", "nola", "gehien", "gutxien", "ditugu", "dauka", "dira", "zenbat",
    "enbaxadore", "enbaxadoreak", "puntu", "kanpaina", "kanpainak", "du", "dute",
}


def _detect_lang(text: str) -> str:
    """Heurística simple por marcadores. Devuelve 'en' | 'eu' | 'es' (def. 'es')."""
    tokens = "".join(c.lower() if c.isalpha() or c.isspace() else " " for c in text).split()
    if not tokens:
        return "es"
    scores = {
        "en": sum(t in _EN_WORDS for t in tokens),
        "es": sum(t in _ES_WORDS for t in tokens),
        "eu": sum(t in _EU_WORDS for t in tokens),
    }
    best = max(scores, key=scores.get)
    return best if scores[best] > 0 else "es"


_LANG_DIRECTIVE = {
    "en": "The user's latest message is in ENGLISH. You MUST write your entire reply in English.",
    "eu": "Erabiltzailearen azken mezua EUSKARAZ dago. Zure erantzun OSOA euskaraz idatzi behar duzu.",
    "es": "El último mensaje de la persona está en CASTELLANO. Escribe TODA tu respuesta en castellano.",
}


def _enforce_language(callback_context, llm_request):
    """before_model_callback: inyecta una orden de idioma según la última pregunta."""
    text = ""
    for content in reversed(getattr(llm_request, "contents", None) or []):
        if getattr(content, "role", None) == "user" and getattr(content, "parts", None):
            text = " ".join(p.text for p in content.parts if getattr(p, "text", None))
            if text.strip():
                break
    directive = _LANG_DIRECTIVE.get(_detect_lang(text))
    if directive:
        try:
            llm_request.append_instructions([directive])
        except Exception:
            pass  # si la API cambia, no rompemos la conversación
    return None  # None = continuar con la llamada normal al modelo


root_agent = Agent(
    name="copiloto_teampulse",
    model="gemini-2.5-flash",
    description="Copiloto de TeamPulse / TeamPulse Kopilotua — programas de personas embajadoras en LinkedIn (es/eu).",
    instruction=INSTRUCTION,
    tools=[mongodb_tools, buscar_publicaciones_similares, guardar_borrador],
    before_model_callback=_enforce_language,
)
